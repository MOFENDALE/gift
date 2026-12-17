const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict')
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const sharp = require('sharp')
const { sin, cos, round, PI } = Math
// O 版没有导出：仅加载 main() 之前的原函数声明，绝不执行图集写出。
const file = path.resolve(__dirname, '../../../actor/bake.cjs')
const src = fs.readFileSync(file, 'utf8'),
  end = src.indexOf('async function main()')
assert(end > 0, '请核对 O 画台接口')
const api = require('node:vm').compileFunction(
  src.slice(0, end) +
    '\nreturn {scene,face,tie,retouch,mp,rest,footTypes,floor,sample,pulse,ease,SIZE,BORDER,SCALE,SS}',
  ['require', '__dirname'],
  { filename: file },
)(require('node:module').createRequire(file), path.dirname(file))
const { scene, face, tie, retouch, mp, footTypes, floor, pulse, ease, SIZE, BORDER, SCALE, SS } = api
const rows = require('./score.cjs')(api)
function draw(art, row) {
  const { f, p, feet, blades } = row
  const [headX, headY, deg, sx, sy, hx, hy, tail, ear, jaw, lid, focus] = p
  const prev = (delay, i) => rows[Math.max(0, f - delay)].p[i]
  const trail = [tail, prev(2, 7), prev(4, 7), prev(6, 7)]
  const swing =
    -0.26 * (tail - trail[3]) +
    0.046 * (headX - prev(3, 0)) +
    0.34 * pulse(f, 281, 286, 292) -
    0.22 * pulse(f, 286, 292, 300)
  const spine = { tail: trail, flutter: (tail - trail[2]) * 1.45 + swing }
  const pose = {
    x: 0,
    y: 0,
    headX,
    headY,
    turn: (deg * PI) / 180,
    ear,
    otherEar: prev(2, 8) * 0.82,
    jaw,
    swing,
    spine,
    blink: Math.abs(lid) / 6,
    smile: lid < 0,
    gaze: 0,
    focus,
    listening: false,
  }
  const c = createCanvas((SIZE + 2 * BORDER) * SS, (SIZE + 2 * BORDER) * SS),
    ctx = c.getContext('2d')
  ctx.imageSmoothingEnabled = false
  ctx.scale(SS, SS)
  ctx.translate(BORDER + 96, BORDER + 192)
  ctx.scale(SCALE, SCALE)
  ctx.translate(-58, -121)
  const roots = [
    [32 + sx, 83 + sy],
    [50 + sx, 83 + sy],
    [87 + hx, 91 + hy],
    [74 + hx, 88 + hy],
  ]
  function limb(i) {
    const [x, h, angle] = feet[i],
      a = (angle * PI) / 180
    const [dx, dy] = blades[i]
    const u = 58 + x / SCALE,
      v = 121 + (floor[i] - h) / SCALE - [3.5, 2.83, 4.17, 3.5][i] - Math.abs(sin(a)) * 7.5
    scene.leg(
      ctx,
      art,
      roots[i][0] + dx,
      Math.min(roots[i][1] + dy, i < 2 ? 99 : 101),
      u,
      v,
      a,
      footTypes[i],
      (i < 2 ? 6 : -6) * (1 + h / 42),
    )
  }
  limb(3)
  limb(2)
  limb(1)
  scene.drawTail(ctx, art, pose, hx, hy, (hy - sy) * 0.009)
  ctx.save()
  ctx.translate(87 + hx, 87 + hy)
  ctx.transform(1 + (hx - sx) / 52, (hy - sy) / 52, 0, 1 - Math.max(0, sy, hy) * 0.017, 0, 0)
  scene.drawLayer(ctx, art.body, -87, -87, 87, 87, 0, 0, spine.flutter)
  ctx.restore()
  tie(ctx, art, 400 + f, hx, hy, swing)
  // knot0 图块的菱扣心在 (30,20.5)，图块中心 (30,38.5)。先扣内转，再算绦带外转。
  const offset = ((38.5 - 20.5) * 0.89 * 0.86) / 2
  row.knot = [
    Math.floor(96 + (27 + hx - 4 * sin(swing * 0.42) + offset * sin(swing * 0.77)) * SCALE),
    Math.floor(192 + (-40 + hy + 4 * cos(swing * 0.42) - offset * cos(swing * 0.77)) * SCALE),
  ]
  limb(0)
  // O 版正脸早段的瞥球会叠画偏瞳，转正第一格即切到它的平视档。
  const t = ease(f, 424, 439)
  face(ctx, art, pose, round(8 * t * t * (3 - 2 * t)) === 8 ? 270 : 254 + 8 * t)
  const image = c.data()
  // 始终在加边的台面上先画；落脚、冠顶和尾尖都不能裁到邻格。
  const lo = SS * BORDER,
    hi = SS * (SIZE + BORDER)
  for (let y = 0; y < c.height; y++) {
    for (let x = 0; x < c.width; x++) {
      if (x >= lo && x < hi && y >= lo && y < hi) continue
      if (image[(y * c.width + x) * 4 + 3]) throw new Error(`F${f} 越界 ${x / SS - BORDER},${y / SS - BORDER}`)
    }
  }
  // Canvas 数据已乘透明度，按面积还原像素色。直接按 RGBA 缩小会给白绒加黑边。
  const raw = Buffer.alloc(SIZE * SIZE * 4)
  for (let y = 0; y < SIZE; y++)
    for (let x = 0; x < SIZE; x++) {
      let a = 0,
        r = 0,
        g = 0,
        b = 0
      for (let v = 0; v < SS; v++) {
        let i = ((lo + y * SS + v) * c.width + lo + x * SS) * 4
        for (let u = 0; u < SS; u++, i += 4) {
          r += image[i]
          g += image[i + 1]
          b += image[i + 2]
          a += image[i + 3]
        }
      }
      if (a < 128 * SS * SS) continue
      const i = (y * SIZE + x) * 4
      raw[i] = round((r * 255) / a)
      raw[i + 1] = round((g * 255) / a)
      raw[i + 2] = round((b * 255) / a)
      raw[i + 3] = 255
    }
  return raw
}
async function main(folder, mode) {
  assert(folder && (!mode || mode === '--verify'), 'node bake.cjs <工作盘/lion> [--verify]')
  const verify = mode === '--verify'
  assert(path.relative(path.resolve(__dirname, '../../../..'), path.resolve(folder)).startsWith('..' + path.sep))
  const art = (api.art = {})
  for (const name of ['parts', 'details', 'body', 'turns', 'eyes', 'head', 'gaze', 'festival']) {
    const root = ['body', 'turns'].includes(name) ? 'tools/poses/original' : 'miniprogram/assets'
    art[name] = await loadImage(path.join(mp, root, name + '.png'))
  }
  retouch(art)
  require('./face.cjs')(api)
  if (!verify) fs.mkdirSync(folder, { recursive: true })
  const csv = [
    'frame,root,near,far,hind,back,rise,knotX,knotY,nearY,farY,hindY,backY,nearLift,farLift,hindLift,backLift,headX,headY,deg,shoulderX,shoulderY,hipX,hipY,tail,ear,jaw,lid,gaze',
  ]
  for (const row of rows) {
    const { f, root, rise, feet, p } = row
    const raw = draw(art, row)
    const contact = feet.map(([x, h], i) => {
      if (h) return ''
      assert(!rise && raw[((191 + floor[i]) * 192 + 96 + x) * 4 + 3], `F${f} 掌${i} 未着地`)
      if (f && !rows[f - 1].feet[i][1])
        assert.equal(rows[f - 1].root + rows[f - 1].feet[i][0], root + x, `F${f} 掌${i} 滑步`)
      return x
    })
    assert.equal(
      contact.every((x) => x === ''),
      f >= 260 && f < 282,
    )
    csv.push(
      [
        f,
        root,
        ...contact,
        rise,
        ...row.knot,
        ...contact.map((x, i) => (x === '' ? '' : 191 + floor[i])),
        ...feet.map((v) => v[1]),
        ...p.map((n) => +n.toFixed(4)),
      ].join(','),
    )
    const output = path.join(folder, `${String(f).padStart(3, '0')}.png`)
    if (verify) {
      const decoded = await sharp(output).raw().toBuffer()
      assert(raw.equals(decoded), `F${f} 原格不符`)
    } else {
      await sharp(raw, { raw: { width: SIZE, height: SIZE, channels: 4 } })
        .png({ compressionLevel: 1 })
        .toFile(output)
    }
  }
  const track = path.join(__dirname, 'track.csv'),
    data = csv.join('\n') + '\n'
  if (verify) {
    assert(fs.readFileSync(track, 'utf8').replace(/\r/g, '') === data, '脚谱不符')
    console.log(`已逐粒核对 ${rows.length} 格与 track.csv`)
  } else fs.writeFileSync(track, data)
}
main(process.argv[2], process.argv[3]).catch((err) => {
  console.error(err)
  process.exitCode = 1
})
