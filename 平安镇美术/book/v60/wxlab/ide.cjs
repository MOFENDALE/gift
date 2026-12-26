// node ide.cjs <已为独立工程新启用的端口> <库外取证目录>
// 仅连接显式指定的开发者工具自动化窗口，不启动、关闭、登录、预览或上传。
const path=require('node:path')
const fs=require('node:fs')
const assert=require('node:assert/strict')
const automator=require('miniprogram-automator')
const port=Number(process.argv[2])
assert(Number.isInteger(port) && port>1024 && port<=65535)
const dir=path.resolve(process.argv[3])
const parent=path.relative(path.resolve(__dirname,'../../../..'),fs.realpathSync(path.dirname(dir)))
assert(!fs.existsSync(dir) && (parent==='..'||parent.startsWith('..'+path.sep)||path.isAbsolute(parent)),
  '请使用全新的库外取证目录')
const result={observed:[]}
async function main(){
  const mini=await automator.connect({wsEndpoint:'ws://127.0.0.1:'+port})
  try{
    const page=await mini.currentPage()
    assert.equal(page?.path,'pages/stage','窗口不是独立试样，停止')
    const match=await mini.evaluate(()=>{
      const p=getCurrentPages()[0]
      return p?.route==='pages/stage' && p.data?.family?.[0]?.id==='red' &&
        p.data?.family?.[1]?.id==='pink' && p.data.names?.[7]==='桃花结缘' &&
        typeof p.applyGift==='function'
    })
    assert.equal(match,true,'非本轮双狮试样，停止')
    fs.mkdirSync(dir)
    const read=()=>mini.evaluate(()=>{
      const p=getCurrentPages()[0]
      return {
        key:p.key,frame:p.frame,wear:p.data.wear,active:p.data.lion,slot:p.data.slot,
        index:p.data.dataIndex,error:p.data.error,ready:!!p.idle&&!p.loading,
        width:p.view?.width,height:p.view?.height
      }
    })
    async function wait(condition,label){
      const end=Date.now()+12000
      do{
        const s=await read()
        assert(!s.error,'图集加载失败')
        if(condition(s)){
          result.observed.push({label,...s})
          return s
        }
        await page.waitFor(65)
      }while(Date.now()<end)
      throw Error('没有等到 '+label)
    }
    const idle=()=>wait(s=>s.ready && s.key==='idle' && s.frame>=0,'idle')
    const move=(key,min=0)=>wait(s=>s.ready && s.key===key && s.frame>=min,key)
    const snap=label=>mini.screenshot({path:path.join(dir,label+'.png')})
    async function press(selector,i=0){
      const list=await page.$$(selector)
      const button=list[i]
      assert(button && (await button.size()).width>0,selector+' 不可用')
      await button.tap()
    }
    const begin=await idle()
    assert.equal(begin.active,'red')
    await snap('red')
    await press('.tabs button',1)
    await wait(s=>s.active==='pink' && s.ready,'pink')
    await snap('pink')
    const stage=await page.$('#stage')
    assert(stage && (await stage.size()).width>0)
    // 这一项只验证微信逻辑层的 CanvasTouch 局部坐标。物理落指另验。
    async function point(x,y){
      const pt={x:begin.width*x,y:begin.height*y,identifier:0}
      await page.callMethod('touch',{touches:[pt]})
      await page.callMethod('release',{changedTouches:[pt]})
    }
    await point(.1,.01)
    assert.equal((await read()).key,'idle')
    await point(.56,.48)
    await move('tap',1)
    await idle()
    for(const [slot,style] of [[0,7],[1,1],[2,2]]){
      await press('.places button',slot)
      await press('.choices button',style)
      await wait(s=>s.slot===slot && s.index===style,'pick')
      await press('.give')
      const g=await move('gift',3)
      assert.equal(g.wear[slot],style)
      await idle()
    }
    await press('.moves button',0)
    const left=await move('turn')
    assert.deepEqual(left.wear,[7,1,2])
    await snap('turn')
    await idle()
    await press('.moves button',2)
    await move('right',8)
    await snap('right')
    await idle()
    await press('.tabs button',0)
    const back=await wait(s=>s.active==='red' && s.ready,'return')
    assert.deepEqual(back.wear,[7,1,2])
    await press('.actions button',0)
    await wait(s=>s.wear[2]===-1,'remove')
    console.log('微信开发者工具独立模拟器',begin.width,begin.height,result.observed.length)
  }finally{
    mini.disconnect()
    if(result.observed.length) fs.writeFileSync(path.join(dir,'readback.json'),JSON.stringify(result,null,2))
  }
}
main().catch(e=>{console.error(String(e.message).slice(0,140));process.exitCode=1})
