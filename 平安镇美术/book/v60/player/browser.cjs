// 两项离线回归共用。默认本机 Edge，内存紧张时可指定已安装的 Chromium headless shell。
const {chromium} = require('playwright')
const {pathToFileURL} = require('node:url')
const {resolve,join} = require('node:path')
const {mkdirSync} = require('node:fs')
module.exports = async (name, test) => {
  const executablePath = process.env.LION_SHELL
  const browser = await chromium.launch(executablePath ? {
    executablePath, headless:true, args:['--single-process','--disable-gpu','--disable-dev-shm-usage',
      '--disable-extensions','--disable-breakpad','--disable-gpu-compositing','--renderer-process-limit=1']
  } : {channel:'msedge'})
  try {
    const touch=process.argv.includes('--touch')
    const options={offline:true,hasTouch:touch,isMobile:touch,deviceScaleFactor:1,
      viewport:touch?{width:390,height:844}:{width:1366,height:768}}
    const page=await browser.newPage(options)
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('request',r=>{ if (/^https?:/.test(r.url())) errors.push(r.url()) })
    const output=process.env.LION_PROOF
    if (output) mkdirSync(output,{recursive:true})
    const snap = async tag => {
      if (output) await page.screenshot({path:join(output,name+'-'+options.viewport.width+'-'+tag+'.jpg'),quality:90})
    }
    const open = path=>page.goto(pathToFileURL(resolve(__dirname,'..',path)).href,{waitUntil:'domcontentloaded'})
    page.setDefaultTimeout(12000)
    try {
      await test({page,open,snap,touch,quick:process.argv.includes('--quick')})
    } catch (error) {
      await snap('failed').catch(()=>{})
      if (errors.length) console.error(errors)
      throw error
    }
    if (errors.length) throw new Error(errors.join('\n'))
    console.log(name,executablePath?'Chromium shell':'Edge',options.viewport.width,'离线通过')
  } finally { await browser.close() }
}
