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
require('../seams/data.js')
require('../films.js')

const lions = ['red','black','gold','white','jade','pink']
const positions = new Set(Object.values(Library).map(m=>m.to))
positions.delete('show')
function play(m, available) {
  const key = m.choose(available)
  assert.equal(Library[key]?.from,m.position,m.lion+' '+m.scene+' '+m.position+' → '+key)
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
  const left=[],right=[],near=[]
  while(t<180) {
    m=m.clone()
    const k=m.choose(key=>LionFilms.has(lion,key))
    const clip=LionFilms.get(lion,k)
    assert.equal(clip.from,m.position)
    const seconds=(k==='idle'?247+Math.floor(random()*21):clip.n)/30
    if(k==='passby'||k==='dash')left.push(t)
    if(k==='walk'||k==='run')right.push(t)
    if(k==='approach')near.push(t)
    if(['passby','dash','walk','run','approach','away','back','seek','turn','right',
      'square','center','halt','brake','chase','hop','lantern'].includes(k))
      moving+=Math.min(seconds,180-t)
    m.done(k,seconds)
    t+=seconds
    if(['watch','quiet','peek','yawn'].includes(k))t+=.35+random()*.9
  }
  assert(left.length && right.length && near.length,lion+' 缺少左行、右行或迎面接近')
  assert(Math.abs(left.length-right.length)<=1,lion+' 偏向一边')
  assert(moving<90,lion+' 小院一直在动')
  const both=Math.max(left[0],right[0])
  if(lion==='gold'||lion==='white'){
    assert.equal(left[0]<right[0],lion==='gold')
    assert(both<35 && both<near[0])
  }
  return [both,near[0],moving/1.8]
}

const paths = new Set(), reached = new Set()
for (const lion of lions) {
  // 同一姿态名称必须对应同一幅头、足、三个扣心，不能只比较字符串接点。
  const poses=new Map()
  for(const k of Object.keys(Library)){
    if(k==='probe')continue
    const clip=LionFilms.get(lion,k)
    assert(LionFilms.has(lion,k) && fs.statSync(resolve(root,clip.src)).size)
    for(const [pose,t] of [[clip.from,clip.track[0]],[clip.to,clip.track.at(-1)]]){
      if(poses.has(pose))assert.deepEqual(t,poses.get(pose),lion+' '+k+' '+pose)
      else poses.set(pose,t)
    }
  }
  assert.equal(poses.size,positions.size)
  for (const kind of ['intro','walk','passby','run','dash']) {
    const clip=LionFilms.get(lion,kind), old=OldFilms.get(lion,kind)
    assert.equal(clip.src,'films/'+lion+'/'+kind+'.webm')
    assert.notEqual(clip.src,old.src)
    assert(clip.title && clip.n===old.n && fs.statSync(resolve(root,clip.src)).size)
    assert.deepEqual(clip.track,old.track)
  }
  for (const kind of ['tap','gift']) {
    const clip = Daily61[lion][kind]
    assert.equal(clip.from,'stand')
    assert.equal(clip.to,'stand')
    assert(clip.title && clip.n===clip.track.length)
    const entry = LionFilms.get(lion,kind)
    assert(LionFilms.has(lion,kind))
    assert.equal(entry.src,'films/'+lion+'/'+kind+'.webm')
    assert.notEqual(OldFilms.get(lion,kind).src,entry.src)
    assert.equal(entry.track,clip.track)
    assert(fs.statSync(resolve(root,entry.src)).size)
    for (const f of [0,clip.n-1]) assert.deepEqual(clip.track[f],Library.idle.track[0])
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
  assert.deepEqual(trial.tour.slice(0,3),['tap','meet','turn'])
  assert(trial.tour.includes('right'))
  const rightEnd=trial.tour.indexOf('right')+1
  assert(trial.tour.slice(0,rightEnd).reduce((n,key)=>n+LionFilms.get(lion,key).n,0)<=14*30)
  const copy = trial.clone()
  paths.add(copy.tour.join(' '))
  assert.equal(play(copy),'tap')
  while (copy.tour.length) play(copy)
  assert.equal(trial.tour[0],'tap')
  assert.equal(trial.history.size,0)
  const times=Array.from({length:120},(_,i)=>yard(lion,977*(i+1)))
  console.log(lion,'120 轮小院，双向均已起步/迎面起步最晚秒数、最高行动占比%',
    ...[0,1,2].map(i=>Math.max(...times.map(row=>row[i])).toFixed(2)))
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
  if(lion==='gold'||lion==='white'){
    const m=new Mind61(lion,'C')
    m.done('idle',8)
    const left=lion==='gold'
    assert.equal(play(m),'meet')
    assert.equal(play(m),left?'turn':'right')
    const step=m.choose()
    assert.equal(step,left?'passby':'walk')
    m.touch('stroke','right')
    m.done(step,Library[step].n/30)
    assert.deepEqual([play(m),play(m),play(m)],[left?'halt':'brake','petface','home'])
    assert.equal(m.nextTouch,null)
    assert(m.untilWalk>0)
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
      if (i%23===6) m.touch(['tap','nose','stroke','gift','surprise'][i%5],'left')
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
for (const k in Library) if(k!=='probe') assert(reached.has(k),k)
console.log('六狮三景 12600 次接片，覆盖', reached.size,'条日常、',positions.size,'种接点 × 五类意图，42 条腰尾新片来源及轨迹通过。')
