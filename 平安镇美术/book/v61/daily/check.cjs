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
require('../films.js')

const lions = ['red','black','gold','white','jade','pink']
const positions = new Set(Object.values(Library).map(m=>m.to))
positions.delete('show')
function play(m, available) {
  const key = m.choose(available)
  assert.equal(Library[key]?.from,m.position,m.lion+' '+m.scene+' '+m.position+' → '+key)
  m.done(key,(Daily61[m.lion][key] || Library[key]).n/30)
  return key
}

const paths = new Set(), reached = new Set()
for (const lion of lions) {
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
  const copy = trial.clone()
  paths.add(copy.tour.join(' '))
  assert.equal(play(copy),'tap')
  while (copy.tour.length) play(copy)
  assert.equal(trial.tour[0],'tap')
  assert.equal(trial.history.size,0)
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
console.log('六狮三景 12600 次接片，覆盖', reached.size,'条日常、',positions.size,'种接点 × 五类意图，十二条新片首尾对位。')
