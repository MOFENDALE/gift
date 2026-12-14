// 只生成两处 runtime。选择首格、母女反应、起落、门开与应声，不把视频路径交给微信。
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const { spawnSync } = require('node:child_process')
const sharp = require('sharp')
const root = path.join(__dirname, 'miniprogram')
const hd = (name) => path.join(__dirname, '..', name)
const movie = hd('reel/portrait.mp4')
const frames = [0, 96, 120, 147, 161, 209, 240, 275, 310, 328, 335, 377, 402, 425, 435, 471, 486, 525]

async function letter() {
  const cover = sharp(hd('art/card.png')).resize(640, 800).jpeg({ quality: 84 })
  const lion = await sharp(hd('shishi/512.png')).resize(424).png().toBuffer()
  const shade = Buffer.from(`<svg width="640" height="540" xmlns="http://www.w3.org/2000/svg">
    <linearGradient id="shade" x2="0" y2="1"><stop stop-color="#101735" stop-opacity=".15"/>
    <stop offset=".6" stop-color="#141d3b" stop-opacity=".6"/><stop offset="1" stop-color="#28395c"/></linearGradient>
    <rect width="640" height="540" fill="url(#shade)"/><ellipse cx="322" cy="498" rx="185" ry="13" fill="#101932" opacity=".7"/></svg>`)
  const stage = sharp(hd('art/vertical.png'))
    .resize(640, 540, { position: 'top' })
    .composite([{ input: shade }, { input: lion, left: 108, top: 150 }])
    .jpeg({ quality: 86 })
  const ribbon = fs.readFileSync(hd('gift/index.html'), 'utf8').match(/<svg id="ribbon"[^>]*>[\s\S]*?<\/svg>/)
  assert(ribbon, '请核对收礼原型的彩带图层')
  const svg = ribbon[0].replace(' hidden ', ' xmlns="http://www.w3.org/2000/svg" width="120" height="276" ')
  return {
    'runtime/card.jpg': await cover.toBuffer(),
    'runtime/letter.jpg': await stage.toBuffer(),
    'runtime/ribbon.png': await sharp(Buffer.from(svg)).png().toBuffer(),
  }
}

function extract(file) {
  // F539 是时长哨兵，若有 F540 也会被选中，防止误打短片或半速版。
  const select = frames.map((n) => `eq(n,${n})`).join('+') + '+gte(n,539)'
  const stride = 432 * 768 * 3
  const { status, stdout, stderr, error } = spawnSync(
    process.env.FFMPEG || 'ffmpeg',
    [
      '-nostdin',
      '-nostats',
      '-xerror',
      '-i',
      file,
      '-an',
      '-vf',
      `select='${select}',scale=432:768:flags=lanczos`,
      '-fps_mode',
      'passthrough',
      '-frames:v',
      '20',
      '-pix_fmt',
      'rgb24',
      '-f',
      'rawvideo',
      'pipe:1',
    ],
    { maxBuffer: 24 * 1024 * 1024 },
  )
  if (error) throw error
  assert.equal(status, 0, stderr.toString())
  assert.match(stderr.toString(), /Video: .*1080x1920.*\b30 fps\b/, '试剪应为 1080×1920、30 fps')
  assert.equal(stdout.length, (frames.length + 1) * stride, '需要 540 格完整竖剪')
  return frames.map((_, i) => stdout.subarray(i * stride, (i + 1) * stride))
}

async function show(file) {
  const width = file ? 432 : 648,
    height = (width * 16) / 9
  const cues = file ? frames : [0, 180, 360]
  const tiles = file
    ? extract(file)
    : await Promise.all(
        [
          sharp(hd('art/A.png')).extract({ left: 1500, top: 0, width: 1215, height: 2160 }),
          sharp(hd('art/C.png')).extract({ left: 0, top: 240, width: 1080, height: 1920 }),
          sharp(hd('art/vertical.png')),
        ].map((image) => image.resize(width, height).removeAlpha().raw().toBuffer()),
      )
  const sheets = []
  for (let i = 0; i < tiles.length; i += 6) {
    const parts = tiles.slice(i, i + 6).map((input, n) => ({
      input,
      raw: { width, height, channels: 3 },
      left: (n % 3) * width,
      top: Math.floor(n / 3) * height,
    }))
    sheets.push(
      sharp({
        create: { width: width * 3, height: (height * parts.length) / 3, channels: 3, background: '#0c1730' },
      }).composite(parts),
    )
  }
  const audio = fs.readFileSync(hd('music/home.mp3'))
  for (const quality of [84, 78, 72, 65, 56]) {
    const pictures = await Promise.all(
      sheets.map((sheet) => sheet.clone().jpeg({ quality, mozjpeg: true }).toBuffer()),
    )
    if (pictures.reduce((total, pic) => total + pic.length, audio.length) >= 1850000) continue
    console.log(file ? '试剪抽帧' : '试剪未到，静态原画', { cues, width, quality })
    const files = {
      'show/runtime/home.mp3': audio,
      'show/runtime/story.js': Buffer.from(`module.exports = ${JSON.stringify({ width, cues })}\n`),
    }
    pictures.forEach((pic, i) => {
      files[`show/runtime/${i}.jpg`] = pic
    })
    return files
  }
  throw Error('分镜与声轨超过 1,850,000 B，请重新核对片源或减小抽帧尺寸')
}

async function build() {
  const files = { ...(await letter()), ...(await show(fs.existsSync(movie) ? movie : null)) }
  const sizes = { main: 0, show: 0 }
  const stale = []
  for (const local of fs.readdirSync(root, { recursive: true })) {
    const name = local.split(path.sep).join('/')
    const st = fs.statSync(path.join(root, local))
    if (!st.isFile() || files[name]) continue
    if (/^show\/runtime\/[12]\.jpg$/.test(name)) stale.push(name)
    else {
      assert(
        !name.includes('runtime/') && /\.(js|json|wxml|wxss)$/.test(name),
        `请检查未预期的包内文件 ${name}`,
      )
      sizes[name.startsWith('show/') ? 'show' : 'main'] += st.size
    }
  }
  for (const [name, bytes] of Object.entries(files))
    sizes[name.startsWith('show/') ? 'show' : 'main'] += bytes.length
  assert(Math.max(sizes.main, sizes.show) < 2000000, '超出单包保守预算')
  for (const [name, bytes] of Object.entries(files)) {
    const out = path.join(root, name)
    fs.mkdirSync(path.dirname(out), { recursive: true })
    fs.writeFileSync(out, bytes)
    assert(fs.readFileSync(out).equals(bytes))
  }
  for (const name of stale) fs.unlinkSync(path.join(root, name))
  console.log('本机源码字节', sizes, '合计', sizes.main + sizes.show)
}

if (require.main === module)
  build().catch((e) => {
    console.error(e)
    process.exitCode = 1
  })
module.exports = { build, show }
