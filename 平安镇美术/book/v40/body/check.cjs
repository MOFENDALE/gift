// 从 draw.cjs 的实际装载路径核验三案足底、跑相和背面调用。无需写出帧序列。
const assert = require('node:assert/strict')
const { createCanvas } = require('@napi-rs/canvas')
const { render } = require('../draw.cjs')
const g = createCanvas(1000, 1000).getContext('2d')
const axes = { near: [453, 920], far: [245, 881], hind: [775, 908], back: [610, 863] }
for (const variant of ['A', 'B', 'C', 'black', 'gold', 'white', 'jade', 'pink']) {
  g.clearRect(0, 0, 1000, 1000)
  const p = Object.freeze({ variant })
  const pose = drawBody(g, p)
  assert.deepEqual(pose, lionFeet(p))
  assert.deepEqual(pose.head, { x: 385, y: 390 })
  for (const [key, [x, y]] of Object.entries(axes)) {
    const foot = pose[key]
    assert.deepEqual([foot.x, foot.y, foot.lift], [x, y, 0])
    const a = g.getImageData(x - 10, y - 10, 20, 20).data
    let bottom = -11
    for (let i = 0; i < 400; i++) if (a[i * 4 + 3] >= 128) bottom = Math.floor(i / 20) - 10
    assert.equal(bottom, -1, `${variant} ${key} should end immediately above y=${y}`)
  }
}
for (const [yaw, dx, dy] of [
  [0, 0, 124],
  [1, 260, 72],
  [2, 308, 0],
]) {
  const frame = (phase) => lionFeet({ yaw, run: 1, phase })
  assert.deepEqual(frame(0), frame(1))
  for (const [phase, pair] of [
    [0, ['near', 'back']],
    [0.5, ['far', 'hind']],
  ]) {
    for (const k of pair) {
      const contact = frame(phase)[k]
      for (let i = 0; i <= 41; i++) {
        const dt = i / 100,
          pt = frame(phase + dt)[k]
        assert.equal(pt.lift, 0)
        assert.ok(Math.hypot(pt.x - dx * dt - contact.x, pt.y + dy * dt - contact.y) < 1e-6)
      }
      assert.ok(frame(phase + 0.7)[k].lift > 60)
    }
  }
}
for (const yaw of [0, 1, 2, 2.5, 3, 4, -3]) render({ yaw }, 256)
console.log('Body: 8 standing silhouettes, 3 trot directions and 7 composite views OK')
// 用成图而非仅用谱值验带子：两侧及三拜露出，正背不可从后腿穿出来。
require('../acting/score.js')
for (const [clip, f, visible] of [
  [9, 149, true],
  [10, 22, true],
  [10, 31, true],
  [10, 57, false],
  [10, 85, true],
  [11, 125, true],
  [11, 179, true],
]) {
  const p = LionActs.pose(clip, f)
  const image = render(p, 500).data(),
    bare = render({ ...p, ribbon: 0 }, 500).data()
  assert.equal(!image.equals(bare), visible, `${clip + 1} F${f} 赠带遮挡`)
  assert(image.subarray(455 * 500 * 4).equals(bare.subarray(455 * 500 * 4)), `${clip + 1} F${f} 带尾过低`)
}

console.log('Ribbon: chest, rear occlusion and final bow OK')
