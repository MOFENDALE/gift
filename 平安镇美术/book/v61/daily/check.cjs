'use strict'
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {resolve} = require('node:path')
const root = resolve(__dirname,'..')
global.window = global
require('../../v58/library.js')
const src = file => fs.readFileSync(resolve(root,file),'utf8')
new Function(src('../v58/mind.js') + '\n' + src('mind61.js'))()
require('../../v60/motion/films.js')
require('./data.js')
const fresh=['listen','knead','scent','doze']
for(const key of fresh)require('./'+key+'.js')
require('../seams/data.js')
require('../films.js')

const lions = ['red','black','gold','white','jade','pink']
const positions = new Set(Object.values(Library).map(m=>m.to))
positions.delete('show')
function play(m, available) {
  const key = m.choose(available)
  assert.equal(LionFilms.get(m.lion,key).from,m.position,m.lion+' '+m.scene+' '+m.position+' → '+key)
  m.done(key,LionFilms.get(m.lion,key).n/30)
  return key
}

// 小院没有固定选片。按播放器实际采用的短首段、长待机出口、片长和停留范围推进。
// 这里只计节目时间，读取和设备合成的等候不计入。
function yard(lion,seed) {
  const random=()=> (seed=seed*16807%2147483647)/2147483647
  random()
  let m=new Mind61(lion,'C',random), t=86/30, moving=0
  m.done('idle',t)
  const moves=[], routines=[], last={}
  const interval={listen:lion==='jade'?45:60,doze:35,knead:45,wash:50}
  while(t<180) {
    m=m.clone()
    const k=m.choose(key=>LionFilms.has(lion,key))
    const clip=LionFilms.get(lion,k)
    assert.equal(clip.from,m.position)
    const seconds=(k==='idle'?247+Math.floor(random()*21):clip.n)/30
    if(k in interval){
      if(k in last)assert(t-last[k]>=interval[k]-1e-6,lion+' 太快重演 '+k)
      last[k]=t+seconds
    }
    if(['passby','dash','walk','run'].includes(k)){
      assert.equal(m.moth,['passby','dash'].includes(k)?-1:1)
      assert.equal(routines.at(-2),'sniff')
      assert(t>=9 && m.cooldown<=0)
      moves.push(t)
    }
    if(k==='approach')moves.push(t)
    if(moves.length>1)assert(moves.at(-1)-moves.at(-2)>20)
    routines.push(k)
    if(['passby','dash','walk','run','approach','away','back','seek','turn','right',
      'square','center','halt','brake','chase','hop','lantern'].includes(k))
      moving+=Math.min(seconds,180-t)
    m.done(k,seconds)
    t+=seconds
    if(['watch','quiet','peek','yawn'].includes(k))t+=.09+random()*.2
  }
  assert(moving<90,lion+' 小院一直在动')
  assert(!routines.includes('tap') && !routines.includes('pet'))
  return {routines,moves,moving}
}

const paths = new Set(), reached = new Set()
for (const lion of lions) {
  // 同一姿态名称必须对应同一幅头、足、三个扣心，不能只比较字符串接点。
  const poses=new Map()
  for(const k of [...Object.keys(Library),...fresh]){
    if(k==='probe')continue
    const clip=LionFilms.get(lion,k)
    assert(LionFilms.has(lion,k) && fs.statSync(resolve(root,clip.src)).size)
    for(const [pose,t] of [[clip.from,clip.track[0]],[clip.to,clip.track.at(-1)]]){
      if(poses.has(pose))assert.deepEqual(t,poses.get(pose),lion+' '+k+' '+pose)
      else poses.set(pose,t)
    }
  }
  assert.equal(poses.size,positions.size)
  for (const kind of ['intro','walk','passby','run','dash','pet','stroke','nuzzle']) {
    const clip=LionFilms.get(lion,kind), old=OldFilms.get(lion,kind)
    assert.equal(clip.src,'films/'+lion+'/'+kind+'.webm')
    assert.notEqual(clip.src,old.src)
    assert(clip.title && clip.n===old.n && fs.statSync(resolve(root,clip.src)).size)
    assert.deepEqual(clip.track,old.track)
  }
  for (const kind of ['tap','gift',...fresh]) {
    const clip = Daily61[lion][kind]
    assert.equal(clip.from,kind==='doze'?'down':'stand')
    assert.equal(clip.to,clip.from)
    assert(clip.title && clip.n===clip.track.length)
    const entry = LionFilms.get(lion,kind)
    assert(LionFilms.has(lion,kind))
    assert.equal(entry.src,'films/'+lion+'/'+kind+'.webm')
    if(!fresh.includes(kind))assert.notEqual(OldFilms.get(lion,kind).src,entry.src)
    assert.equal(entry.track,clip.track)
    assert(fs.statSync(resolve(root,entry.src)).size)
    for (const f of [0,clip.n-1]) assert.deepEqual(clip.track[f],Library[kind==='doze'?'peek':'idle'].track[0])
    for (const row of clip.track) {
      assert.equal(row[4].length,3)
      for (const slot of row[4]) {
        assert(slot.length===5 && slot.every(Number.isFinite))
        assert(slot[3]>0 && slot[4]>=0 && slot[4]<=1)
      }
    }
  }
  const trial = new Mind61(lion,'C')
  trial.trial()
  const bridge=new Mind61(lion,'A')
  bridge.trial()
  assert.deepEqual(bridge.tour,trial.tour)
  assert.deepEqual(trial.tour,['tap'])
  const copy=trial.clone()
  assert.equal(play(copy),'tap')
  assert.equal(trial.tour[0],'tap')
  assert.equal(trial.history.size,0)
  assert.equal(trial.lastSeen.size,0)
  bridge.trial(true)
  assert.equal(play(bridge),'listen')
  const times=Array.from({length:120},(_,i)=>yard(lion,977*(i+1)))
  const all=times.flatMap(r=>r.routines)
  const count=k=>all.filter(name=>name===k).length
  const starts=new Set(times.map(r=>r.routines.slice(0,4).join(' ')))
  assert(starts.size>=8 && count('knead') && count('listen') && count('doze'))
  assert(count('walk')+count('run') && count('passby')+count('dash') && count('approach'))
  assert(times.some(r=>!r.moves.length),lion+' 不应每次都必须出游')
  const still=times.filter(r=>!r.moves.length).length
  const left=count('passby')+count('dash'),right=count('walk')+count('run')
  paths.add([count('listen'),count('knead'),count('wash'),count('doze'),left,right].join(' '))
  console.log(lion,'120 次各三分钟，开头组合/无出游/左/右/回身走近/最高移动占比%',
    starts.size,still,left,right,count('approach'),Math.max(...times.map(row=>row.moving/1.8)).toFixed(1))
  // 不可从正面直切远处；任一段缺片时，小院不能半途困在背姿。
  for(const missing of ['away','back','seek','approach']){
    const m=new Mind61(lion,'C',()=>.5)
    for(let i=0;i<80;i++)assert.notEqual(play(m,k=>k!==missing),'away')
  }
  // 正在走远时抚摸，须回到面前再接人；预读的后半趟不能把抚摸吃掉。
  const far=new Mind61(lion,'C')
  far.tour=['back','seek','approach','watch']
  far.touch('stroke','left')
  far.done('away',4)
  assert.deepEqual(Array.from({length:4},()=>play(far)),['back','seek','approach','petface'])
  assert.equal(far.nextTouch,null)
  for(const left of [true,false]){
    const m=new Mind61(lion,'C')
    m.position='front'
    m.tour=left?['turn','passby','halt']:['right','walk','brake']
    m.moth=left?-1:1
    assert.equal(play(m),left?'turn':'right')
    assert.equal(play(m),left?'passby':'walk')
    m.touch('stroke','right')
    assert.deepEqual([play(m),play(m)],[left?'halt':'brake','petface'])
    assert(!m.moth && m.nextTouch===null && m.cooldown>0)
  }
  for(const [pose,kind,answer] of [['stand','nose','scent'],['stand','stroke','pet'],
    ['down','stroke','stroke'],['side','stroke','siderub'],['belly','stroke','bellyrub']]){
    const m=new Mind61(lion,'C')
    m.position=pose
    m.touch(kind,'left')
    assert.equal(play(m),answer)
    assert.equal(m.position,pose)
  }
  for (const start of positions) {
    for (const intent of ['gift','tap','stroke','nose','surprise']) {
      const m = trial.clone()
      m.position=start
      m.touch('stroke','left')
      m.touch(intent,'right')
      assert.equal(m.tour.length,0)
      let key
      for (let t=0;t<6 && m.nextTouch;t++) key=play(m)
      assert.equal(m.nextTouch,null, start+' '+intent)
      if (intent==='gift') assert.equal(key,'gift')
      if (intent==='stroke' && start==='stand') assert.equal(key,'pet')
    }
  }
  for (const scene of 'ABC') {
    let seed=977
    const m=new Mind61(lion,scene,()=> (seed=seed*16807%2147483647)/2147483647)
    for (let i=0;i<700;i++) {
      if (i%23===6) m.touch(['tap','nose','stroke','gift','surprise'][i%5],i%2?'left':'right')
      reached.add(play(m))
    }
    const onlyIdle=new Mind61(lion,scene)
    onlyIdle.trial()
    for (let i=0;i<6;i++) assert.equal(play(onlyIdle,k=>k==='idle'),'idle')
  }
}
// 近带在腕口之后显出，不能在第一帧就垂到趾尖。
for (const [lion,start,end] of [['red',57,63],['gold',60,75]]) {
  const bands=Daily61[lion].tap.track.map(row=>row[4][0])
  assert.equal(bands[start][4],0)
  assert.equal(bands[end][4],1)
  for(let f=start+1;f<end;f++){
    assert(bands[f][3]<bands[end][3])
    assert(Math.abs(bands[f][4]-bands[f-1][4])<.3)
  }
}
assert.equal(paths.size,6)
for (const k of [...Object.keys(Library),...fresh]) if(k!=='probe') assert(reached.has(k),k)
console.log('六狮三景 12600 次接片，覆盖', reached.size,'条日常、',positions.size,'种接点 × 五类意图，84 条新片来源及轨迹通过。')
