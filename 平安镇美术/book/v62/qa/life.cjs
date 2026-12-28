// 单窗真实小院，不注入选路或时钟。截图轮独立于计时回归。
const run=require('../../v61/ui/browser.cjs')
const {writeFileSync,mkdirSync}=require('node:fs')
const {resolve}=require('node:path')
const assert=require('node:assert/strict')
const lion=process.env.LIFE_LION||'red'
assert(['red','gold','white','black','jade','pink'].includes(lion))
const dir=process.env.V61_SHOTS
assert(dir,'V61_SHOTS 指向库外独立目录')
mkdirSync(dir,{recursive:true})
run('../v62/index.html',async(page,{width})=>{
  const stage=page.locator('#stage')
  await page.waitForFunction(()=>document.getElementById('stage').dataset.frame>0)
  const start=Date.now()
  const records=[]
  for(let i=0;i<=60;i++){
    await page.waitForTimeout(Math.max(0,start+i*3000-Date.now()))
    const s=await stage.evaluate(el=>{
      const v=Array.from(el.querySelectorAll('video')).find(v=>v.style.visibility==='visible')
      return {...el.dataset,time:v.currentTime,ended:v.ended,t:performance.now(),width:v.clientWidth}
    })
    assert(!s.ended&&s.lion===lion&&s.width>0)
    assert(Math.abs(+s.ground)<=96)
    records.push(s)
    const name=width+'-'+lion
    writeFileSync(resolve(dir,name+'.json'),JSON.stringify(records))
    await page.screenshot({path:resolve(dir,name+'-'+i+'.jpg'),quality:86})
  }
  assert.equal(new Set(records.map(r=>r.width)).size,1)
  assert(new Set(records.map(r=>r.clip)).size>4)
  console.log(records.map(r=>[r.clip,r.frame,r.ground,r.attention].join(':')).join(' '))
},'?quiet='+lion)
