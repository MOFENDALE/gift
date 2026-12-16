// 只读装入 V2.1 烘焙台。保留原图、铰点、四条两骨链、尾三节和绳结；只注入表演时钟、落足与两耳错拍。
const { compileFunction } = require('node:vm')
const { createRequire } = require('node:module')
const path = require('node:path'),
  fs = require('node:fs'),
  assert = require('node:assert/strict')
const actor = path.resolve(__dirname, '../../../actor'),
  file = path.join(actor, 'bake.cjs')
const motion = require(path.join(actor, 'motion.js'))
const sharp = require('sharp')
async function studio() {
  const source = fs.readFileSync(file, 'utf8').replace(/\r/g, '')
  const end = source.indexOf('const frames=Array(90)')
  assert(end > 0 && source.indexOf('retouch(art)\n  const frames') > 0, '原烘焙器变更，先核接口')
  // 不执行原脚本写文件的部分。不覆写受保护的角色源码或原图集。
  const load = compileFunction(
    source.slice(0, end).replace('tie(ctx,art,f,hx,hy,swing)', 'tie(ctx,art,400+elapsed(),hx,hy,swing)') +
      `
 return {art,draw,rest,launch,sample,poseAt,walkFoot,floor,scene,
   install(fn){poseAt=fn},ease,pulse}
 }
 return main()`,
    ['require', '__dirname', 'elapsed'],
    { filename: file },
  )
  const api = await load(createRequire(file), actor, () =>
    frame.length === 1080 ? (clock * 26 * Math.PI * 13) / 1079 : clock,
  )
  const pages = await Promise.all(
    [0, 1].map((n) =>
      sharp(path.join(actor, 'lion' + n + '.png'))
        .ensureAlpha()
        .raw()
        .toBuffer(),
    ),
  )
  function cell(frame) {
    const [page, c] = motion.frames[frame],
      data = pages[page],
      raw = Buffer.alloc(192 * 192 * 4)
    for (let j = 0; j < 192; j++) {
      const offset = ((Math.floor(c / 10) * 192 + j) * 1920 + (c % 10) * 192) * 4
      data.copy(raw, j * 768, offset, offset + 768)
    }
    return raw
  }
  const { poseAt, rest, launch, walkFoot, sample } = api
  const footAt = (f) => rest.map((_, i) => (f < 180 ? walkFoot(f - 90, i) : sample(launch[i], f)))
  const original = motion.frames.map((r, i) =>
    r ? { id: i, cell: r[0] * 100 + r[1], x: r[2], p: poseAt(i), feet: footAt(i) } : null,
  )
  // 原脚本 draw() 用 f 选脸向和翻爪。新时钟在 400 以后，仅使用已签收的斜脸分层。
  let frame, clock
  api.install((t) => frame[Math.max(0, clock + t - 400)][1])
  const head = api.scene.drawHead
  api.scene.drawHead = (ctx, art, p) => {
    const first = p.ear,
      second = frame[Math.max(0, clock - 2)][1][9] * 0.82
    let ear = 0
    head(ctx, art, {
      ...p,
      get ear() {
        return ear++ ? second : first
      },
    })
  }
  function draw(sequence, i) {
    const [id, p, feet] = sequence[i]
    if (id !== null) return cell(id)
    clock = i
    frame = sequence
    for (let k = 0; k < 4; k++) launch[k] = [[400, ...feet[k]]]
    // 绦尖顺风单独延迟，使用连续时钟；换脚不靠平移整张图。
    return api.draw(api.art, 400).raw
  }
  return { ...api, cell, original, draw }
}
module.exports = { studio, motion }
