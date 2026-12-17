// V3.2 不改原画或 V3.1 源文件；只给原画台的新进程换动作谱。
const path = require('node:path')
const assert = require('node:assert/strict')
const { bake } = require('../../v31/lion/bake.cjs')
const previous = require('../../v31/lion/gait.cjs')

// F090 落到低位，只压一次。F102–140 顺着手背呼吸，不再用颈部带手上下走。
// 帧，头横、竖、俯仰，胸横、竖，胯横、竖，尾、耳，颌、帘、瞳。
const settle = [
  [87, -2.7, 10.5, -6, -3.1, 6.2, 0.6, 1, 0.18, 0.04, -0.79, 0, -1],
  [89, -3.6, 11.2, -6, -3.8, 7.4, 0.4, 1, 0.14, 0.03, -0.81, 0, -1],
  [90, -5.6, 11.5, -6, -4.3, 8.3, 0.3, 1, 0.11, 0.02, -0.82, 0, -1],
  [94, -7.1, 11.75, -6.2, -5.3, 9.5, 0, 1.7, 0.02, -0.08, -0.85, -1.3, -1],
  [102, -8.1, 12.35, -6.6, -6, 10.4, -0.8, 2.8, -0.17, -0.14, -0.9, -6, -1],
  [110, -8.1, 12.3, -6.6, -6, 10.2, -1, 3, -0.12, -0.1, -0.92, -6, -1],
  [121, -8.1, 12.05, -6.35, -5.7, 9.85, -0.8, 2.25, 0.15, 0.04, -0.86, -6, -0.9],
  [134, -7.7, 11.65, -6.1, -5.4, 9.55, -0.7, 2.4, 0.07, -0.06, -0.89, -6, -0.8],
  [141, -7.4, 11.5, -6, -5.1, 9.4, -0.4, 2.1, -0.08, -0.04, -0.87, -6, -0.7],
  [145, -6.65, 11.5, -6, -4.6, 9, 0, 2, -0.1, 0.02, -0.85, -6, -0.65],
  [146, -5.6, 11.5, -6, -4, 8.6, 0.2, 2, -0.07, 0.04, -0.84, -6, -0.6],
  [147, -3.3, 11.1, -5.9, -3.2, 8.1, 0.4, 2, -0.02, 0.05, -0.82, -5.7, -0.4],
  [150, 0, 9.2, -4, -1.2, 7, 0.8, 1.5, 0.12, 0.1, -0.76, -2, 0.16],
  [154, 0.8, 5, 0, 0.4, 4.2, 1, 1.5, 0.25, 0.19, -0.62, 0, 0.57],
  [163, 0, -2.7, 8.5, 0, -1, 0, 1, -0.13, 0.07, -0.27, 0, 0.22],
  [170, -0.8, -2, 7.5, -0.3, -0.6, 0, 0, -0.05, 0.03, -0.22, -5.9, 0.18],
  [172, -0.8, -2, 7.5, -0.3, -0.6, 0, 0, 0.02, 0.04, -0.24, -6, 0.18],
  [179, -1, -2.2, 7, -0.2, -0.6, 0, 0, 0.08, 0.06, -0.45, 0, 0.23],
]
// 第一镜留给女孩发力。近耳先转，视线才离开地面，胸背只随呼吸。
function watch({ sample, pulse }) {
  const idle = [
    // 头横、竖、俯仰，颌，视线
    [0, 0, 2, -1.4, -0.77, -0.62],
    [67, 0, 2, -1.4, -0.77, -0.62],
    [75, 0, 2, -1.4, -0.77, -0.62],
    [81, -0.18, 1.85, -1, -0.76, -0.07],
    [94, -1.5, -0.35, 2.5, -0.64, -0.06],
    [103, -1.3, -0.25, 1.9, -0.67, -0.09],
    [139, -1.3, -0.25, 1.9, -0.67, -0.09],
    [153, -1.75, 0.4, 0.7, -0.71, -0.24],
    [179, -1.7, 0.26, 0.9, -0.7, -0.24],
  ]
  const x = 665
  return Array.from({ length: 180 }, (_, f) => {
    const [tx, ty, deg, jaw, gaze] = sample(idle, f)
    const breath = (k) => Math.sin(((f - k) * Math.PI) / 36)
    const ear = 0.24 * pulse(f, 71, 76, 82) - 0.046 * pulse(f, 79, 83, 89) + 0.125 * pulse(f, 137, 141, 147)
    const lid = 6 * (pulse(f, 30, 33, 37) + pulse(f, 142, 146, 150))
    const p = [
      0,
      tx,
      ty + 0.57 * breath(5),
      deg,
      tx * 0.38,
      0.49 * breath(0),
      0,
      0.19 * breath(10),
      -0.08 + 0.048 * breath(14),
      ear,
      jaw + 0.021 * breath(7),
      lid,
      gaze,
    ]
    return { f, x, p, feet: [612, 636, 713, 685].map((u) => [u, 0, 0]), blades: previous.names.map(() => [0, 0]) }
  })
}
function score(api, name) {
  if (name === 'watch') return watch(api)
  assert.equal(name, 'nuzzle')
  const rows = previous.score(api, name)
  for (const { f, p } of rows) {
    const k = api.ease(f, 69, 87)
    if (!k) continue
    const target = api.sample(settle, f)
    for (let j = 1; j < p.length; j++) p[j] = k === 1 ? target[j - 1] : p[j] * (1 - k) + k * target[j - 1]
  }
  return rows
}

async function run(work, only) {
  const root = path.resolve(work)
  assert(path.relative(path.resolve(__dirname, '../../../..'), root).startsWith('..' + path.sep))
  const names = ['nuzzle', 'watch']
  assert(!only || names.includes(only))
  for (const name of names) if (!only || only === name) await bake(name, path.join(root, name), __dirname, score)
}
run(process.argv[2], process.argv[3]).catch((e) => {
  console.error(e)
  process.exitCode = 1
})
