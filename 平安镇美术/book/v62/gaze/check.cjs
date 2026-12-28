// Offline exercise of the actual Canvas pen. No browser, no user data, no video reads.
'use strict'
const assert = require('node:assert/strict')
const { createHash } = require('node:crypto')
const path = require('node:path')
const { createCanvas, Image, Path2D } = require('@napi-rs/canvas')
const base = path.resolve(__dirname, '../../v61')
const lions = ['red', 'black', 'gold', 'white', 'jade', 'pink']
global.window = global
global.Path2D = Path2D
let atlas
global.Image = class extends Image {
  constructor() { super(); atlas = this }
  set src(url) { super.src = Buffer.from(url.split('base64,')[1], 'base64') }
}
global.document = { createElement: tag => {
  assert.equal(tag, 'canvas')
  return createCanvas(144,144)
}}
for (const script of [
  '../v58/library','../v60/motion/films','daily/data','daily/listen','daily/knead',
  'daily/doze','daily/scent','daily/listen_cuts','daily/doze_cuts','daily/knead_cuts',
  'seams/data','cuts','films','../v62/tracks','../v62/rest/data'
]) require(path.resolve(base, script + '.js'))
global.Before62 = { LionFilms }
require('../mind.js')
require('./gaze.js')
const motion = {...Motion62, ...Rest62}
const keys = new Set([
  ...Object.keys(motion), 'intro','idle','quiet','watch','sniff','petface','pet','stroke','nuzzle',
  'peek','settle','rise','sit','up','hello','nose','hop','stretch','wash','yawn','approach',
  'snuggle','lieback','siderub','bellyup','curlback','bellyrub','scent','tap','gift',
  ...Object.keys(Daily61.red).filter(k => /^(listen|knead|doze|exit|quiet|watch)\d*$/.test(k))
])
const canvas = createCanvas(384,384)
const ctx = canvas.getContext('2d')
const draw = Gaze62.draw
const video = new Proxy({}, { get() { throw Error('unexpected access to the file:// video') } })
function paint(id,key,f,x,y) {
  const track = LionFilms.get(id,key).track[f]
  ctx.resetTransform()
  ctx.clearRect(0,0,384,384)
  ctx.translate(192-track[0], 192-track[1])
  return draw(ctx, video, id, key, f, track, x,y)
}
function pixels() {
  return ctx.getImageData(0,0,384,384).data
}
function signature(id,key,f) {
  paint(id,key,f,-1,.4)
  return createHash('sha256').update(pixels()).digest('hex')
}
function pupil(id,key,f,x,y) {
  assert(paint(id,key,f,x,y), id+' '+key+' '+f)
  let cx=0, cy=0, n=0
  const data=pixels()
  for (let i=0; i<data.length; i+=4) {
    if (data[i+3]>230 && data[i]+data[i+1]+data[i+2]<170) {
      cx+=(i/4)%384
      cy+=Math.floor(i/(4*384))
      n++
    }
  }
  assert(n>300,id+' '+key+' dark area '+n)
  return [cx/n,cy/n]
}

async function verify() {
  await atlas.decode()
  assert.equal(atlas.naturalWidth, 720)
  assert.equal(atlas.naturalHeight, 12*144)
  const original = [698,301]
  for (const args of [
    ['unknown','intro',0,original,1,1], ['red','missing',0,original,1,1],
    ['red','intro',90,original,1,1], ['red','intro',0,null,1,1],
    ['red','intro',0,original,NaN,1], ['red','intro',0,original,0,0]
  ]) assert.equal(draw(ctx,video,...args),false)
  assert(!pixels().some(v=>v))
  const painted = new Set()
  let total=0, visible=0, seen=0
  for (const id of lions) {
    for (const [key,f] of [['intro',0],['quiet',0],['turn',49],['right',49]]) {
      const left=pupil(id,key,f,-1,0), right=pupil(id,key,f,1,0)
      const up=pupil(id,key,f,0,-1), down=pupil(id,key,f,0,1)
      assert(right[0]>left[0]+6 && down[1]>up[1]+6,
        JSON.stringify({id,key,left,right,up,down}))
    }
    painted.add(signature(id,'intro',0))
    for (const key of keys) {
      const cut = /^(listen|knead|doze|quiet|watch|exit|hesitation)(\d+)$/.exec(key)
      if (!cut) continue
      const original = cut[1] === 'exit' ? 'idle' : cut[1]
      assert.equal(signature(id,key,0),signature(id,original,+cut[2]),id+' '+key+' first frame')
    }
    for(const [key,f] of [['doze',80],['wash',59],['wash',90],['right',58],['turn',58]]) {
      assert(!paint(id,key,f,1,1),id+' '+key+' '+f)
      assert(!pixels().some(v=>v))
    }
    for(const key of keys) {
      const shot=LionFilms.get(id,key)
      assert.equal(shot.track.length,shot.n)
      const live=motion[key]
      if(live) assert.equal(live.eyes.length,shot.n)
      let hits=0
      for(let f=0; f<shot.n; f++) {
        const point=shot.track[f]
        // One full pass per shared sequence, plus each independent tap/gift.
        if (id !== 'red' && !live && key !== 'tap' && key !== 'gift' && f%19) continue
        const ok=paint(id,key,f, f%2 ? -1 : 1, -.7)
        if (live && live.eyes[f][2]>=.62) assert(!ok, id+' '+key+' closed '+f)
        if (ok) hits++
        total++
        if(f%18===0) {
          const m=ctx.getTransform()
          assert.deepEqual([m.a,m.b,m.c,m.d,m.e,m.f],[1,0,0,1,192-point[0],192-point[1]])
          assert.equal(pixels().some(v=>v),ok,id+' '+key+' '+f)
        }
      }
      if(id==='red') {
        assert(hits>0, key+' never draws')
        seen++
      }
      visible+=hits
      assert(!draw(ctx,video,id,key,shot.n,original,1,1),key+' overrun')
    }
  }
  assert.equal(painted.size,lions.length)
  console.log('Canvas',lions.length,'palettes,',seen,'active keys of',keys.size,
    'checked',total,'wrote',visible,'kept base',total-visible)
}
verify().catch(e=>{console.error(e);process.exitCode=1})
