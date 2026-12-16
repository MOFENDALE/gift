// 30 fps，旧画台角色尺寸、头部结构和支点不变。每条曲线从本段的动作意图出发。
const { studio } = require('../v27/lion/studio.cjs')
const { play, low, ready, cock, search, up } = require('../v27/lion/moves.cjs')
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict'),
  sharp = require('sharp')
function encounter(api) {
  const { events, point, ear, prop, paw, wag, blink, travel, breath, bow, finish } = play(api)
  events.push(
    [0, '等球'],
    [18, '探掌'],
    [52, '追看'],
    [82, '收掌'],
    [108, '听见'],
    [115, '寻人'],
    [129, '歪头'],
    [164, '人呢'],
    [190, '探身'],
    [239, '发现'],
    [270, '应手'],
    [290, '拜年'],
    [353, '余韵'],
  )
  // 球先到掌边，触球后沿石面滚出去。耳朵听到声音时仍看着球。
  point(9, ...low)
  point(19, -4, 6, -6, -2, 2, 1, 0, 0.12, 0.12, -0.12, 0, -1)
  point(33, -7, 12, -9, -4, 9, 1, 1, -0.18, -0.09, -0.42, 0, -1)
  point(43, ...low)
  point(55, -4, 5, -4, -2, 2, 1, 0, 0.08, 0.12, -0.12, 0, -1)
  point(76, -6, 10, -10, -4, 6, 1, 1, -0.19, -0.12, -0.46, 1, -1)
  point(92, ...low)
  point(108, ...low)
  paw(0, 13, 20, -69, 17, 10)
  paw(0, 46, 19, -44, 8, -10)
  paw(0, 69, 15, -63, 11, 8)
  paw(0, 87, 15, -44, 7, -8)
  prop(0, -113, -14)
  prop(19, -96, -14)
  prop(30, -94, -14)
  prop(38, -97, -14)
  prop(56, -101, -14)
  prop(82, -89, -14)
  prop(110, -114, -14)
  prop(359, -114, -14)
  wag(14)
  blink(47)
  breath(53, 47, 0.72)
  ear(108)
  wag(114, 0.67)
  point(113, -5, 7, -8, -2, 4, 1, 0, -0.1, 0.02, -0.21, 0, 0)
  point(123, ...ready)
  point(128, -2, -1, 3, -1, 0, 1, 0, 0.11, 0.08, 0.11, 0, 0)
  point(139, ...cock)
  point(151, ...cock)
  point(165, ...ready)
  blink(155)
  point(181, ...search)
  point(196, -8, 16, -9, -5, 13, 1, 3, -0.31, 0.06, -0.5, 1, -0.7)
  travel(184, 35, -21)
  wag(194, 0.8)
  point(218, ...search)
  breath(218, 46, 0.5)
  point(238, -7, 9, 2, -3, 7, 1, 1, -0.08, 0.19, -0.24, 0, -0.3)
  ear(239)
  point(253, ...ready)
  point(268, ...ready)
  wag(250, 0.7)
  ear(273)
  point(279, ...up)
  point(285, -2, -1, 6, -1, -2, 0, 0, 0.14, 0.17, 0.27, -4, 0.35)
  bow(290)
  wag(325, 0.75)
  point(359, -2, 0, 5, -1, 0, 0, 0, -0.04, 0.07, 0.17, 0, 0.1)
  return finish(360)
}
async function run(work) {
  assert(
    work &&
      path.relative(path.resolve(__dirname, '../../..'), path.resolve(work)).startsWith('..' + path.sep),
  )
  const folder = path.join(work, 'lion', 'encounter')
  fs.mkdirSync(folder, { recursive: true })
  const api = await studio(),
    { frames, labels } = encounter(api)
  const rows = ['frame,event,root,nearX,nearLift,farX,farLift,hindX,hindLift,backX,backLift,ballX,ballY']
  for (const [f, [, pose, feet, ball]] of frames.entries()) {
    assert(feet.some(([, y]) => y === 0) && ball.length === 2)
    const raw = api.draw(frames, f)
    for (let i = 3; i < raw.length; i += 4)
      if (raw[i]) {
        const x = (i >> 2) % 192,
          y = Math.floor(i / 768)
        assert(x > 0 && x < 191 && y > 0 && y < 191, `${f} clip ${x},${y}`)
      }
    await sharp(raw, { raw: { width: 192, height: 192, channels: 4 } })
      .png({ compressionLevel: 1 })
      .toFile(path.join(folder, `${String(f).padStart(3, '0')}.png`))
    rows.push([f, labels[f], pose[0], ...feet.flatMap(([x, y]) => [x, y]), ...ball].join(','))
  }
  fs.writeFileSync(path.join(folder, 'track.csv'), rows.join('\n') + '\n')
}
run(process.argv[2]).catch((e) => {
  console.error(e)
  process.exitCode = 1
})
