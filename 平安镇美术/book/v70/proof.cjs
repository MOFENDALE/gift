const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),path=require('node:path')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge'})
 try{
 const p=await browser.newPage({viewport:{width:1080,height:1920}})
 const url=pathToFileURL(path.resolve(__dirname,'index.html')).href
 for(const i of [0,1,2])for(const j of [0,1,2,3,4]){
 await p.setViewportSize(j===4?{width:390,height:844}:{width:1080,height:1920})
 await p.goto(j===4?url:url+'?plate='+i+j)
 if(j===4)await p.evaluate(async theme=>{state.theme=theme;await render()},i)
 await p.waitForSelector(j===3?'#lion img[src]':'#scene[src]')
 await p.evaluate(()=>Promise.all([...document.images].filter(i=>i.src).map(i=>i.decode())))
 await p.screenshot({path:'proof/'+i+j+'.jpg',quality:94})
 }
 }finally{await browser.close()}
})()
