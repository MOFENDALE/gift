// Node，仅校验演员、原格数据和播放器回调。Edge 逐帧观察另用 measure.cjs。
'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {resolve}=require('node:path')
const path=name=>resolve(__dirname,'..',name)
const read=name=>fs.readFileSync(path(name),'utf8')
global.window=global
global.Mind=new Function(read('../v58/mind.js')+'\nreturn Mind')()
for(const name of ['../v58/library.js','../v54/tracks.js','../v60/motion/films.js',
  '../v60/family.js','daily/data.js','daily/listen.js','daily/knead.js','daily/doze.js','daily/scent.js',
  'daily/listen_cuts.js','daily/knead_cuts.js','daily/doze_cuts.js',
  'seams/data.js','cuts.js','mind61.js','shows.js','films.js']){
  if(['seams/data.js','cuts.js'].includes(name) && !fs.existsSync(path(name)))continue
  require(path(name))
}
const source=read('player.js')
new Function(source.replace('Object.freeze({mount})','{mount,outfit,neutral,returnCut}'))()
const {outfit,neutral,returnCut}=LionPlayer
assert.deepEqual(outfit([7,0,-1]),[7,0,-1])
for(const bad of [[0,1],['0',1,2],[8,0,-1],[0,,0]])assert.throws(()=>outfit(bad),RangeError)
assert(!neutral('idle',106))
assert(!neutral('quiet',190))
assert(neutral('quiet',219))
assert.equal(returnCut('idle',106).key,'exit112')
assert.equal(returnCut('quiet',190).key,'quiet190')
let bridges=0

// 每一扇出口都要对得上本狮下一段首格，同时核头心、足轴和露出的扣心。
for(const [key,target] of [['idle','tap'],['quiet','hello'],['watch','petface'],['chase','tap']]){
  let max=0,anchor=0,count=0
  for(const id of Object.keys(Family)){
    const {track}=LionFilms.get(id,key)
    const home=LionFilms.get(id,target).track[0]
    for(const [f,r] of track.entries()){
      if(!neutral(key,f))continue
      max=Math.max(max,Math.hypot(r[0]-home[0],r[1]-home[1]))
      assert.deepEqual(r.slice(2,4),home.slice(2,4))
      for(const [i,[x,y,angle,,v]] of r[4].entries()){
        if(!v)continue
        const [a,b,theta]=home[4][i]
        anchor=Math.max(anchor,Math.hypot(x-a,y-b))
        assert(Math.abs(theta-angle)<.4,key+' F'+f)
      }
      count++
    }
  }
  assert((key==='chase' ? count===0 : count>0) && max<=Math.sqrt(5) && anchor<=Math.sqrt(5),key+' '+max+' '+anchor)
  console.log(key,count,'出口样本，头心最大',max.toFixed(2),'扣心最大',anchor.toFixed(2))
  const waits=[]
  const n=key==='idle'?267:key==='chase'?24:Library[key].n
  if(key==='chase')assert.equal(returnCut(key,n),undefined)
  for(let f=0;f<n;f++){
    const via=returnCut(key,f)
    if(via){
      waits.push(via.cut-f+10)
      if(via.cut===f)for(const lion of Object.keys(Family)){
        if(!LionFilms.has(lion,via.key))continue
        const take=LionFilms.get(lion,via.key),original=LionFilms.get(lion,key)
        assert.equal(take.n,11)
        assert.equal(take.from,original.to)
        assert.equal(take.to,original.to)
        assert.deepEqual(take.track[0],original.track[f])
        assert.deepEqual(take.track.at(-1),original.track[0])
        assert(fs.existsSync(path(take.src)),take.src)
        bridges++
      }
    }else{
      let j=f
      while(!neutral(key,j)){
        assert(j++<n)
      }
      waits.push(j-f)
    }
  }
  const high=Math.max(...waits)
  console.log('回程齐时按谱等待，最大',high,'格 @',waits.indexOf(high),'，超过30格',waits.filter(v=>v>30).length+'/'+n)
}
const exits={listen:[[46,17],[80,20],[132,17]],knead:[[34,18],[82,20],[122,20]],doze:[[44,18],[96,18],[144,18]]}
for(const key in exits){
  let high=0
  for(const lion of Object.keys(Family)){
    const src=LionFilms.get(lion,key)
    for(let f=0;f<src.n;f++){
      const via=returnCut(key,f)
      const [point,length]=exits[key].find(([at])=>at>=f)||[]
      assert.equal(via?.cut,point)
      high=Math.max(high,via?point-f+length-1:src.n-1-f)
      if(f!==point)continue
      const clip=LionFilms.get(lion,via.key)
      assert.equal(clip.n,length)
      assert.equal(clip.n,clip.track.length)
      assert.equal(clip.from,src.from)
      assert.equal(clip.to,src.to)
      assert.deepEqual(clip.track[0],src.track[f])
      assert.deepEqual(clip.track.at(-1),src.track.at(-1))
      assert(fs.existsSync(path(clip.src)),clip.src)
      bridges++
    }
  }
  assert(high<=70)
  console.log(key,'等待到下一段上限（不含加载）',high,'格')
}
console.log('回正片实表与源姿验证',bridges+'/120')
if(process.argv.includes('--final')){
  assert.equal(bridges,120)
  const times={red:[88,242],black:[154,252],gold:[85,194],white:[119,257],jade:[128,260],pink:[213,292]}
  for(const id of Object.keys(Family))for(const key of ['greet','tap','gift']){
    const c=LionFilms.get(id,key)
    if(key==='greet'){
      assert.deepEqual([c.appear,c.endLine],times[id],id+' 画外接线首末格')
      assert(fs.existsSync(path('films/'+id+'/voice.webm')),id+' 中途开声音轨')
    }
    assert.equal(c.src,'films/'+id+'/'+key+'.webm')
    assert.equal(c.track.length,c.n)
    assert(fs.existsSync(path(c.src)))
    if(c.poster)assert(fs.existsSync(path(c.poster)))
  }
}
require('./lifecycle.cjs')(read('player/voice.js')+'\n'+source,Mind).catch(error=>{console.error(error);process.exitCode=1})
