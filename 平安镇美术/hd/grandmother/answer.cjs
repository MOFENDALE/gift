// 西院 · 只读锁定的 45° 立绘；镜像之前仍使用 draw.cjs 的原画坐标。
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const { study } = require('../family/draw.cjs')
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')

function ease(f, a, b) {
  const u = Math.max(0, Math.min(1, (f - a) / (b - a)))
  return u * u * (3 - 2 * u)
}

function expression({ c, at, dot, p, l, clip, grad }, f) {
  const gaze = ease(f, 309, 315), smile = ease(f, 313, 320) - 0.12 * ease(f, 325, 331)
  const open = 1 - 0.32 * ease(f, 310, 314) + 0.18 * ease(f, 314, 318) - 0.07 * smile
  l('#d17a54', 2.1, 'M174 125Q205 115 249 128M197 132L231 133M245 114L262 125')
  function eye() {
    const lid = 'M-32 4Q-9-23 16-15Q30-10 31 4Q4 17-17 9Z'
    at(0, 4 * (1 - open), 0, 1, () => {
      c.scale(1, open)
      p('#ffefd4', lid)
      clip(lid, () => {
        c.translate(6 + gaze * 4, -3 + gaze * 10)
        dot(0, 0, 17, 19, '#431f2e')
        dot(0, 2, 14, 17, grad(0, -4, 0, 19, '#452337', '#843520', '#f48936'))
        dot(1, -2, 10, 14, '#271628')
        dot(7, -8, 4.3, 4.6, '#fff8cf')
        dot(-4, -2, 1.9, 1.7, '#fff8cf')
      })
      p('#442536', 'M-38 2L-32-1C-18-22 13-29 26-11Q33-3 31 5Q26-10 12-12Q-6-16-24 6L-29 9Z')
      l('#bb6850', 2.7, 'M-29-10Q-12-31 12-24M-19 8Q0 16 17 11')
    })
    l('#a55540', 2.5, 'M-29 14Q-18 25 2 21M18 16L28 10M-36 4L-48-1M-36 9L-48 12M-34 15L-41 20')
    c.translate(0, 3 * gaze - 6 * smile)
    p('#574354', 'M-43-29Q-24-62 11-55L28-41L22-43L21-39L9-44L12-40Q-17-51-43-29Z')
    l('#aea0a4', 2.6, 'M-29-42Q-16-53 5-51M9-50L15-47')
  }
  at(214, 183, -3, 1, eye)
  at(291, 176, 0, 0.66, eye)
  l('#ab473e', 2.4, 'M167 233L173 227M177 235L182 228M186 237L191 231M293 226L298 222')
  p('#dd7752', 'M250 211Q268 206 280 218L291 217Q284 228 263 225L254 221Z')
  l('#aa4b3f', 2.8, 'M255 222Q250 221 253 214M264 224L269 223M278 223L286 220')
  l('#ffefc0', 4, 'M269 209L282 214')
  at(247, 252 - smile * 2, 0, 1, () => {
    c.scale(0.70 + 0.17 * smile, 0.24 + 0.52 * smile)
    c.translate(-247, -250)
    p('#741d2d', 'M198 245Q236 263 287 235Q283 275 253 282Q223 281 198 245')
    p('#ff8762', 'M231 267Q248 258 265 265Q251 287 231 267')
    p('#fff4cb', 'M207 249Q241 259 284 239L279 248Q245 266 217 256Z')
    l('#993338', 4, 'M199 245Q234 261 285 236')
  })
  l('#ca7050', 2.4, 'M217 222Q197 223 191 230L181 247M279 226Q295 226 296 244M227 288L246 291')
  l('#ffe0a3', 3.4, 'M188 247L186 257M231 285Q248 291 265 281')
}

function arm({ c, p, l, at, grad, twig, ink, sun }, f) {
  const lift = ease(f, 316, 328), turn = ease(f, 317, 329)
  const beckon = ease(f, 327, 331)
  const ex = 164 + 36 * lift, ey = 609 - 14 * lift
  // 肘朝镜头折，前臂过水平时透视缩短，袖口绕腕转，手掌稍晚翻开。
  const dx = 61 + 6 * lift, dy = 204 * Math.cos(lift * 2.65)
  const length = Math.hypot(dx, dy), angle = Math.atan2(-dx, dy) * 180 / Math.PI
  assert(length <= 214 && Math.hypot(ex - 146, ey - 353) < 258)
  const cloth = grad(104, 600, 267, 550, '#4a1d39', '#8c203d', '#bb3536', '#eb6434')
  p(cloth, `M99 398Q148 311 219 407Q249 463 ${ex + 71} ${ey - 26}Q${ex + 83} ${ey + 71} ${ex} ${ey + 77}Q107 691 90 554Z`, ink, 6)
  p('#d94830', `M194 391Q225 416 239 484L218 464L229 514L195 479L203 504L174 443Z`)
  l('#ffb869', 6, `M201 401Q233 444 ${ex + 65} ${ey - 43}`)
  at(ex, ey, angle, 1, () => {
    p(grad(-72, 0, 71, 0, '#d44834', '#94243e', '#53203b'), `M-74 ${length - 24}Q-92 35-74-21Q-58-87 11-72Q79-60 77 15L68 ${length - 23}Z`, ink, 6)
    p('#6e213d', `M-64-11L-18 28L-25 11L36 46L62 14L62 ${length - 18}L-64 ${length - 22}Z`)
    l('#ff994b', 6, 'M-72 18Q-82-37-39-59')
    twig(-43, 32, 0.72, 63, true)
  })
  const tilt = 163 - 146 * turn - 22 * beckon
  at(ex + dx, ey + dy, tilt, 1, () => {
    c.scale(0.82 + 0.14 * turn, 1 - 0.48 * Math.sin(turn * Math.PI) - 0.08 * beckon)
    const skin = grad(-51, -10, 48, -101, '#b54e44', '#f59a5f', '#ffcc8b', '#ffe7ae')
    p(skin, 'M-26 13Q-28-20-43-31L-60-57Q-63-70-51-65L-33-50Q-29-49-30-56L-39-96C-41-109-27-110-24-100L-13-68L-14-115C-12-128 2-127 3-113L6-68L12-107C15-119 29-116 28-103L23-62L36-87C43-98 53-91 50-80L39-42Q38-23 25-13L24 13Z', '#72283a', 4.5)
    p('#e88254', 'M-37-36Q-25-43-14-29L-6-14Q19-18 36-36L24-9L22 12L-24 12Z')
    l('#bc5947', 2.5, 'M-32-45Q-15-41-14-23M-17-51Q4-58 22-50M-14-44L13-43L6-28M-30-81L-25-82M-9-91L-3-91M16-85L21-84M35-69L40-67')
    l('#fff1ba', 3, 'M-9-114Q-5-125 0-113M16-107Q21-115 25-104M39-86Q45-94 47-84M44-70L36-44')
  })
  at(ex + dx, ey + dy, angle, 1, () => {
    p('#ffce85', 'M-61-22L59-24L58 9Q0 21-57 10Z', '#793040', 5)
    p(grad(-73, 0, 70, -32, '#823649', '#4e2341', '#271d39'), 'M-82-79Q-2-54 78-79L73-6Q6 15-75-5Z', ink, 6)
    l('#e8a451', 5, 'M-79-69Q2-45 75-69M-74-14Q5 5 72-15')
    l(sun, 2.5, 'M-52-12L16-9M-73-68L-22-58')
    twig(-18, -28, 0.41, 67, true)
  })
}

function render(stand, f) {
  const frame = createCanvas(1200, 3000), ctx = frame.getContext('2d')
  const lean = ease(f, 311, 323) - 0.15 * ease(f, 325, 331)
  const nod = ease(f, 310, 318) - 0.32 * ease(f, 321, 329)
  let eyes
  ctx.translate(730, 200)
  ctx.scale(-2, 2)
  study(ctx, tools => {
    const { c, clip, at, grannyHead } = tools
    const original = () => c.drawImage(stand, -227.5, -19, 522.5, 1419)
    // 旧指尖越过分层线，沿围裙切到 y=952 再纳入整幅裤脚。
    clip('M-230 910H199L200 952H300V1400H-230Z', original)
    c.transform(1, 0, -0.024 * lean, 1, 910 * 0.024 * lean, 0)
    arm(tools, f)
    // 沿原围裙外沿分出远袖，保留近臂、领口和下摆。髋下不动。
    clip('M-229 267H-47L66 282L123 311L156 344L183 360Q225 480 195 575Q192 641 179 653Q202 791 199 910H-229Z', original)
    at(38, 306 + 4 * nod, 9 + 6 * nod, 1, () => {
      c.translate(-143, -310)
      const { a, b, c: k, d, e, f: y } = c.getTransform()
      eyes = [a * 252.5 + k * 179.5 + e, b * 252.5 + d * 179.5 + y].map(n => +n.toFixed(2))
      grannyHead(() => expression(tools, f))
    })
  })
  // 雪光压在探出去的指尖，屋内暖光收住背面的蓝边。
  ctx.resetTransform()
  ctx.globalCompositeOperation = 'source-atop'
  const spill = ctx.createLinearGradient(25, 0, 1180, 0)
  spill.addColorStop(0, '#94c9ff30')
  spill.addColorStop(0.30, '#94c9ff00')
  spill.addColorStop(0.69, '#ffaf5100')
  spill.addColorStop(1, '#ffaf512a')
  ctx.fillStyle = spill
  ctx.fillRect(0, 0, 1200, 3000)
  return { frame, eyes }
}

async function main(dir) {
  assert(dir, 'node answer.cjs 输出目录')
  const stand = await loadImage(path.join(__dirname, 'stand.png'))
  assert.deepEqual([stand.width, stand.height], [1045, 2838])
  fs.mkdirSync(dir, { recursive: true })
  const track = {}
  for (let f = 306; f <= 331; f++) {
    const { frame, eyes } = render(stand, f)
    const ctx = frame.getContext('2d')
    for (const x of [0, 1199]) assert(!ctx.getImageData(x, 0, 1, 3000).data.some(v => v), `${f} 截边 ${x}`)
    assert.equal(ctx.getImageData(906, 2999, 1, 1).data[3], 255)
    if (f >= 320) assert(!ctx.getImageData(0, 1980, 325, 120).data.some(v => v), `${f} 旧指尖残留`)
    track[f] = eyes
    fs.writeFileSync(path.join(dir, `${f}.png`), frame.toBuffer('image/png'))
    console.log(f, eyes)
  }
  fs.writeFileSync(path.join(dir, 'eyes.json'), JSON.stringify(track, null, 2) + '\n')
}
// 单独读回片场成品出板，不触碰已对齐的眼位或透明序列。
async function sheet(dir) {
  const board = createCanvas(3000, 2080), g = board.getContext('2d')
  const paper = '#f7edda', teal = '#223849', red = '#ae372a'
  const poses = [
    [306, '门内等候', 129, 400], [315, '低眼认出', 96, 430],
    [320, '屈肘起手', 0, 1470], [325, '掌心转出', 0, 905], [331, '胸前轻招', 0, 718],
  ]
  g.fillStyle = paper
  g.fillRect(0, 0, 3000, 2080)
  g.fillStyle = teal
  g.font = '600 74px "Noto Serif SC"'
  g.fillText('西院门内 · 外婆应声', 86, 116)
  g.font = '400 34px "Microsoft YaHei"'
  g.textAlign = 'right'
  g.fillText('回灯渡     /     30 帧每秒     /     306 — 331     /     右手招呼', 2914, 106)
  g.fillStyle = '#beaa8d'
  g.fillRect(86, 157, 2828, 3)
  g.fillRect(86, 1360, 2828, 3)
  g.fillStyle = teal
  g.fillRect(0, 1484, 3000, 596)
  g.textAlign = 'center'
  g.imageSmoothingQuality = 'high'
  for (const [i, [f, label, x, y]] of poses.entries()) {
    const image = await loadImage(path.join(dir, `${f}.png`))
    const cx = 350 + 575 * i
    g.drawImage(image, cx - 236, 180, 472, 1180)
    g.fillStyle = red
    g.font = '400 42px "Microsoft YaHei"'
    g.fillText(`F${f}    ${label}`, cx, 1437)
    g.drawImage(image, x, y, 536, 464, cx - 268, 1538, 536, 464)
  }
  g.fillStyle = paper
  g.font = '400 26px "Microsoft YaHei"'
  g.fillText('原尺局部     /     眼组与笑口', 638, 2052)
  g.fillText('原尺局部     /     腕口与拇指', 2075, 2052)
  fs.writeFileSync(path.join(__dirname, 'answer.jpg'), board.toBuffer('image/jpeg', 94))
}
if (process.argv[2] === '--sheet') sheet(process.argv[3])
else main(process.argv[2])
