const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
global.window=global
const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8')
for(const [,src] of html.matchAll(/<script src="([^"]+)"/g)){
  if(src.includes('gaze/')||src==='mind61.js')continue
  require(path.resolve(__dirname,'../v61',src))
  if(src==='player.js')global.Before62={LionFilms,LionPlayer}
  if(src==='../v62/mind.js')break
}
let seed=42
const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32)
const keys=new Set()
for(const id of Object.keys(Family)){
  const get=k=>LionFilms.get(id,k)
  for(const [key,clip] of Object.entries({...Motion62,...Rest62})){
    assert.equal(clip.eyes.length,clip.n)
    assert.equal(clip.track.length,clip.n)
    assert(clip.eyes.every(row=>row.length===6&&row.every(Number.isFinite)&&row[5]===1))
    if(process.argv.includes('--files')){
      const file=path.resolve(__dirname,'../v61',get(key).src)
      assert(fs.statSync(file).size>0,file)
    }
  }
  for(const at of [21,50]){
    const bridge=get('hesitation'+at)
    assert.deepEqual(bridge.track[0],get('hesitation').track[at])
    assert.deepEqual(bridge.track.at(-1),get('hesitation').track[0])
  }
  // 走到非中心位置后打盹和被抚摸，地面不能自动回到原点。
  const rest=new Mind62(id,'C',random)
  for(const key of ['meet','right','walk','brake','home','settle']){
    const clip=get(key)
    assert.equal(clip.from,rest.position)
    rest.arrive(key,clip,clip.n/30)
  }
  assert.equal(rest.x,96)
  rest.touch('stroke','left')
  assert.equal(rest.choose(),'stroke')
  assert.equal(rest.position,'down')
  assert.equal(rest.x,96)
  const waking=new Mind62(id,'C',random)
  for(const key of ['settle','doze','yawn'])waking.arrive(key,get(key),get(key).n/30)
  assert(['peek','stretch','rise'].includes(waking.choose()))
  const bed=new Mind62(id,'C',()=>.1)
  const play=k=>bed.arrive(k,get(k),get(k).n/30)
  play('knead');play('settle')
  assert.equal(bed.choose(),'hesitation')
  play('hesitation');play('rise')
  bed.time+=40
  play('knead');play('settle')
  assert.notEqual(bed.clone().choose(),'hesitation')
  const seen=new Set()
  for(let i=0;i<80;i++){
    const m=new Mind62(id,i%3===0?'A':'C',random)
    m.arrive('intro',LionFilms.get(id,'intro'),3)
    for(let j=0;j<100;j++){
      if(i%4===0 && random()<.23)m.touch(random()<.5?'tap':'stroke','left')
      const key=m.choose(),clip=LionFilms.get(id,key)
      if(key==='sniff')assert(m.time-(m.lastSeen.sniff??-100)>41)
      if(key==='doze')assert(m.time-(m.lastSeen.doze??-100)>32)
      if(key==='stretch')assert(m.time-(m.lastSeen.stretch??-100)>55)
      assert(clip?.n && clip.n===clip.track.length,key)
      assert.equal(clip.from,m.position,id+' '+key)
      seen.add(key);keys.add(key)
      if(process.argv.includes('--files'))assert(fs.existsSync(path.resolve(__dirname,'../v61',clip.src)),clip.src)
      m.arrive(key,clip,clip.n/30)
      assert(Math.abs(m.x)<=96)
      const touch=m.clone()
      touch.touch('stroke','right')
      for(let step=0;step<3&&touch.want;step++){
        const name=touch.choose(),reply=LionFilms.get(id,name)
        assert.equal(reply.from,touch.position,key+' → '+name)
        touch.arrive(name,reply,reply.n/30)
      }
      assert(!touch.want)
    }
  }
  for(const k of ['right','turn','walk','passby','doze','hesitation','stretch','knead','listen','scent','pet','nuzzle','glanceR','glanceL'])assert(seen.has(k),id+' '+k)
}
console.log('选路、触摸、位置与接点通过',Array.from(keys).join(' '))
