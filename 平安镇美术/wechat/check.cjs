// 只验证分包定位、页面生命周期和实际合帧。此桩不是微信模拟器，也不伪造设备性能。
require('./build.cjs')
const assert = require('node:assert/strict'),
  fs = require('node:fs'),
  path = require('node:path')
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const base = path.join(__dirname, 'miniprogram'),
  canvas = createCanvas(800, 450)
let now = 1000,
  scheduled,
  fail = true,
  page,
  audio,
  request
const realNow = Date.now
function query() {
  return {
    in() {
      return this
    },
    select() {
      return this
    },
    fields() {
      return this
    },
    exec(cb) {
      request = cb([{ node: canvas }])
    },
  }
}
canvas.requestAnimationFrame = (fn) => {
  scheduled = fn
  return 1
}
canvas.cancelAnimationFrame = (id) => {
  assert.equal(id, 1)
  scheduled = null
}
canvas.createImage = () => {
  const img = new (require('@napi-rs/canvas').Image)()
  const src = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(img), 'src').set
  Object.defineProperty(img, 'src', {
    set(file) {
      const name = path.join(base, file)
      assert.ok(fs.existsSync(name), file)
      if (fail && name.endsWith('lion1.png')) {
        img.onerror()
        return
      }
      src.call(img, fs.readFileSync(name))
    },
  })
  return img
}
global.wx = {
  createSelectorQuery: query,
  createInnerAudioContext() {
    return (audio = {
      onError(fn) {
        this.fail = fn
      },
      play() {
        assert(fs.existsSync(path.join(base, this.src)))
        this.running = true
      },
      pause() {
        this.running = false
      },
      stop() {
        this.running = false
      },
      destroy() {
        this.destroyed = true
      },
    })
  },
}
global.Page = (p) => {
  page = p
  page.setData = (obj) => Object.assign(page.data, obj)
}
require('./miniprogram/winter/index')
async function main() {
  Date.now = () => now
  page.onReady()
  await request
  assert(page.data.error && !page.data.ready)
  fail = false
  page.retry()
  await request
  assert(page.data.ready && !page.data.error)
  page.toggle()
  assert(audio.running)
  page.sound()
  assert.equal(audio.volume, 0)
  const expected = createCanvas(800, 450),
    film = require('../film/show'),
    images = {}
  for (const name of film.assets) images[name] = await loadImage(path.join(__dirname, '..', name))
  for (const f of [0, 90, 124, 180, 238, 266, 293, 324, 359]) {
    now = page.start + Math.ceil((f * 1000) / 30)
    scheduled()
    assert.equal(page.at, f)
    film.draw(expected.getContext('2d'), images, f, require('../actor/motion'), require('../people/tug'))
    assert(canvas.data().equals(expected.data()), `F${f} 共用演出不一致`)
    if (f === 238) {
      page.onHide()
      assert(!scheduled && !audio.running)
      now += 4000
      page.toggle()
      assert.equal(page.at, 238)
    }
  }
  now = page.start + 12000
  scheduled()
  assert(page.data.ended && !audio.running)
  page.toggle()
  assert.equal(page.at, 0)
  audio.fail()
  assert(page.data.silent)
  page.onUnload()
  assert(!scheduled && audio.destroyed && !page.assets)
  page.retry()
  page.onUnload()
  await request
  assert.equal(page.assets, null)
  console.log('分包图片和音频、失败重载、9 帧逐像素、切后台/续播、结束/重播、音频降级和卸载通过')
}
main()
  .catch((e) => {
    console.error(e)
    process.exitCode = 1
  })
  .finally(() => {
    Date.now = realNow
  })
