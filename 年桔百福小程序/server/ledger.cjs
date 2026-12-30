// 在服务器进程内调用。user 取自已验证会话，审核回执只给后台任务，禁止通用 RPC 转发此对象。
const {DatabaseSync}=require('node:sqlite')
const {randomUUID}=require('node:crypto')
function ledger(file,now=Date.now){
 const db=new DatabaseSync(file)
 db.exec(`
  PRAGMA foreign_keys=ON;
  PRAGMA busy_timeout=5000;
  CREATE TABLE IF NOT EXISTS yards(id TEXT PRIMARY KEY, owner TEXT UNIQUE NOT NULL);
  CREATE TABLE IF NOT EXISTS gifts(
   id TEXT PRIMARY KEY,yard TEXT REFERENCES yards(id) ON DELETE CASCADE,
   sender TEXT NOT NULL,ticket TEXT NOT NULL,data TEXT NOT NULL,
   receivedAt INTEGER NOT NULL,checked INTEGER DEFAULT 0,trace TEXT UNIQUE, UNIQUE(yard,sender,ticket));
  CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY,user TEXT NOT NULL,gift TEXT NOT NULL);
 `)
 const one=(sql,...params)=>db.prepare(sql).get(...params)
 const run=(sql,...params)=>db.prepare(sql).run(...params)
 function atomic(fn){
  db.exec('BEGIN IMMEDIATE')
  try{const result=fn();db.exec('COMMIT');return result}
  catch(error){db.exec('ROLLBACK');throw error}
 }
 const validSlot=s=>s===null||Number.isInteger(s)&&s>=0&&s<50
 const revealed=()=>now()>=Date.parse('2027-02-05T18:00:00+08:00')
 atomic(()=>{
  if(!one("SELECT 1 FROM pragma_table_info('gifts') WHERE name='slot'")){
   db.exec("ALTER TABLE yards ADD COLUMN name TEXT DEFAULT '';ALTER TABLE gifts ADD COLUMN slot INTEGER;ALTER TABLE gifts ADD COLUMN opened INTEGER DEFAULT 0;ALTER TABLE gifts ADD COLUMN queued INTEGER")
  }
  db.exec('CREATE UNIQUE INDEX IF NOT EXISTS positions ON gifts(yard,slot) WHERE checked=1; CREATE INDEX IF NOT EXISTS album ON gifts(yard,checked)')
  if(!one("SELECT 1 FROM pragma_table_info('yards') WHERE name='revision'")){
   db.exec(`ALTER TABLE yards ADD COLUMN revision INTEGER NOT NULL DEFAULT 0;
    CREATE TRIGGER publish_change AFTER UPDATE ON gifts WHEN NEW.checked=1 OR OLD.checked=1
     BEGIN UPDATE yards SET revision=revision+1 WHERE id=NEW.yard; END;`)
  }
 })
 function owner(user,yard){
  return !!user&&!!one('SELECT 1 FROM yards WHERE id=? AND owner=?',yard,user)
 }
 function requireOk(value){if(!value)throw Error('not available')}
 function enroll(user){
  requireOk(user)
  run('INSERT OR IGNORE INTO yards(id,owner) VALUES (?,?)',randomUUID(),user)
  return one('SELECT id FROM yards WHERE owner=?',user).id
 }
 function submit(user,yard,ticket,input){
  requireOk(user&&ticket&&typeof ticket==='string'&&ticket.length<=80)
  const {strokes,preset,black,publish,from,text,frame=0,slot=null}=input
  requireOk(validSlot(slot)&&[0,1,2].includes(frame)&&one('SELECT id FROM yards WHERE id=?',yard))
  requireOk([preset,black,publish].every(b=>typeof b==='boolean'))
  requireOk(typeof from==='string'&&from.length<=12&&typeof text==='string'&&text.length<=100)
  requireOk(Array.isArray(strokes)&&strokes.length<=160&&Boolean(strokes.length)!==preset)
  let n=0
  for(const line of strokes){
   requireOk(Array.isArray(line)&&line.length&&(n+=line.length)<=12000)
   for(const p of line)requireOk(Array.isArray(p)&&p.length===3&&p.every(Number.isInteger)&&p[0]>=40&&p[0]<=960&&p[1]>=40&&p[1]<=960&&p[2]>=1&&p[2]<=40)
  }
  const body=JSON.stringify({strokes,preset,black,publish,from,text,frame,slot})
  run('INSERT OR IGNORE INTO gifts(id,yard,sender,ticket,data,receivedAt) VALUES(?,?,?,?,?,?)',randomUUID(),yard,user,ticket,body,now())
  const row=one('SELECT id,data FROM gifts WHERE yard=? AND sender=? AND ticket=?',yard,user,ticket)
  requireOk(row&&row.data===body)
  return row.id
 }
 // 仅供可信后台提交审核。审核图和用户看到的笔迹来自同一条不可改写的记录。
 function inspection(id,draw=true){
  const row=one('SELECT data FROM gifts WHERE id=? AND checked=0',id)
  requireOk(row)
  const gift=JSON.parse(row.data)
  if(!draw)return {from:gift.from,text:gift.text}
  const canvas=require('@napi-rs/canvas').createCanvas(1000,1000)
  const c=canvas.getContext('2d')
  c.fillStyle='#a72013';c.fillRect(0,0,1000,1000)
  require('../app/paint').draw(c,gift,0,0,1000)
  return {from:gift.from,text:gift.text,image:canvas.toBuffer('image/png')}
 }
 function textChecked(id,result,trace){
  if(result==='review')return
  if(result==='risky')return run('UPDATE gifts SET checked=-1 WHERE id=? AND checked=0',id)
  requireOk(result==='pass'&&typeof trace==='string'&&trace.length>0)
  run('UPDATE gifts SET trace=?,queued=? WHERE id=? AND checked=0 AND trace IS NULL',trace,now(),id)
 }
 // 调用方须先用平台官方流程验证推送来源、环境及 AppID。
 function mediaChecked({trace_id,errcode,result}){
  requireOk(typeof trace_id==='string'&&trace_id)
  if(errcode!==0||!['pass','risky'].includes(result?.suggest))return
  atomic(()=>{
   const row=one('SELECT yard,data FROM gifts WHERE trace=? AND checked=0',trace_id)
   if(!row)return
   const free=new Set(Array.from({length:50},(_,i)=>i))
   for(const g of db.prepare('SELECT slot FROM gifts WHERE yard=? AND checked=1 AND slot IS NOT NULL').all(row.yard))free.delete(g.slot)
   const preferred=JSON.parse(row.data).slot
   const slot=free.has(preferred)?preferred:free.values().next().value??null
   run('UPDATE gifts SET checked=?,slot=? WHERE trace=? AND checked=0',result.suggest==='pass'?1:-1,slot,trace_id)
  })
 }
 function view(user,yard,publicOnly=false,offset=0,details=false){
  requireOk(user&&Number.isSafeInteger(offset)&&offset>=0)
  const mine=owner(user,yard)&&!publicOnly
  const rows=db.prepare('SELECT id,data,receivedAt,sender,slot,opened FROM gifts WHERE yard=? AND checked=1 ORDER BY rowid LIMIT 25 OFFSET ?').all(yard,offset)
  return rows.map(row=>{
   const g=JSON.parse(row.data)
   const mark={strokes:g.strokes,preset:g.preset,black:g.black}
   if(details)Object.assign(mark,{id:row.id,time:row.receivedAt,slot:row.slot,frame:g.frame??0,publish:g.publish,own:user===row.sender})
   if(!mine)return g.publish||details&&mark.own?mark:details?{id:row.id,slot:row.slot,sealed:true,publish:false,own:false}:{sealed:true}
   const item={...mark,id:row.id,from:g.from,publish:g.publish,receivedAt:row.receivedAt}
   if(details)item.read=!!row.opened
   if(revealed())item.text=g.text
   return item
  })
 }
 function remove(user,id){
  const gift=one('SELECT yard,sender FROM gifts WHERE id=?',id)
  requireOk(gift&&(gift.sender===user||owner(user,gift.yard)))
  // 清除原文与笔迹，保留去重键，延迟回调或客户端重试均不能复活。
  run("UPDATE gifts SET data='{}',checked=-2 WHERE id=?",id)
 }
 function report(user,id){
  const gift=one('SELECT yard FROM gifts WHERE id=? AND checked=1',id)
  requireOk(gift&&owner(user,gift.yard))
  run('INSERT INTO reports VALUES(?,?,?)',randomUUID(),user,id)
 }
 function yard(user,invite,offset=0){
  const mine=invite===undefined
  const row=mine?one('SELECT id,name,revision FROM yards WHERE owner=?',user):one('SELECT id,name,revision FROM yards WHERE id=?',invite)
  requireOk(user&&(mine||row))
  const gifts=row?view(user,row.id,!mine,offset,true):[]
  const more=gifts.length===25&&!!one('SELECT 1 FROM gifts WHERE yard=? AND checked=1 LIMIT 1 OFFSET ?',row.id,offset+25)
  return {yard:row?.id??null,owner:row?.name??'',mine,revealed:revealed(),version:(row?.revision??0)+'/'+revealed(),gifts,more}
 }
 function sign(user,name){
  requireOk(typeof name==='string'&&name.length<=12&&run('UPDATE yards SET name=?,revision=revision+1 WHERE owner=?',name,user).changes)
 }
 function read(user,id){
  requireOk(revealed()&&run('UPDATE gifts SET opened=1 WHERE id=? AND checked=1 AND yard=(SELECT id FROM yards WHERE owner=?)',id,user).changes)
 }
 function move(user,items){
  requireOk(Array.isArray(items)&&items.length>0&&items.length<=200&&new Set(items.map(g=>g.id)).size===items.length)
  atomic(()=>{
   for(const {id,slot} of items){
    requireOk(validSlot(slot)&&run('UPDATE gifts SET slot=NULL WHERE id=? AND checked=1 AND yard=(SELECT id FROM yards WHERE owner=?)',id,user).changes)
   }
   for(const {id,slot} of items)run('UPDATE gifts SET slot=? WHERE id=?',slot,id)
  })
 }
 function state(id){
  const row=one('SELECT checked,trace,queued FROM gifts WHERE id=?',id)
  requireOk(row)
  if(row.checked===0&&row.trace&&row.queued<now()-31*60000){
   run('UPDATE gifts SET trace=NULL,queued=NULL WHERE id=? AND checked=0',id)
   row.trace=null
  }
  return {status:['removed','rejected','pending','pass'][row.checked+2],queued:!!row.trace}
 }
 return {enroll,submit,inspection,textChecked,mediaChecked,view,remove,report,state,sign,yard,move,read,close:()=>db.close()}
}
module.exports=ledger
