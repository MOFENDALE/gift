// 素体视图：肩胛与髋分别挂在胸腔和后身，固定地面刻度；不用成狮位图。
const { createCanvas } = require('@napi-rs/canvas')
const fs = require('node:fs'),
  path = require('node:path')
const { execFileSync } = require('node:child_process')
const assert = require('node:assert/strict')
const { studio } = require('../../v27/lion/studio.cjs')
const { score, K, floor } = require('./gait.cjs')
const { cos, sin, PI } = Math
const bodyUnits = (K * 4) / 3
function rough(row, rows) {
  const { f, x, p, feet, blades } = row
  const canvas = createCanvas(544, 258),
    ctx = canvas.getContext('2d')
  const line = (a, b, w, c) => {
    ctx.beginPath()
    ctx.lineWidth = w
    ctx.strokeStyle = c
    ctx.moveTo(...a)
    ctx.lineTo(...b)
    ctx.stroke()
  }
  const bean = ([x, y], w, h, c, a = 0) => {
    ctx.beginPath()
    ctx.ellipse(x, y, w, h, a, 0, PI * 2)
    ctx.fillStyle = c
    ctx.fill()
  }
  ctx.translate(-202, -137)
  ctx.fillStyle = '#1d263b'
  ctx.fillRect(202, 137, 544, 258)
  ctx.lineCap = 'round'
  line([210, 372], [735, 372], 1, '#697587')
  for (let i = 220; i < 735; i += 20) line([i, 373], [i, 376], 1, '#697587')
  const pos = (u, v) => [x + bodyUnits * (u - 58), 375 + bodyUnits * (v - 121)]
  const a = pos(36 + p[4], 79 + p[5]),
    b = pos(84 + p[6], 84 + p[7])
  function leg(i) {
    const r = i < 2 ? a : b,
      far = i % 2 !== 0,
      [u, h, angle] = feet[i]
    const joint = [r[0] + [-6, 19, 5, -14][i] + blades[i][0] * bodyUnits, r[1] + blades[i][1] * bodyUnits]
    const ankle = [u + 7, floor[i] - h - 12]
    const hinge = [
      (joint[0] + ankle[0]) * 0.5 + (i < 2 ? 1 : -1) * (9 + h * 0.7 + Math.max(0, p[i < 2 ? 5 : 7]) * 0.6),
      (joint[1] + ankle[1]) / 2,
    ]
    const tint = far ? '#5a7788' : '#c4dbe0'
    line(joint, hinge, 22, tint)
    line(hinge, ankle, 15, tint)
    bean(joint, 13, 15, tint)
    bean([u, floor[i] - h - 8], 16, 8, h ? tint : '#ffbd65', (angle * PI) / 180)
  }
  let u = b[0],
    v = b[1]
  for (const d of [0, 3, 6]) {
    const t = rows[Math.max(0, f - d)].p[8] + 1 - d * 0.12
    const t2 = u + 20 * sin(t),
      v2 = v - 20 * cos(t)
    line([u, v], [t2, v2], 8, '#82b1bc')
    u = t2
    v = v2
  }
  leg(1)
  leg(3)
  line(a, b, 56, '#7fa0ae')
  bean(a, 38, Math.min(44, 370 - a[1]), '#acd1d4')
  bean(b, 31, Math.min(34, 370 - b[1]), '#9dc0ca')
  leg(2)
  leg(0)
  ctx.translate(...pos(49 + p[1], 71 + p[2]))
  ctx.rotate((p[3] * PI) / 180)
  bean([0, -37], 63, 60, '#aec8d0')
  bean([-53, -18], 17, 10, '#f1dfbd')
  bean([-13, -4], 35, 14 + 5 * p[10], '#87a5b1')
  bean([-36, -46], 8, Math.max(1, 9 - Math.abs(p[11]) * 1.3), '#203847')
  bean([18, -41], 10, Math.max(1, 11 - Math.abs(p[11]) * 1.6), '#203847')
  bean([51, -80], 11, 20, '#ffe4aa', p[9] + 0.38)
  return canvas
}
async function preview(work) {
  assert(path.relative(path.resolve(__dirname, '../../../..'), work).startsWith('..' + path.sep))
  const api = await studio()
  fs.mkdirSync(work, { recursive: true })
  for (const name of ['lion', 'nuzzle']) {
    const frames = score(api, name)
    const strip = createCanvas(4 * 544, 5 * 258)
    const g = strip.getContext('2d')
    const idx =
      name === 'lion'
        ? [0, 8, 14, 19, 26, 32, 39, 45, 59, 65, 78, 85, 96, 109, 120, 127, 136, 148, 160, 179]
        : [0, 32, 53, 61, 66, 70, 75, 80, 85, 89, 92, 102, 111, 120, 134, 146, 152, 161, 169, 179]
    for (const row of frames) {
      const im = rough(row, frames),
        i = idx.indexOf(row.f)
      if (i >= 0) {
        const x = (i % 4) * 544,
          y = Math.floor(i / 4) * 258
        g.drawImage(im, x, y)
        g.fillStyle = '#ffeecc'
        g.font = '16px Arial'
        g.fillText(row.f, x + 8, y + 24)
      }
      fs.writeFileSync(path.join(work, `${name}${String(row.f).padStart(3, '0')}.png`), im.toBuffer('image/png'))
    }
    fs.writeFileSync(path.join(work, name + '-keys.png'), strip.toBuffer('image/png'))
    execFileSync(process.env.FFMPEG || 'ffmpeg', [
      '-v',
      'error',
      '-y',
      '-framerate',
      '30',
      '-i',
      path.join(work, name + '%03d.png'),
      '-frames:v',
      '180',
      '-vf',
      'scale=1088:516:flags=neighbor',
      '-pix_fmt',
      'yuv420p',
      '-c:v',
      'libx264',
      '-crf',
      '15',
      '-movflags',
      '+faststart',
      path.join(__dirname, name + '-preview.mp4'),
    ])
  }
}
if (require.main === module) preview(path.resolve(process.argv[2], 'lionRef'))
