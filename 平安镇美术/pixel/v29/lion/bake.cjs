// V2.9 桥镜30 fps。以 V2.7 的原狮画台和 V2.8 的听声次序重排，不改图集与原镜。
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const sharp = require('sharp')
const { studio } = require('../../v27/lion/studio.cjs')
const { play, ready, low, cock, search, up } = require('../../v27/lion/moves.cjs')

function score(api) {
  const { events, point, ear, prop, paw, wag, blink, travel, breath, finish } = play(api)
  events.push(
    [0, '看球'], [14, '探趾'], [48, '松掌'], [78, '蓄力'], [94, '试扑'], [121, '收脚'],
    [155, '耳先'], [159, '抬眼'], [164, '抬头'], [179, '歪听'], [210, '低头'],
    [218, '拨球'], [230, '目送'], [257, '到鞋'], [266, '走近'], [305, '等人'],
    [350, '随蹲'], [374, '嗅掌'], [390, '再探'], [399, '贴颊'], [412, '合帘'],
    [424, '蹭手'], [462, '松开'], [474, '仰望'], [486, '欢喜'], [501, '回看'],
  )
  // 头 x/y/转角、肩 x/y、胯 x/y、尾、耳、颌、帘、视线。试扑时髋先退，脚尖迟于头落下。
  point(10, ...low)
  point(20, -4, 6, -6, -2, 2, 1, 0, .12, .12, -.12, 0, -1)
  point(35, -7, 12, -9, -4, 9, 1, 1, -.18, -.09, -.42, 0, -1)
  point(46, ...low)
  point(60, -4, 5, -4, -2, 2, 1, 0, .08, .12, -.12, 0, -1)
  point(75, ...low)
  point(85, 1, 12, -5, 2, 8, 3, 7, .36, -.23, -.46, 2, -1)
  point(90, 2, 13, -6, 3, 9, 4, 6, .41, -.2, -.47, 1, -1)
  point(97, -4, 2, 1, -3, -1, 2, -1, -.08, .18, .2, 0, -1)
  point(104, -8, 14, -10, -5, 10, 0, 1, -.4, -.1, -.32, 0, -1)
  point(108, -8, 17, -11, -5, 13, 0, 3, -.22, -.23, -.55, 2, -1)
  point(119, ...search)
  point(131, -3, 5, -4, -1, 2, 2, 1, .17, .07, -.09, 0, -1)
  point(141, ...low)
  point(159, ...low)
  paw(0, 14, 21, -68, 18, 11)
  paw(0, 48, 20, -44, 10, -10)
  paw(0, 90, 14, -69, 22, 14)
  paw(0, 121, 16, -44, 10, -10)
  wag(12)
  blink(48)
  breath(53, 40, .7)
  wag(112, .7)
  breath(132, 41, .7)

  ear(155)
  point(164, -5, 8, -9, -2, 4, 1, 0, -.15, 0, -.38, 0, .1)
  point(175, ...ready)
  point(180, -2, -1, 3, -1, 0, 1, 0, .11, .08, .11, 0, 0)
  point(190, ...cock)
  point(202, ...cock)
  blink(196)
  wag(166, .74)
  point(209, ...ready)
  point(215, ...low)
  point(222, -3, 5, -2, 0, 3, 2, 1, .25, .16, -.15, 0, -1)
  point(231, -8, 14, -10, -5, 10, 0, 1, -.38, -.14, -.38, 1, -1)
  point(243, ...search)
  point(257, ...low)
  paw(0, 217, 14, -79, 18, 14)
  paw(0, 242, 17, -44, 9, -8)

  // 球心为世界坐标，直径 35；够到、险些够到、最后一次送到鞋边。
  prop(0, 570, 380)
  prop(20, 590, 380)
  prop(32, 597, 380)
  prop(42, 594, 380)
  prop(58, 592, 380)
  prop(227, 592, 380)
  prop(228, 588, 380)
  prop(232, 566, 383)
  prop(245, 508, 391)
  prop(257, 470, 398)
  prop(280, 493, 418)
  prop(320, 506, 443)

  ear(256, .78)
  point(265, -4, 3, -3, -1, 1, 1, 0, .04, .07, -.12, 0, .3)
  travel(266, 38, -18)
  point(280, -5, 1, 3, -2, 0, 1, 1, .18, .06, .13, 0, .38)
  point(294, -6, 3, 1, -3, 2, 0, 1, -.14, -.03, -.03, 0, .3)
  point(308, -6, 7, -3, -3, 5, 0, 2, -.19, -.08, -.32, 0, .1)
  point(324, ...ready)
  wag(263, .76)
  breath(311, 48, .85)
  blink(317)
  ear(330, .55)
  point(342, ...cock)
  point(353, -3, 3, 6, -1, 1, 1, 0, .13, .06, .02, 0, -.3)
  point(370, -4, 7, -5, -2, 4, 1, 0, -.15, .02, -.25, 0, -.6)
  point(379, -7, 10, -6, -4, 6, 0, 1, -.09, .09, -.38, 0, -.6)
  point(384, -5, 7, -4, -2, 4, 1, 0, .11, .13, -.23, 0, -.4)
  point(389, -6, 9, -6, -3, 5, 1, 0, .05, .08, -.35, 0, -.6)
  ear(383, .57)
  travel(382, 23, -27, [0, 3, 1, 2])
  // 掌前停一下，再由狮子送颊。肩胯前后接力，合帘后才蹭第二回。
  point(397, -6.35, 9, -4.5, -3, 5, 0, 1, -.08, .07, -.25, 0, -.5)
  point(400, -9.15, 9.5, -4, -4, 6, 0, 1, -.14, -.02, -.26, 0, -.45)
  point(407, -8.5, 11, -5, -5, 7, -1, 1, -.21, -.12, -.3, -1, -.5)
  point(412, -10, 12, -7, -6, 8, -1, 2, -.18, -.09, -.24, -2, -.4)
  point(418, -10, 11, -6, -6, 7, -1, 2, .03, -.1, -.18, -6, 0)
  point(431, -8, 7, -1, -5, 4, 0, 0, .12, .03, -.02, -6, 0)
  point(444, -10, 12, -8, -6, 8, -1, 2, -.12, -.08, -.2, -6, 0)
  point(451, -9.5, 10, -6, -6, 7, -1, 2, .04, .02, -.12, -6, 0)
  point(457, -6.5, 8, -3, -4, 5, 0, 1, .05, .06, -.04, -6, 0)
  point(460, -5, 8, -3, -3, 5, 1, 0, .03, .04, -.07, -5.5, 0)
  point(464, -1, 7, -2, -1, 4, 1, 0, .08, .14, -.04, -2, .1)
  wag(411, .88)
  ear(427, .49)
  point(469, 0, 4, 0, 1, 2, 1, 0, .1, .18, .03, 0, .2)
  point(480, ...up)
  point(485, -1, -3, 9, 0, -2, 0, 0, -.04, .1, .22, 0, .9)
  point(491, -2, -4, 11, -1, -3, 0, 0, .06, 0, .35, -6, 1)
  point(497, -1, -4, 11, 0, -3, 0, 0, .04, -.07, .33, -6, 1)
  point(506, ...up)
  point(509, -1, -4, 11, 0, -2, 0, 0, .07, .08, .25, 0, 1)
  ear(470)
  wag(468)
  return finish(510)
}

// 只在本进程分出 knot0 下珠，保留原青带、上珠和金线。钟摆受结翼带动后回荡。
function hangBell(api) {
  const { createCanvas } = require('@napi-rs/canvas')
  const tile = api.art.festival
  const bead = [26, 933 + 41, 9, 29]
  const still = createCanvas(tile.width, tile.height)
  const paint = still.getContext('2d')
  paint.drawImage(tile, 0, 0)
  paint.clearRect(...bead)
  const { ribbon } = api.scene
  let swing = 0, speed = 0, bell
  api.scene.ribbon = (ctx, art, x, y, angle, index, age, size) => {
    assert(index === 0 && age === Infinity)
    ribbon(ctx, { ...art, festival: still }, x, y, angle, index, age, size)
    const d = .89 * size / 2
    ctx.save()
    ctx.translate(x, y + 4)
    ctx.rotate(angle)
    ctx.translate(d, 2.5 * d)
    const m = ctx.getTransform()
    const tilt = Math.atan2(m.b, m.a)
    speed = .78 * speed + .12 * (tilt - swing)
    swing += speed
    ctx.rotate(swing - tilt)
    ctx.drawImage(tile, ...bead, -5 * d, 0, 9 * d, 29 * d)
    ctx.translate(-.5 * d, 23 * d)
    const { e, f } = ctx.getTransform()
    bell = [e, f].map(v => +(v / 3 - 12).toFixed(2)) // 原画台 3 倍采样、12 粒出血。
    ctx.restore()
  }
  return () => bell
}

const scale = n => Math.round(n * 250 / 192)
const source = i => Math.floor((i + .5) * 192 / 250)
const alpha = (raw, x, y) => raw[(source(y) * 192 + source(x)) * 4 + 3]

function cheek(raw, x, y, p) {
  // 在随白须转动的高度取缩放后的真实外轮廓，而非头部包围框。
  const row = Math.round(144 + p[2] * 1.74 - p[3] * .86)
  let i = 0
  while (i < 250 && !alpha(raw, i, row)) i++
  assert(i < 100)
  return [x - 125 + i, y - 247 + row]
}

async function run(work) {
  const folder = path.resolve(work, 'lion')
  assert(path.relative(path.resolve(__dirname, '../../../..'), folder).startsWith('..' + path.sep))
  const api = await studio()
  const { frames, labels } = score(api)
  const bell = hangBell(api)
  fs.mkdirSync(folder, { recursive: true })
  let previous
  const rows = [
    'frame,event,x,y,ballX,ballY,ballCell,cheekX,cheekY,nearX,nearY,nearLift,farX,farY,farLift,' +
    'hindX,hindY,hindLift,backX,backY,backLift,root,headX,headY,deg,sx,sy,hx,hy,tail,ear,jaw,lid,gaze,bellU,bellV',
  ]
  for (const [f, [, p, feet, ball]] of frames.entries()) {
    const x = 720 + scale(p[0]), y = 397
    const raw = api.draw(frames, f)
    for (let i = 3; i < raw.length; i += 4) {
      if (!raw[i]) continue
      const u = (i >> 2) % 192, v = Math.floor(i / 768)
      assert(raw[i] === 255 && u > 0 && u < 191 && v > 0 && v < 191, `F${f} 裁边或半透`)
    }
    const contact = cheek(raw, x, y, p)
    if (f >= 399 && f <= 462) {
      assert(contact[0] >= 574 && contact[0] <= 594 && contact[1] >= 304 && contact[1] <= 325)
      assert(contact.every((v, k) => Math.abs(v - previous[k]) <= 3), `F${f} 贴颊跳点`)
    }
    previous = contact
    assert(feet.slice(0, 2).some(([, h]) => h === 0) && feet.slice(2).some(([, h]) => h === 0))
    const paws = feet.flatMap(([u, lift], i) => {
      const px = 720 + scale(Math.round(u)), py = y + scale(2 + api.floor[i])
      if (!scale(lift)) {
        assert(alpha(raw, px - x + 125, py - y + 247 - 1), `F${f} 脚${i} 悬空`)
        const last = frames[f - 1]?.[2][i]
        if (last && !scale(last[1])) assert.equal(Math.round(u), Math.round(last[0]), `F${f} 滑步`)
      }
      return [px, py, scale(lift)]
    })
    const [bx, by] = ball.map(Math.round)
    const cell = (Math.round((bx - 570) * 28 / (35 * Math.PI)) % 28 + 28) % 28
    if (f === 227 || f === 228) {
      // 掌尚未落地时，趾尖需实碰球的右缘。
      assert([-2, -1, 0, 1, 2].some(dy => alpha(raw, bx + 17 - x + 125, by + dy - y + 247)), `F${f} 拨球落空`)
    }
    rows.push([f, labels[f], x, y, bx, by, cell, ...contact, ...paws, ...p.map(v => +v.toFixed(4)), ...bell()].join(','))
    await sharp(raw, { raw: { width: 192, height: 192, channels: 4 } })
      .png({ compressionLevel: 1 })
      .toFile(path.join(folder, `${String(f).padStart(3, '0')}.png`))
  }
  fs.writeFileSync(path.join(__dirname, 'track.csv'), rows.join('\n') + '\n')
}
run(process.argv[2]).catch(e => {
  console.error(e)
  process.exitCode = 1
})
