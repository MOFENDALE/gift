// 只核资产与接点用 --static。产品联调时另给屏宽，例如 320 390 1366。
const {readFileSync,existsSync}=require('node:fs')
const {resolve}=require('node:path')
const assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
const vm=require('node:vm')
const file=src=>resolve(__dirname,'../../v61',src)
const read=src=>readFileSync(file(src),'utf8').replaceAll('\r\n','\n')
const partial=process.argv.includes('--partial')
const actions=['turn','right','square','center','meet','home','passby','walk','dash','run','halt','brake']
const proof={turn:[32,35,36,39,41,42,43],right:[36],walk:[26]}
const lions=['red','black','gold','white','jade','pink']
const cast=process.argv.includes('--red')?['red']:lions

function catalogue(){
  const page=name=>read('../v62/review/'+name+'.html')
  const scripts=name=>{
    const html=page(name)
    assert(html.includes('<base href="../../v61/">'))
    return [...html.matchAll(/<script src="([^"]+)"><\/script>/g)].map(m=>m[1])
  }
  const before=scripts('before'),now=scripts('cat')
  assert.deepEqual(now.slice(0,before.length),before)
  const digest=createHash('sha256')
  for(const src of before)digest.update(read(src))
  assert.equal(digest.digest('hex'),'323b0f8f344af77e277ef3ea6935e347922e07fbd8bf05d6032d4e71ec6c9a07','核查 5dbb403 的小院来源')
  const ctx=vm.createContext({})
  ctx.window=ctx
  const run=src=>vm.runInContext(read(src),ctx,{filename:src})
  before.forEach(run)
  assert.deepEqual(Object.keys(ctx.Family),lions)
  for(const {thumb} of Object.values(ctx.Family))assert(existsSync(file(thumb)),thumb)
  ctx.Before62={LionFilms:ctx.LionFilms,LionPlayer:ctx.LionPlayer}
  const legacy=new Map()
  for(const id of cast)for(const key of actions){
    const clip=ctx.LionFilms.get(id,key)
    assert(existsSync(file(clip.src)),clip.src)
    legacy.set(id+'/'+key,JSON.stringify(clip))
  }
  const updates=now.slice(before.length,now.indexOf('review/films.js'))
  const pending=[]
  for(const script of updates){
    if(partial&&!existsSync(file(script))){pending.push(script);continue}
    // 眼部叠画在载入时即创建 Path2D 和 Image。Node 只查语法，画面交给实页检查。
    if(script.endsWith('/gaze.js')){new vm.Script(read(script),{filename:script});continue}
    if(script.endsWith('/yard.js')&&pending.length)continue
    run(script)
  }
  const clips={...ctx.Motion62,...ctx.Rest62}
  let files=0,pairs=0,frames=0
  for(const id of cast){
    for(const key of ['intro','tap','exit44','scent','pet']){
      const old=ctx.Before62.LionFilms.get(id,key)
      assert.equal(old.src,'films/'+id+'/'+key+'.webm')
      assert(existsSync(file(old.src)),old.src)
      assert.equal(old.n,old.track.length)
      const live=ctx.LionFilms.get(id,key)
      assert(existsSync(file(live.src)),live.src)
      assert.equal(live.n,live.track.length)
    }
    assert(existsSync(file(ctx.LionFilms.get(id,'idle').poster)))
    if(!partial||ctx.Proof62)assert.deepEqual(JSON.parse(JSON.stringify(ctx.Proof62[id])),proof)
    for(const [key,clip] of Object.entries(clips)){
      assert.equal(clip.n,clip.track.length)
      for(const row of clip.track)assert(row[4].length===3&&row[4].every(t=>t.length===5&&t.every(Number.isFinite)))
      if(ctx.LionFilms!==ctx.Before62.LionFilms){
        const live=ctx.LionFilms.get(id,key)
        assert.equal(live.src,'../v62/films/'+id+'/'+key+'.webm')
        assert.equal(live.n,clip.n)
        if(existsSync(file(live.src))){
          files++
          if(actions.includes(key))pairs++
        }else assert(partial,live.src)
      }
    }
    for(const key of actions){
      const old=ctx.Before62.LionFilms.get(id,key)
      assert.equal(JSON.stringify(old),legacy.get(id+'/'+key),'旧片表被改写 '+key)
      if(partial&&!ctx.Motion62)continue
      const clip=clips[key]
      assert.equal(clip.from,old.from)
      assert.equal(clip.to,old.to)
      for(const f of proof[key]??[]){
        assert(f<clip.n)
        const png=file('../v62/proof/'+id+'-'+key+'-'+f+'.png')
        if(partial&&!existsSync(png))continue
        const data=readFileSync(png)
        assert.deepEqual([data.readUInt32BE(16),data.readUInt32BE(20)],[960,540],png)
        frames++
      }
    }
  }
  if(!pending.length)assert.notEqual(ctx.Before62.LionPlayer,ctx.LionPlayer)
  console.log('V6.1 旧窗依赖通过，已到位',files,'条新版影片、',pairs,'组同名对照、',frames,'帧原画。',pending.join(' '))
}

// 全页截图可能漏画视口外小像。先滚入，再从真实视口截图只取六块图心，排除姓名与选中线。
async function checkCast(page,id){
  const row=page.locator('#cast'), y=await page.evaluate(()=>scrollY)
  assert.equal(await row.locator('[aria-pressed=true]').getAttribute('data-lion'),id)
  try{
    await row.evaluate(el=>el.scrollIntoView({block:'end',behavior:'instant'}))
    await page.waitForFunction(()=>{
      const r=document.getElementById('cast').getBoundingClientRect()
      return r.top>=0&&r.bottom<=innerHeight+1
    })
    const path=process.env.V61_SHOTS&&resolve(process.env.V61_SHOTS,'390-cast-'+id+'.png')
    const shot=await page.screenshot({path,scale:'css',type:'png'})
    const results=await row.evaluate(async (el,png)=>{
      const photo=new Image()
      photo.src='data:image/png;base64,'+png
      await photo.decode()
      const canvas=document.createElement('canvas')
      canvas.width=photo.width
      canvas.height=photo.height
      const ctx=canvas.getContext('2d',{willReadFrequently:true})
      ctx.drawImage(photo,0,0)
      return [...el.querySelectorAll('img')].map(img=>{
        const {left,top,width,height}=img.getBoundingClientRect()
        if(left<0||top<0||left+width>canvas.width||top+height>canvas.height||width<30||height<30)
          throw Error('小像未完整入屏')
        const {data}=ctx.getImageData(Math.ceil(left)+2,Math.ceil(top)+2,Math.floor(width)-5,Math.floor(height)-5)
        let ink=0
        for(let i=0;i<data.length;i+=4)if(data[i]+data[i+1]+data[i+2]<185*3)ink++
        return {lion:img.parentElement.dataset.lion,size:[img.naturalWidth,img.naturalHeight],ink:ink*4/data.length}
      })
    },shot.toString('base64'))
    assert.deepEqual(results.map(item=>item.lion),lions)
    for(const item of results){
      assert.deepEqual(item.size,[320,320],item.lion+' 小像尺寸')
      assert(item.ink>.15,id+' 选中时 '+item.lion+' 小像缺印 '+item.ink)
    }
    console.log(id,'小像六张 320 方，视口内深色像素占比',results.map(item=>item.ink.toFixed(2)).join(' '))
  }finally{
    await page.evaluate(top=>scrollTo({top,behavior:'instant'}),y)
    await page.waitForFunction(top=>Math.abs(scrollY-top)<1,y)
  }
}

// 独立采样合成时码与三个挂点，不用进度条值代替解码。
async function test(page,{hit,check,touch,width,partial}){
  const $=sel=>page.locator(sel)
  const click=sel=>hit($(sel))
  const tab=name=>click('button[data-mode="'+name+'"]')
  const choose=id=>click('#cast button[data-lion="'+id+'"]')
  const old=page.frameLocator('#old iframe')
  const ready=async (key,id='red')=>{
    await page.waitForFunction(([key,id])=>{
      const s=document.querySelector('#stage')
      return s.dataset.lion===id&&+s.dataset.frame>0&&s.dataset.clip===key&&
        s.querySelector('video[style*="visibility: visible"]')?.getAttribute('src')===LionFilms.get(id,key).src
    },[key,id])
    assert(await $('#stage').evaluate(el=>{
      const a=el.getBoundingClientRect(), b=el.parentElement.getBoundingClientRect()
      return Math.abs(a.width-b.width)<1&&Math.abs(a.left-b.left)<1
    }),key+' 新版外舞台必须铺满且居中')
    await old.locator('video[src="films/'+id+'/'+key+'.webm"][style*="visibility: visible"]').waitFor()
  }
  assert.deepEqual(await $('#cast button').evaluateAll(els=>els.map(b=>b.dataset.lion)),lions)
  await ready('intro')
  assert.equal(await old.locator('body').evaluate(()=>!!window.Before62),false)
  await check('yard',true)
  await page.evaluate(()=>{
    for(const [obj,method] of [[Mind62.prototype,'touch'],[Ornaments,'bands']]){
      const original=obj[method]
      obj[method]=function(...args){
        if(method==='touch')window.gesture=args[0]
        else args[0].canvas.used=JSON.stringify(args[1])
        return original.apply(this,args)
      }
    }
  })
  await click('#dress')
  await page.waitForFunction(()=>document.querySelector('#stage canvas')?.used)
  await click('[data-view="new"]')
  assert(await $('#old').isHidden())
  await click('[data-view="old"]')
  assert(await $('#new').isHidden())
  await click('[data-view="both"]')
  await click('#restart')
  await ready('intro')
  await $('#stage').scrollIntoViewIfNeeded()
  const [x,y]=await $('#stage').evaluate(el=>{
    const {clip,frame}=el.dataset, box=el.firstElementChild.getBoundingClientRect()
    const [x,y]=LionFilms.get('red',clip).track[+frame]
    return [box.left+x*box.width/1280,box.top+y*box.height/720]
  })
  if(touch)await page.touchscreen.tap(x,y)
  else{
    await page.mouse.move(x,y)
    await page.mouse.down()
    await page.mouse.move(x+24,y-12)
    await page.mouse.up()
  }
  await page.waitForFunction(()=>window.gesture&&document.querySelector('#stage').dataset.look)
  assert.equal(await page.evaluate(()=>window.gesture),touch?'nose':'stroke')
  await page.waitForFunction(key=>document.querySelector('#stage').dataset.clip===key,touch?'scent':'pet')
  if(touch&&!partial){
    await click('#restart')
    await ready('intro')
    await $('#stage').scrollIntoViewIfNeeded()
    const hand=await page.context().newCDPSession(page)
    try{
      await hand.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y:y-14}]})
      await page.waitForFunction(()=>window.gesture==='stroke')
      await hand.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
    }finally{await hand.detach()}
    await page.waitForFunction(()=>document.querySelector('#stage').dataset.clip==='pet')
    await check('pet',true)
  }
  await tab('A')
  await ready('tap')
  await check('trial',true)
  if(partial)return
  if(cast.length>1)for(const id of [...cast.slice(1),'red']){
    await choose(id)
    await ready('tap',id)
    await check('trial-'+id,id==='pink')
  }
  await page.evaluate(()=>{
    function watch(v){
      function mark(_,m){v.shown=Math.round(m.mediaTime*30);v.requestVideoFrameCallback(mark)}
      v.addEventListener('emptied',()=>v.shown=-1)
      v.requestVideoFrameCallback(mark)
    }
    document.querySelectorAll('#frames video').forEach(watch)
    const create=document.createElement.bind(document)
    document.createElement=(tag,...args)=>{
      const el=create(tag,...args)
      if(tag==='video')watch(el)
      return el
    }
  })
  const seek=f=>$('#scrub').evaluate((el,f)=>{el.value=f;el.dispatchEvent(new Event('input'))},f)
  const exact=(key,f,id='red')=>page.waitForFunction(([key,f,id])=>['previous','latest'].every((name,i)=>{
    const clip=(i?LionFilms:Before62.LionFilms).get(id,key),at=Math.min(f,clip.n-1)
    const box=document.getElementById(name),v=box.querySelector('video')
    return v.paused&&!v.seeking&&v.getAttribute('src')===clip.src&&v.shown===at&&+v.dataset.frame===at&&
      +box.querySelector('output').textContent.slice(1)===at&&box.querySelector('canvas').used===JSON.stringify(clip.track[at][4])
  }),[key,f,id])
  const aligned=(id,key,f)=>page.waitForFunction(([id,key,f])=>{
    const sample=document.getElementById('sample'),clip=LionFilms.get(id,key)
    const vis=sample.querySelector('video[style*="visibility: visible"]')
    const encoded=document.querySelector('#latest video'),image=document.querySelector('#original img')
    return !document.querySelector('#frames').classList.contains('pending')&&
      image.src.endsWith('/proof/'+id+'-'+key+'-'+f+'.png')&&image.naturalWidth===960&&
      [encoded,vis].every(v=>v?.getAttribute('src')===clip.src&&v.paused&&!v.seeking&&v.shown===f)&&
      sample.dataset.lion===id&&sample.dataset.clip===key&&+sample.dataset.frame===f&&
      [...document.querySelectorAll('#frames figure:not([hidden])')].every(el=>
        +el.querySelector('output').textContent.slice(1)===f&&
        [...el.querySelectorAll('canvas')].some(c=>c.used===JSON.stringify(clip.track[f][4])))
  },[id,key,f])
  await tab('step')
  await page.waitForFunction(()=>document.querySelector('#latest video').shown>0)
  await seek(35)
  await exact('turn',35)
  await check('turn35',true)
  await click('#next')
  await exact('turn',36)
  await check('turn',true)
  await click('#prev')
  await exact('turn',35)
  await page.keyboard.press('ArrowRight')
  await exact('turn',36)
  for(const rate of ['.25','.5','1']){
    await seek(8)
    await exact('turn',8)
    await click('[data-rate="'+rate+'"]')
    await click('#play')
    await page.waitForFunction(()=>document.querySelector('#latest video').shown>=14)
    assert.equal(await $('#latest video').evaluate(v=>v.playbackRate),+rate)
    await click('#play')
    await exact('turn',+await $('#scrub').inputValue())
  }
  for(const id of cast){
    if(id!=='red'){
      await choose(id)
      await exact('walk',26,id)
    }
    for(const key of [...actions.slice(1),'turn']){
      await $('#action').selectOption(key)
      await page.waitForFunction(([id,key])=>document.querySelector('#latest video').getAttribute('src')===LionFilms.get(id,key).src,[id,key])
      const f=key==='turn'?36:key==='walk'?65:19
      await seek(f)
      await exact(key,f,id)
      if(key==='walk'&&id==='red')await check('walk',true)
    }
    await tab('proof')
    await aligned(id,'turn',36)
    for(const [key,list] of Object.entries(proof)){
      if(key!=='turn')await $('#action').selectOption(key)
      for(const f of list){
        await click('#points [data-f="'+f+'"]')
        await aligned(id,key,f)
        if(key==='turn'&&(f===36||f===35&&id==='red')){
          const label='proof'+f+(id==='red'?'':'-'+id)
          await check(label,id==='red')
          await click('[data-zoom="2"]')
          await check(label+'-2x',id==='red'||width===390)
          if(width===390&&(id==='black'||id==='gold')){
            await checkCast(page,id)
            await aligned(id,key,f)
          }
          await click('[data-zoom="1"]')
        }
      }
    }
    await tab('step')
    await exact('walk',26,id)
  }
  await tab('C')
  await ready('intro',cast.at(-1))
  for(const id of cast.slice(0,-1)){
    await choose(id)
    await ready('intro',id)
    await check('yard-'+id,id==='white')
  }
  assert.equal(await $('#frames video[src]').count(),0)
  console.log(width,touch?'触控':'桌面',cast.length+' 款，三挂、三速、逐格及同帧通过')
}

catalogue()
if(!process.argv.includes('--static')&&process.argv.slice(2).some(s=>/^\d+$/.test(s))){
  if(process.env.V62_SHOTS)process.env.V61_SHOTS=process.env.V62_SHOTS
  require('../../v61/ui/browser.cjs')('../v62/review/cat.html',test).catch(e=>{console.error(e);process.exitCode=1})
}
