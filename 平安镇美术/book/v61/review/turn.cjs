// Run through check.cjs --turn. Only the six independent 3c9cfd7 copies belong in turn/.
const assert=require('node:assert/strict')
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const {createHash}=require('node:crypto')
const sha=data=>createHash('sha256').update(data).digest('hex')
const original={
  red:'7c4a7664e26956aa5d68e7330782b2eb236b0d04c0a722f7c7e221535313ab71',
  black:'d05f97191e2c9e662698393f915739e4ce636253837c1302429b59dc886fc172',
  gold:'4df6a9be7ae6011e4ee7b7b687d2b2f42dec961b8ec0b220c1ab06a7806a6eed',
  white:'c8c67471020c07168a476aa5a1a5c435b791d85c803253dabff0195dcf944ae9',
  jade:'e5d1082cfd3c3ceb310095e321ebe21a6540475a6a2103d1700f6edb2d9cb003',
  pink:'c68b58dd698c379eba866086f8e3550e13d45849402083e95818b439ba0b80b5'
}
const windows={
  red:[[24,24],[26,26],[29,29]],black:[[40,47]],gold:[[288,292]],
  white:[[187,191],[124,132]],jade:[[138,145]],pink:[[58,62]]
}
module.exports=async(p,{check,hit,click,select,exact,partial,shows})=>{
  const $=s=>p.locator(s)
  const ids=Object.keys(original)
  assert.deepEqual(shows.map(s=>s.id),ids)
  for(const id of ids){
    assert.equal(sha(readFileSync(join(__dirname,'turn',id+'.webm'))),original[id],id+' 原片不符 3c9cfd7')
    if(!partial)assert.notEqual(sha(readFileSync(join(__dirname,'../films',id,'greet.webm'))),original[id],id+' 仍为原片')
  }
  const tracks=await p.evaluate(ids=>JSON.stringify(ids.map(id=>BeforeStride61[id].track)),ids)
  assert.equal(sha(tracks),'a5d068468f5ff6d0b1a16527803c7cec32406a8d0cde4f28ede93aa82325e337','3c9cfd7 原片的头心及挂点已变动')
  await select('turn')
  for(const [i,{id,n,src}] of shows.entries()){
    if(i)await hit($('#cast button').nth(i))
    assert(p.url().endsWith('#turn/'+id))
    assert.equal(src,'films/'+id+'/greet.webm')
    await exact(windows[id][0][0])
    const pair=await $('#frames video').evaluateAll(vs=>vs.map(v=>[v.currentSrc,Math.round(v.duration*30)]))
    assert.deepEqual(pair,[
      [new URL('review/turn/'+id+'.webm',p.url()).href,n],
      [new URL(src,p.url()).href,n]
    ])
    assert.equal(await $('#turns button').count(),windows[id].length)
    await check('turn-'+id,id==='white')
    await click('[data-zoom="2"]')
    const fullHeads=await $('.lens').evaluateAll(ls=>ls.map(l=>getComputedStyle(l).transform))
    assert.equal(fullHeads[0],fullHeads[1],'两倍同一机位')
    for(const [j,[start,end]] of windows[id].entries()){
      await hit($('#turns button').nth(j))
      await exact(start)
      await click('#next')
      await exact(start+1)
      await click('#prev')
      await exact(start)
      await click('[data-zoom="4"]')
      for(let f=start;f<=end;f++){
        await $('#keys').selectOption(String(f))
        await exact(f)
        if(id==='gold'&&f===290&&!partial){
          const centered=await $('.lens').evaluateAll(ls=>{
            return [BeforeStride61.gold,LionFilms.get('gold','greet')].every((clip,i)=>{
              const lens=ls[i]
              const tx=new DOMMatrix(getComputedStyle(lens).transform)
              const [x,y]=clip.track[290]
              return Math.abs(tx.a*((x+95)/1280-.5)+tx.e/lens.offsetWidth)<.02 &&
                Math.abs(tx.d*((y-94)/720-.5)+tx.f/lens.offsetHeight)<.02
            })
          })
          assert(centered,'两版眉上青玉都应对准各自的特写中心')
        }
        if(f===Math.floor((start+end)/2))await check('turn-'+id+'-'+f,true)
      }
    }
    const lenses=await $('.lens').evaluateAll(ls=>ls.map(l=>getComputedStyle(l).transform))
    for(const lens of lenses)assert.match(lens,/^matrix\(4,/)
    const rate=['1','.5','.25'][i%3],f=windows[id][0][0]
    await click('[data-rate="'+rate+'"]')
    await hit($('#turns button').first())
    await exact(f)
    await click('#play')
    await p.waitForFunction(({f,rate})=>[...document.querySelectorAll('#frames video')].every(v=>
      !v.paused&&v.playbackRate===+rate&&v.decoded>=f+6),{f,rate})
    await click('#play')
    await exact(+await $('#scrub').inputValue())
  }
  await click('#repair')
  await exactSource('audit/before/pink.webm')
  await click('#detail')
  await exactSource(shows.at(-1).old)
  async function exactSource(src){
    await p.waitForFunction(src=>document.querySelector('#previous video').getAttribute('src')===src,src)
  }
  console.log(partial?'转面对照界面预验':'转面对照正式片','六场 43 个定位帧，三档播放及前后步进通过')
}
