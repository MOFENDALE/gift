const {randomUUID}=require('node:crypto')
const slot=x=>x===null||Number.isInteger(x)&&x>=0&&x<50
function check(ok,status=400){if(!ok)throw Object.assign(Error('invalid'),{status})}
function clean(input){
 const {strokes,preset,black,publish,from,text,frame=0,slot:target=null}=input||{}
 check(slot(target)&&[0,1,2].includes(frame)&&[preset,black,publish].every(x=>typeof x==='boolean'))
 check(typeof from==='string'&&from.length<=12&&typeof text==='string'&&text.length<=100)
 check(Array.isArray(strokes)&&strokes.length<=160&&!!strokes.length!==preset)
 let n=0
 for(const line of strokes){
  check(Array.isArray(line)&&line.length&&(n+=line.length)<=12000)
  for(const p of line)check(Array.isArray(p)&&p.length===3&&p.every(Number.isInteger)&&p[0]>=40&&p[0]<=960&&p[1]>=40&&p[1]<=960&&p[2]>=1&&p[2]<=40)
 }
 return {strokes,preset,black,publish,from,text,frame,slot:target}
}
function service(transaction,audit,now=Date.now){
 const revealed=()=>now()>=Date.parse('2027-02-05T18:00:00+08:00')
 const tx=fn=>transaction(async client=>{
  const all=async(sql,...params)=>(await client.query(sql,params)).rows
  const one=async(...args)=>(await all(...args))[0]
  const bump=id=>one('UPDATE baifu.yards SET revision=revision+1 WHERE id=$1 RETURNING revision',id)
  return fn({one,all,bump})
 })
 async function send(user,{invite,ticket,gift}){
  check(invite&&typeof ticket==='string'&&ticket.length&&ticket.length<=80)
  const body=clean(gift),lease=randomUUID()
  const row=await tx(async({one})=>{
   await one('INSERT INTO baifu.gifts(yard,sender,ticket,body) VALUES($1,$2,$3,$4) ON CONFLICT(yard,sender,ticket) DO NOTHING',invite,user,ticket,body)
   const r=await one('SELECT id,status,body=$4 AS same,expires>now() AS queued,trace FROM baifu.gifts WHERE yard=$1 AND sender=$2 AND ticket=$3 FOR UPDATE',invite,user,ticket,body)
   check(r.same,409)
   if(r.status!=='pending'||r.queued){
    check(r.status!=='pending'||r.trace,409)
    return {id:r.id,status:r.status}
   }
   await one("UPDATE baifu.gifts SET lease=$1,expires=now()+interval '60 seconds',trace=NULL WHERE id=$2",lease,r.id)
   return {id:r.id}
  })
  if(row.status)return row
  const {id}=row
  let file
  try{
   const text=await audit.text(user,[body.from,body.text].filter(Boolean).join('\n'))
   if(text!=='pass'){
    if(text==='risky')await tx(({one})=>one("UPDATE baifu.gifts SET status='rejected' WHERE id=$1 AND lease=$2",id,lease))
    else throw Error('review')
    return {id,status:'rejected'}
   }
   file=await audit.upload(body)
   const trace=await audit.image(user,file)
   check(trace&&file,503)
   const saved=await tx(({one})=>one("UPDATE baifu.gifts SET trace=$1,proof=$2,expires=now()+interval '31 minutes' WHERE id=$3 AND lease=$4 AND status='pending' RETURNING id",trace,file,id,lease))
   check(saved,409)
   return {id,status:'pending'}
  }catch(e){
   await tx(({one})=>one("UPDATE baifu.gifts SET expires=NULL WHERE id=$1 AND lease=$2 AND status='pending'",id,lease))
   if(file)await audit.remove(file)
   throw e
  }
 }
 async function media(event){
  if(event?.errcode!==0||!event.trace_id||!['pass','risky'].includes(event.result?.suggest))return
  const file=await tx(async({one,bump})=>{
   const r=await one("SELECT g.id,g.yard,g.body,g.proof FROM baifu.gifts g JOIN baifu.yards y ON y.id=g.yard WHERE trace=$1 AND status='pending' FOR UPDATE OF y,g",event.trace_id)
   if(!r)return
   const pass=event.result.suggest==='pass'
   const pos=pass&&await one('SELECT n FROM generate_series(0,49) n WHERE NOT EXISTS(SELECT 1 FROM baifu.gifts WHERE yard=$1 AND slot=n) ORDER BY (n=$2) DESC,n LIMIT 1',r.yard,r.body.slot)
   await one('UPDATE baifu.gifts SET status=$1,slot=$2,proof=NULL WHERE id=$3',pass?'pass':'rejected',pos?.n??null,r.id)
   if(pass)await bump(r.yard)
   return r.proof
  })
  if(file)await audit.remove(file)
 }
 async function action(ctx,path,d={}){
  check(ctx.APPID==='wx422c723aa4f9343b'&&typeof ctx.OPENID==='string'&&ctx.OPENID,403)
  const user=ctx.OPENID
  if(path==='send')return send(user,d)
  if(path==='sign'){
   check(typeof d.name==='string'&&d.name.length<=12)
   check(await audit.text(user,d.name,1)==='pass')
  }
  let file
  const result=await tx(async({one,all,bump})=>{
   if(path==='enroll'){
    await one('INSERT INTO baifu.yards(owner) VALUES($1) ON CONFLICT(owner) DO NOTHING',user)
    return one('SELECT id AS yard FROM baifu.yards WHERE owner=$1',user)
   }
   if(path==='yard'||path==='details'){
    const detail=path==='details',mine=d.invite===undefined,offset=d.offset??0,open=revealed()
    check(Number.isSafeInteger(offset)&&offset>=0)
    const y=await one('SELECT id,name,revision FROM baifu.yards WHERE '+(mine?'owner':'id')+'=$1 FOR SHARE',mine?user:d.invite)
    check(mine||y,403)
    const version=(y?.revision||'0')+'/'+open
    if(d.checkOnly)return {mine,version,yard:y?.id||null}
    if(detail){
     check(y&&mine,403)
     check(d.version===version,409)
     check(Array.isArray(d.ids)&&d.ids.length>0&&d.ids.length<=25)
    }
    const compact=!detail&&d.compact===true,limit=compact?250:25
    const delivery=!mine&&d.receipt&&await one("SELECT status,slot FROM baifu.gifts WHERE yard=$1 AND sender=$2 AND id=$3",y.id,user,d.receipt)
    const fields=compact?"CASE WHEN slot IS NULL THEN jsonb_build_object('publish',body->'publish','from',body->'from') ELSE body END":"body"
    const rows=!y?[]:detail?
     await all("SELECT id,slot,body,sender,opened,received FROM baifu.gifts WHERE yard=$1 AND status='pass' AND id=ANY($2::uuid[]) ORDER BY seq",y.id,d.ids):
     await all(`SELECT id,slot,${fields} AS body,sender,opened,received FROM baifu.gifts WHERE yard=$1 AND status='pass' ${compact&&!mine?'AND slot IS NOT NULL':''} ORDER BY seq LIMIT $3 OFFSET $2`,y.id,offset,limit+1)
    const gifts=[]
    let bytes=0
    for(const r of rows){
     const g=r.body,own=r.sender===user
     const item={id:r.id,slot:r.slot,publish:g.publish,own}
     if(mine||g.publish||own)Object.assign(item,{strokes:g.strokes,frame:g.frame,preset:g.preset,black:g.black,time:+new Date(r.received)})
     else item.sealed=true
     if(mine){item.from=g.from;item.read=r.opened;if(open)item.text=g.text}
     bytes+=Buffer.byteLength(JSON.stringify(item))
     if(bytes>800000||gifts.length===limit)break
     gifts.push(item)
    }
    return {mine,owner:y?.name||'',yard:y?.id||null,revealed:open,version,delivery,gifts,more:rows.length>gifts.length}
   }
   if(path==='remove'){
    const r=await one("UPDATE baifu.gifts SET body=NULL,status='removed',slot=NULL,lease=NULL,trace=NULL WHERE id=$1 AND (sender=$2 OR yard IN(SELECT id FROM baifu.yards WHERE owner=$2)) RETURNING yard,proof",d.id,user)
    check(r,403);file=r.proof;await bump(r.yard)
   }else{
    const y=await one('SELECT id,revision FROM baifu.yards WHERE owner=$1 FOR UPDATE',user)
    check(y,403)
    if(path==='move'){
     check(Array.isArray(d.items)&&d.items.length&&d.items.length<=50&&new Set(d.items.map(i=>i.id)).size===d.items.length)
     for(const i of d.items)check(slot(i.slot)&&await one("UPDATE baifu.gifts SET slot=$1 WHERE id=$2 AND yard=$3 AND status='pass' RETURNING id",i.slot,i.id,y.id),403)
    }else if(path==='sign')await one('UPDATE baifu.yards SET name=$1 WHERE id=$2',d.name,y.id)
    else if(path==='read'){
     check(revealed(),403)
     if(d.version!==undefined)check(d.version===y.revision+'/true',409)
     check(await one("UPDATE baifu.gifts SET opened=true WHERE id=$1 AND yard=$2 AND status='pass' RETURNING id",d.id,y.id),403)
     return {ok:true,version:(await bump(y.id)).revision+'/true'}
    }
    else if(path==='report'){
     check(await one("SELECT id FROM baifu.gifts WHERE id=$1 AND yard=$2 AND status='pass'",d.id,y.id),403)
     await one('INSERT INTO baifu.reports(gift,reporter) VALUES($1,$2) ON CONFLICT DO NOTHING',d.id,user)
     return {ok:true}
    }else check(false)
    await bump(y.id)
   }
   return {ok:true}
  })
  if(file)await audit.remove(file)
  return result
 }
 return {action,media}
}
module.exports=service
