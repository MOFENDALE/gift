// Replay the same costume clock on one Canvas per shot. Sample the overlay after all intervening frames.
const { createCanvas, Path2D, loadImage } = require('@napi-rs/canvas')
const fs = require('node:fs')
const path = require('node:path')
const [manifest, out] = process.argv.slice(2)
const rows = JSON.parse(fs.readFileSync(manifest))
const chosen = JSON.parse(fs.readFileSync(path.join(out, 'chosen.json')))
global.window = global
global.Path2D = Path2D
global.OffscreenCanvas = createCanvas
require('../../v60/gifts/ornaments.js')
async function check(id, frames) {
  const base = await loadImage(path.join(out,id+'-show.jpg'))
  const board = createCanvas(base.width, base.height)
  const b = board.getContext('2d')
  b.drawImage(base,0,0)
  const film = createCanvas(320,180)
  const c = film.getContext('2d')
  c.scale(.25,.25)
  const track = rows[id].greet.track
  for (let f=0;f<track.length;f++) {
    c.clearRect(0,0,1280,720)
    Ornaments.bands(c,track[f][4],[1,3,2],f ? 1/30 : 0)
    const n=frames.indexOf(f)
    if (n>=0) b.drawImage(film,n%5*320,Math.floor(n/5)*196+16)
  }
  fs.writeFileSync(path.join(out,id+'-worn.jpg'),board.toBuffer('image/jpeg',95))
}
;(async () => {
  for (const [id,frames] of Object.entries(chosen)) await check(id,frames)
})().catch(e => {console.error(e);process.exitCode=1})
