const assert=require('node:assert/strict')
const {createCanvas}=require('@napi-rs/canvas')
let page,tick,now=0
global.Page=p=>page=p
global.wx={createOffscreenCanvas:({width,height})=>createCanvas(width,height)}
require('../app/pages/yard')
Date.now=()=>now
global.setTimeout=f=>tick=f
global.clearTimeout=()=>{tick=null}
page.ctx=createCanvas(750,1333).getContext('2d')
const snapshot=()=>Buffer.from(page.ctx.getImageData(0,0,750,1333).data)
for(const n of [1,5,10,20,30,50]){
 page.tiles=new Map()
 page.gifts=Array.from({length:n},(_,slot)=>({slot,preset:true,frame:slot%3}))
 page.render()
 assert.equal(page.pins.length,n)
 if(n===50)assert.equal(new Set(page.tiles.values()).size,3)
 const before=snapshot()
 page.swing(page.gifts[0])
 assert(!before.equals(snapshot()))
 now+=1200
 const last=tick
 tick=null
 last()
 assert.equal(tick,null)
 assert(before.equals(snapshot()),'摆动后不得擦掉旁边的挂饰')
}
const [a,b]=page.gifts
const day=page.tiles.get(a)
page.data.night=true
page.render()
assert.notEqual(day,page.tiles.get(a))
page.swing(b)
page.stop()
assert.equal(tick,null)
console.log('Six densities, stable landing, shared presets, day/night and stop OK')
