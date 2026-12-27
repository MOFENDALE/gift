// node 平安镇美术/book/v61/review/check.cjs 390 --flow
const assert=require('node:assert/strict')
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const {createHash}=require('node:crypto')
const sha=data=>createHash('sha256').update(data).digest('hex')
const original={
  red:'c07b35d7827b12ee475f9a2ffc5acc5df1df55f37dde8b64f0c6808f1110c8c5',
  black:'fe7dafb29d1092309690fccb1b8a1fa95a0e03f982fe281f1d7b1e8bc2940999',
  gold:'56aed1208d8158271f0b142c1e2f3247191c25d71c1b3849dff691b9d3e045a8',
  white:'b5b6bb4cf602f0a7c9d234eec4bd602dccc3548d1196797cb4be06d72ef62a0f',
  jade:'be15ca21e5327a0a3f093925fa97f9623d2d2a921ba84d6d7a50392c8e3a1afb',
  pink:'daa3ef3c758b002b42ed2aa8e4ae8074dc6fe08d691c3d7fb6a8047f8fd28d3d'
}
const points=[[83,214,282,391],[60,177,289,344],[49,133,219,306],[115,161,279,378],[94,151,314,425],[89,129,320,431]]
module.exports=async(p,{check,hit,click,select,exact,partial,shows})=>{
  const $=s=>p.locator(s)
  const pins=await p.evaluate(()=>{
    const bands=Ornaments.bands
    Ornaments.bands=(ctx,slots,...args)=>{
      ctx.canvas.slots=slots
      return bands(ctx,slots,...args)
    }
    return JSON.stringify(Object.keys(Family).map(id=>LionFilms.get(id,'greet').track.map(row=>row[4])))
  })
  assert.equal(sha(pins),'75c6cf3f9a2169c1f6b2822aba62d5deb1e4afe788bf0a592ed722e641259f07','e515ab9 三槽挂点有变')
  await select('flow')
  assert(p.url().endsWith('#flow/gold'))
  await exact(49)
  await check('flow-gold',true)
  for(const [i,{id,n,src}] of shows.entries()){
    const old='review/flow/'+id+'.webm'
    assert.equal(sha(readFileSync(join(__dirname,'..',old))),original[id],id+' 原片不符 e515ab9')
    assert.equal(src,'films/'+id+'/greet.webm')
    if(!partial)assert.notEqual(sha(readFileSync(join(__dirname,'..',src))),original[id],id+' 仍是原片')
    await hit($('#cast button').nth(i))
    await exact(points[i][0])
    assert(p.url().endsWith('#flow/'+id))
    const clips=await $('#frames video').evaluateAll(vs=>vs.map(v=>[v.currentSrc,Math.round(v.duration*30)]))
    assert.deepEqual(clips,[old,src].map(path=>[new URL(path,p.url()).href,n]))
    await click('[data-zoom="2"]')
    for(const [j,f] of points[i].entries()){
      await hit($('#turns button').nth(j))
      await exact(f)
      if(j===2)await click('[data-zoom="4"]')
      const lenses=await $('.lens').evaluateAll(ls=>ls.map(l=>Array.from(new DOMMatrix(getComputedStyle(l).transform).toFloat32Array())))
      assert.deepEqual(lenses[0],lenses[1])
      assert.equal(lenses[0][0],j<2?2:4)
      if(j===1||j===2)await check('flow-'+id+'-'+f,true)
    }
    await click('#dress')
    await click('#prev')
    await exact(points[i][3]-1)
    await click('#next')
    await exact(points[i][3])
    assert(await p.evaluate(([id,f])=>[...document.querySelectorAll('#frames canvas')].every(
      c=>c.slots===LionFilms.get(id,'greet').track[f][4]),[id,points[i][3]]),'两窗同帧挂点')
    await click('#dress')
    const rate=['1','.5','.25'][i%3]
    await click('[data-rate="'+rate+'"]')
    await click('#play')
    await p.waitForFunction(([rate,f])=>[...document.querySelectorAll('#frames video')].every(v=>
      !v.paused&&v.decoded>=f+4)&&document.querySelector('#latest video').playbackRate===+rate,[rate,points[i][3]])
    await click('#play')
    await exact(+await $('#scrub').inputValue())
  }
  console.log(partial?'腰腹与尾预验':'腰腹与尾正式片','六场 24 个定位点、双窗放大、步进、三挂和三档播放通过')
}
