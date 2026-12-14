// 仅出垫稿。取原画层，不读 192 格成图；旧编译器的 main 不得执行。
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict')
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const file = path.resolve(__dirname, '../../actor/bake.cjs')
const src = fs.readFileSync(file, 'utf8').split('async function main()')
assert.equal(src.length, 2)
const { scene, retouch, face, tie, sample, mp, footTypes, floor, poseAt, launch } =
  require('node:vm').compileFunction(
    src[0] + `\nreturn {scene,retouch,face,tie,sample,mp,footTypes,floor,poseAt,launch}`,
    ['require', '__dirname'],
    { filename: file },
  )(require('node:module').createRequire(file), path.dirname(file))
const dest = process.argv[2]
fs.mkdirSync(dest, { recursive: true })
// f  行程  头(x y 角)  肩(x y)  胯(x y)  尾根 耳 下颌 眼帘 视线
const keys = [
  [0, 0, 0, 1, 0, 0, 0, 0, 0, 0.03, 0, -0.25, 0, 0],
  [8, 0, 1, -1, 2, 0, -1, 0, 0, 0.22, 0.06, -0.12, 0, 0],
  [12, 0, 1, 0, 2, 0, -1, 0, 0, 0.19, 0.04, -0.16, 6, 0],
  [14, 0, 1, 1, 1, 0, 0, 0, 0, 0.13, 0.04, -0.22, 6, 0],
  [18, 0, 0, 2, 0, 0, 1, 0, 0, 0.02, 0, -0.27, 0, 0],
  [23, 0, -1, 1, -1, 0, 0, -1, 0, -0.15, 0.01, -0.3, 0, 0],
  [31, 0, -1, 0, 1, 0, 0, 0, 0, -0.14, 0, -0.3, 0, 0],
  [34, 0, -1, 0, 1, 0, 0, 0, 0, -0.13, 0.39, -0.29, 0, 0],
  [37, 0, -1, 0, 1, 0, 0, 0, 0, -0.12, -0.11, -0.27, 0, -1],
  [41, 0, -1, 0, 1, 0, 0, 0, 0, -0.1, 0.07, -0.08, 0, -1],
  [48, 0, -5, 5, -6, -1, 2, 0, 0, -0.19, 0.06, 0.1, 0, -1],
  [54, 0, -6, 7, -9, -2, 3, 0, 1, -0.27, 0, 0.06, 0, -1],
  [61, 0, -6, 7, -9, -2, 3, 0, 1, -0.25, 0, 0.06, 0, -1],
  [70, 0, -3, 3, 7, -1, 1, 1, 1, -0.02, 0.25, -0.52, 0, -1],
  [76, 0, -4, 4, 8, -2, 1, 1, 0, 0.06, 0.17, -0.68, 0, -1],
  [82, 0, -6, 8, 2, -3, 4, 0, 0, 0.22, 0.07, -0.75, 1, -1],
  [87, 0, -5, 8, -2, -2, 4, 1, 0, 0.19, 0.02, -0.69, 1, -1],
  [94, 1, -1, 4, 3, 0, 2, 2, 0, -0.08, 0.16, -0.19, 0, -1],
  [101, 2, -1, 6, 0, 0, 4, 2, 1, -0.01, 0, -0.44, 1, -1],
  [110, 4, 0, 11, -5, 1, 8, 3, 5, 0.23, -0.12, -0.68, 1, -1],
  [119, 6, 2, 14, -7, 2, 11, 3, 8, 0.49, -0.24, -0.78, 2, -1],
  [129, 6, 2, 14, -7, 2, 11, 3, 8, 0.5, -0.22, -0.78, 2, -1],
  [132, 5, 2, 15, -8, 2, 12, 3, 9, 0.48, -0.24, -0.72, 2, -1],
  [135, 1, -1, 9, -5, 0, 7, 2, 6, 0.35, -0.14, -0.32, 1, -1],
  [138, -15, -5, -1, 0, -4, -2, 3, 1, 0.02, 0.1, 0.16, 0, -1],
  [141, -35, -8, -3, -2, -6, -5, 3, -5, -0.23, 0.28, 0.4, 0, -1],
  [144, -51, -9, 4, -6, -6, 1, 1, -7, -0.53, 0.13, 0.33, 0, -1],
  [146, -60, -9, 10, -9, -6, 5, 0, -4, -0.58, -0.01, 0.02, 1, -1],
  [148, -65, -10, 15, -11, -6, 11, -1, -1, -0.61, -0.21, -0.3, 4, -1],
  [151, -67, -10, 19, -11, -5, 15, -1, 4, -0.42, -0.35, -0.74, 6, -1],
  [154, -66, -10, 17, -10, -5, 13, 0, 6, 0.16, -0.31, -0.88, 4, -1],
  [157, -65, -9, 16, -8, -4, 12, 0, 5, 0.29, -0.18, -0.8, 0, -1],
  [163, -65, -9, 17, -10, -4, 12, 0, 5, 0.08, 0.05, -0.81, 0, -1],
  [170, -65, -9, 17, -10, -4, 12, 0, 5, -0.03, 0.02, -0.81, 0, -0.1],
  [174, -65, -9, 17, -10, -4, 12, 0, 5, -0.04, 0.06, -0.8, 0, -1],
  [180, -65, -10, 12, -6, -4, 9, 1, 5, -0.21, 0.15, -0.18, 0, -1],
  [188, -65, -10, 12, -6, -4, 9, 1, 5, -0.22, 0.08, -0.18, 0, -1],
  [192, -65, -8, 13, -5, -3, 10, 1, 5, -0.14, 0, -0.27, 6, -1],
  [195, -65, -6, 12, -2, -2, 9, 1, 4, -0.1, 0.15, -0.29, 1, 0],
  [201, -65, -2, 8, 4, 0, 7, 1, 4, -0.06, 0.2, 0, 0, 0],
  [205, -65, -2, 8, 4, 0, 7, 1, 4, -0.03, 0.1, 0, 0, 0],
  [209, -65, -2, 9, 4, 0, 8, 1, 5, -0.01, -0.08, 0, -6, 0],
  [212, -65, -2, 9, 4, 0, 8, 1, 5, 0.02, -0.08, 0, -6, 0],
  [215, -65, -3, 8, 3, 0, 7, 1, 4, 0.03, 0.02, 0, 0, 0],
  [220, -66, -5, 5, -2, -1, 4, 0, 3, 0.12, 0.12, -0.35, 0, -1],
  [225, -70, -4, 2, -4, -1, 1, 0, 1, 0.26, 0.13, -0.41, 0, -1],
  [232, -81, -3, 4, -5, 0, 2, 1, 0, 0.1, -0.03, -0.27, 0, -1],
  [239, -85, -4, 5, -5, -1, 3, 0, 0, -0.12, 0.04, -0.3, 0, -1],
]
// 爪心为世界坐标，不跟随胸腔移动。探出后先撤腕；落地压肩时不把脚抽回。
const tracks = [
  [
    [0, -42, 0, 0],
    [18, -42, 0, 0],
    [21, -42, 4, 6],
    [25, -44, 0, 0],
    [65, -44, 0, 0],
    [72, -51, 12, 13],
    [79, -67, 22, 15],
    [84, -75, 15, 7],
    [87, -74, 14, 6],
    [93, -56, 20, 13],
    [101, -48, 0, 0],
    [134, -48, 0, 0],
    [137, -65, 16, 16],
    [140, -94, 25, 14],
    [143, -119, 16, 8],
    [146, -125, 0, 0],
    [239, -125, 0, 0],
  ],
  [
    [0, -20, 0, 0],
    [136, -20, 0, 0],
    [139, -33, 10, 8],
    [143, -69, 17, 12],
    [148, -89, 0, 0],
    [224, -89, 0, 0],
    [229, -98, 10, 12],
    [234, -109, 0, 0],
  ],
  [
    [0, 43, 0, 0],
    [108, 43, 0, 0],
    [113, 41, 4, -5],
    [117, 40, 0, 0],
    [138, 40, 0, 0],
    [141, 37, 10, -16],
    [145, 17, 19, -22],
    [149, -8, 14, -12],
    [153, -14, 0, 0],
    [219, -14, 0, 0],
    [224, -25, 9, -12],
    [230, -43, 0, 0],
  ],
  [
    [0, 17, 0, 0],
    [137, 17, 0, 0],
    [141, 5, 10, -19],
    [145, -20, 16, -14],
    [151, -45, 0, 0],
    [232, -45, 0, 0],
    [235, -54, 7, -7],
    [239, -65, 0, 0],
  ],
]
// 压下与回程分别取上眼缘原格，不能把合眼倒放当成回弹。
function upperPhase(f, ref, lid) {
  if (ref) return { 336: 2, 337: 4, 338: 7, 340: 9, 341: 10, 343: 12 }[f] ?? (Math.abs(lid) > 1 ? 2 : 0)
  if (f >= 8 && f <= 19) return [1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13][f - 8]
  if (f >= 146 && f <= 158) return [1, 2, 4, 5, 6, 7, 8, 8, 9, 10, 11, 12, 13][f - 146]
  if (f >= 189 && f <= 196) return [1, 3, 5, 7, 9, 10, 11, 12][f - 189]
  return Math.abs(lid) < 0.45 ? 0 : Math.abs(lid) < 1.3 ? 1 : 2
}
function paint(art, f, ref) {
  const pose = (t) => (ref ? poseAt(t) : sample(keys, t))
  const [travel, headX, headY, deg, sx, sy, hx, hy, tail, ear, jaw, lid, gaze] = pose(f)
  const dx = Math.round(travel),
    feet = (ref ? launch : tracks).map((k) => sample(k, f))
  const trail = [tail, ...[2, 4, 6].map((d) => pose(f - d)[9])]
  const swing =
    -0.26 * (tail - trail[3]) +
    (pose(f - 3)[2] - headX) * -0.046 +
    (!ref && f >= 146 && f < 162 ? 0.38 * Math.sin((f - 146) * 0.39) : 0)
  const spine = { tail: trail, flutter: (tail - trail[2]) * 1.45 + swing }
  const turn = (deg * Math.PI) / 180
  const phase = upperPhase(f, ref, lid)
  const pad = art.eyes.getContext('2d')
  pad.clearRect(0, 0, 144, 66)
  pad.drawImage(art.upper, phase * 144, 0, 144, 66, 0, 0, 144, 66)
  const p = {
    x: 0,
    y: 0,
    headX,
    headY,
    turn,
    ear,
    jaw,
    swing,
    spine,
    blink: 0,
    smile: false,
    gaze: gaze === 0 ? 0 : 0.25,
    focus: gaze,
    listening: false,
  }
  const c = createCanvas(960, 960),
    g = c.getContext('2d')
  g.imageSmoothingEnabled = false
  g.translate(480, 960)
  g.scale(960 / 144, 960 / 144)
  g.translate(-58, -121)
  const roots = [
    [32 + sx, 83 + sy],
    [50 + sx, 83 + sy],
    [87 + hx, 91 + hy],
    [74 + hx, 88 + hy],
  ]
  function limb(i) {
    const [x, lift, tilt] = feet[i]
    const flip = i === 0 && !ref && f >= 76 && f <= 88
    scene.leg(
      g,
      art,
      ...roots[i],
      58 + (Math.round(x) - dx) * 0.75,
      121 + (floor[i] - lift) * 0.75 - [3.5, 2.83, 4.17, 3.5][i],
      (tilt * Math.PI) / 180,
      flip ? scene.PAW_ROLL : footTypes[i],
      i < 2 ? 6 : -6,
    )
  }
  limb(3)
  limb(2)
  limb(1)
  scene.drawTail(g, art, p, hx, hy, (hy - sy) * 0.009)
  g.save()
  g.translate(87 + hx, 87 + hy)
  g.transform(1 + (hx - sx) / 52, (hy - sy) / 52, 0, 1 - Math.max(0, sy, hy) * 0.017, 0, 0)
  scene.drawLayer(g, art.body, -87, -87, 87, 87, 0, 0, spine.flutter)
  g.restore()
  tie(g, art, ref ? f : f + 92, hx, hy, swing)
  limb(0)
  const view = ref
    ? f
    : f < 195
      ? 180
      : f <= 201
        ? 254 + ((f - 195) * 8) / 6
        : f <= 215
          ? 266
          : 279 + ((f - 215) * 9) / 6
  face(g, art, p, view)
  const name = ref ? 'r' + f : String(f)
  fs.writeFileSync(path.join(dest, name + '.png'), c.toBuffer('image/png'))
  return { name, dx, feet, headX, headY, turn, lid, phase, view, hx, hy, sx, sy, jaw, gaze, trail }
}
;(async () => {
  const art = {}
  for (const name of ['parts', 'details', 'body', 'turns', 'head', 'gaze', 'festival'])
    art[name] = await loadImage(
      path.join(
        mp,
        ['body', 'turns'].includes(name) ? 'tools/poses/original' : 'miniprogram/assets',
        name + '.png',
      ),
    )
  // 斜脸与特写共用绒睑原稿。正脸（第 3 行）另在 ink.py 逐格描画。
  art.eyes = createCanvas(144, 198)
  art.upper = await loadImage(path.join(__dirname, '../face/upper-C.png'))
  assert.equal(art.upper.width, 15 * 144)
  retouch(art)
  const drawings = [
    217, 324, 298, 300, 302, 305, 308, 311, 314, 318, 335, 336, 337, 338, 340, 341, 343, 347, 351,
  ].map((f) => paint(art, f, true))
  for (let f = 0; f < 240; f++) {
    if ((f >= 120 && f < 129) || (f > 55 && f < 61) || (f > 181 && f < 188) || (f > 201 && f < 205)) continue
    if (
      (f <= 8 && f % 4) ||
      (f > 18 && f < 31 && f % 2) ||
      (f > 41 && f < 119 && f % 2 && !keys.some((k) => k[0] === f)) ||
      (f > 157 && f < 189 && f % 2)
    )
      continue
    drawings.push(paint(art, f, false))
  }
  fs.writeFileSync(path.join(dest, 'layout.json'), JSON.stringify(drawings))
})()
