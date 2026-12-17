// 万家灯火 · 西桥头。坐标均为 4K 画布像素；两侧先按街左绘制，灯铺翻面，文字反翻。
const { createCanvas, Path2D } = require('@napi-rs/canvas')
const { mkdirSync, writeFileSync } = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const quiet = process.argv[2] === '--shops-only'
const W = 1920,
  H = 2160,
  eye = 1270,
  ink = '#1a142b',
  gold = '#ffcf68',
  ice = '#c4e6f6'
let c, right, seed
function rnd(a = 0, b = 1) {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
  return a + ((b - a) * seed) / 4294967296
}
const pick = (a) => a[Math.floor(rnd(0, a.length))]
const seq = (n, f) => Array.from({ length: n + 1 }, (_, i) => f(i / n, i))
function grad(g, colors) {
  colors.forEach((v, i) => g.addColorStop(i / (colors.length - 1), v))
  return g
}
const linear = (x, y, X, Y, ...colors) => grad(c.createLinearGradient(x, y, X, Y), colors)
const vert = (y, Y, ...colors) => linear(0, y, 0, Y, ...colors)
const radial = (x, y, r, ...colors) => grad(c.createRadialGradient(x, y, 0, x, y, r), colors)
function draw(p, fill, edge, w = 4) {
  if (fill) {
    c.fillStyle = fill
    c.fill(p)
  }
  if (edge) {
    c.strokeStyle = edge
    c.lineWidth = w
    c.stroke(p)
  }
}
const art = (d, ...colors) => draw(new Path2D(d), ...colors)
function shape(pts, close) {
  const p = new Path2D()
  p.moveTo(...pts[0])
  for (const q of pts.slice(1)) p.lineTo(...q)
  if (close) p.closePath()
  return p
}
const poly = (pts, ...colors) => draw(shape(pts, true), ...colors)
const line = (pts, s, w) => draw(shape(pts, false), null, s, w)
function oval(x, y, a, b, ...colors) {
  const p = new Path2D()
  p.ellipse(x, y, a, b, 0, 0, Math.PI * 2)
  draw(p, ...colors)
}
function box(x, y, w, h, ...colors) {
  const p = new Path2D()
  p.rect(x, y, w, h)
  draw(p, ...colors)
}
function at(x, y, s, f, angle = 0) {
  c.save()
  c.translate(x, y)
  c.scale(s, s)
  c.rotate(angle)
  f()
  c.restore()
}
function halo(x, y, r, h, alpha = 0.4) {
  c.save()
  c.globalCompositeOperation = 'screen'
  c.globalAlpha = alpha
  c.translate(x, y)
  c.scale(1, h / r)
  oval(0, 0, r, r, radial(0, 0, r, '#ffb13d', '#ee501c88', '#ca171900'))
  c.restore()
}
function label(ch, x, y, size, color, font = 'KaiTi') {
  at(x, y, 1, () => {
    if (right) c.scale(-1, 1)
    c.fillStyle = color
    c.font = `${size}px ${font}`
    c.textAlign = 'center'
    c.textBaseline = 'middle'
    c.fillText(ch, 0, 0)
  })
}
// u 沿街道走向，h 为立面高度，d 自外墙向街心挑出。任意一条等高纵深线皆过 (1920,1270)。
const scale = (u) => W / (W + u)
const pt = (u, h, d = 0) => [(u + d) * scale(u), eye + (h - eye) * scale(u)]
function panel(u, v, y, Y, d, ...colors) {
  poly([pt(u, y, d), pt(v, y, d), pt(v, Y, d), pt(u, Y, d)], ...colors)
}
function rail(u, v, y, d, col, w) {
  panel(u, v, y, y + w, d, col)
}
function wood(u, v, y, Y, d = 0, dark = false) {
  const [x, z] = pt(u, y, d),
    [X, Z] = pt(v, Y, d)
  panel(
    u,
    v,
    y,
    Y,
    d,
    linear(x, z, x, Z, dark ? '#26182a' : '#4d232b', dark ? '#562833' : '#ad4527', '#531c27'),
    ink,
    5,
  )
  rail(u, v, y, d, dark ? '#884137' : '#df7242', 6)
  rail(u, v, Y - 10, d, '#2f1623', 10)
  for (let i = 0; i < (X - x) * 0.055; i++) {
    const a = rnd(u, v),
      b = Math.min(v, a + rnd(24, 220)),
      h = rnd(y + 6, Y - 5)
    line(
      [pt(a, h, d), pt((a + b) / 2, h + rnd(-3, 3), d), pt(b, h, d)],
      pick(['#fb9f544a', '#310f2466', '#ffb7483a']),
      rnd(1, 4),
    )
  }
}
function post(u, y, Y, w, d = 0) {
  const [x] = pt(u, y, d),
    [X] = pt(u + w, y, d)
  panel(u, u + w, y, Y, d, linear(x, 0, X, 0, '#3e1729', '#80282b', '#b84329', '#561a25'), ink, 5)
  for (let i = 0; i < w / 4; i++) {
    const a = rnd(u + 2, u + w - 1),
      z = rnd(y, Y - 18)
    line([pt(a, z, d), pt(a, Math.min(z + rnd(20, 180), Y), d)], pick(['#e66f333c', '#4d14298a']), rnd(1, 3))
  }
  panel(u + w - 7, u + w - 3, y, Y, d, '#fa8948ac')
  for (const h of [y, Y - 62]) {
    panel(u - 5, u + w + 6, h, h + 61, d, '#2d2030', ink, 3)
    for (const z of [h + 6, h + 13, h + 51]) rail(u - 6, u + w + 8, z, d, '#bd7047', 4)
    oval(...pt(u + w * 0.5, h + 33, d), 5, 6, gold)
  }
}
function lattice(u, v, y, Y, d, lit) {
  const [x, z] = pt(u, y, d),
    [X, Z] = pt(v, Y, d)
  panel(
    u,
    v,
    y,
    Y,
    d,
    lit
      ? radial((x + X) / 2, z + (Z - z) * 0.65, (Z - z) * 0.8, '#ffe8a5', '#ffb34f', '#e36a25', '#743034')
      : vert(z, Z, '#1e1b36', '#42334a', '#735056'),
    ink,
    8,
  )
  if (lit) {
    for (let i = 0; i < 18; i++) {
      const a = rnd(u, v - 22),
        h = rnd(y, Y - 10)
      panel(a, Math.min(a + rnd(5, 70), v), h, h + rnd(3, 11), d, '#fffbb817')
    }
    // 窗纱后的竹叶剪影
    if (v - u > 210) {
      const mid = u + (v - u) * 0.56
      for (let i = 0; i < 6; i++) {
        const a = rnd(u + 16, v - 20),
          h = rnd(Y - 144, Y - 38)
        poly(
          [pt(mid, Y, d), pt((a + mid) * 0.5, h + 12, d), pt(a, h, d), pt(a + (mid - a) * 0.45, h + 42, d)],
          '#7328315c',
        )
      }
    }
  }
  const bars = Math.max(2, Math.round((v - u) / 75)),
    bw = (v - u) / bars
  for (let i = 0; i <= bars; i++) {
    const a = u + i * bw
    panel(a - 6, a + 6, y, Y, d, '#3c1d29')
    panel(a + 4, a + 6, y, Y, d, '#e6803a')
    if (i === bars) break
    for (let k of [0, 1]) {
      const t = k ? Y - 60 : y + 61
      line(
        [
          pt(a, t, d),
          pt(a + bw * 0.5, t - 35, d),
          pt(a + bw, t, d),
          pt(a + bw * 0.5, t + 35, d),
          pt(a, t, d),
        ],
        '#5a2625',
        5 * scale(u),
      )
    }
  }
  for (let h of [y + 12, y + 101, Y - 105, Y - 19]) rail(u, v, h, d, '#51242a', 8)
}
function bracket(u, y, d) {
  at(...pt(u, y, d), scale(u), () => {
    art('M-34 106 Q16 103 36 57 L76 38 94 12 114 9 130 -22 -29 -12 Z', '#541e2b', ink, 7)
    art('M-24 83 Q-3 82 15 56 Q39 44 43 18 L84 18 Q67 47 47 49 Q23 90 -21 96Z', '#c44826')
    art('M-10 83 Q13 82 20 62 T47 43 L70 25', null, '#ffae56', 4)
    for (let [x, z, w] of [
      [-22, 14, 94],
      [44, -1, 63],
      [85, -22, 60],
    ]) {
      box(x, z, w, 24, '#a33826', ink, 4)
      box(x + 1, z + 1, w, 6, '#e37137')
      box(x + w - 21, z + 2, 18, 20, '#5c2730')
      oval(x + w - 12, z + 9, 4, 4, gold)
    }
  })
}
// 随檩条收分的阴阳瓦。曲面分瓦垄、压茬、筒瓦、滴水和脊端。
function roof(u, v, h, height, reach, main) {
  const start = u - 65,
    end = v + 112,
    lift = main ? (right ? 224 : 125) : 106
  function p(a, t) {
    const bend = Math.max(0, 1 - (end - a) / (right ? 548 : 432)) ** 3
    return pt(
      a,
      h - height * (1 - t) ** (right ? 1.8 : 1.5) - lift * bend * (0.32 + 0.68 * t),
      -46 + (reach + 46) * t + 53 * t * t * bend,
    )
  }
  const curve = (a, b, t) => seq(40, (i) => p(a + (b - a) * i, t))
  const rim = curve(start, end, 1),
    ridge = curve(start, end, 0),
    thick = main ? 38 : 26
  poly([...rim, ...rim.map(([x, y]) => [x - 91, y + 75]).reverse()], right ? '#411b28' : '#1c1930', ink, 5)
  for (let a = start; a < end - 18; a += 43) {
    const [x, y] = p(a, 1),
      k = scale(a)
    line(
      [
        [x - 100 * k, y + 73 * k],
        [x, y + 24 * k],
      ],
      right ? '#692431' : '#392038',
      23 * k,
    )
    line(
      [
        [x - 100 * k, y + 82 * k],
        [x, y + 32 * k],
      ],
      right ? '#dc5328' : '#813638',
      5 * k,
    )
    box(x - 14 * k, y + 14 * k, 16 * k, 18 * k, '#b25535', ink, 3)
  }
  poly(
    [...ridge, ...seq(20, (t) => p(end, t)), ...rim.slice().reverse(), ...seq(20, (t) => p(start, 1 - t))],
    '#223255',
    ink,
    8,
  )
  const rows = height > 300 ? 8 : 5
  for (let a = start; a < end; a += thick) {
    const b = Math.min(end, a + thick),
      s = scale(a)
    for (let j = 0; j < rows; j++) {
      const t = j / rows,
        T = (j + 1) / rows
      poly(
        [p(a, t), p(b, t), p(b, T), p(a, T)],
        pick(['#223153', '#2a3f62', '#20304e', '#314564', '#2d4569']),
      )
      line([p(a, T), p(b, T)], '#121c36', 5 * s)
      line([p(a, T - 0.018), p(b, T - 0.018)], '#698bb3', 2 * s)
    }
    const run = seq(16, (t) => p(a, t))
    line(run, '#121930', 16 * s)
    line(run, '#39507b', 10 * s)
    line(
      seq(16, (t) => p(a + 3, t)),
      pick(['#6888b5', '#516c9b', '#7c9bc3']),
      4 * s,
    )
    for (let j = 0; j < rows; j++) line([p(a - 5, j / rows), p(a + 6, j / rows)], '#142340', 3 * s)
    const [x, y] = p(a, 1)
    oval(x, y + 5 * s, 11 * s, 13 * s, '#374a6c', '#121632', 3)
    oval(x, y + 5 * s, 6 * s, 8 * s, '#20213c', '#7389a1', 2)
    oval(x, y + 4 * s, 2 * s, 3 * s, '#b8cbce')
  }
  const side = seq(18, (t) => p(end, t))
  line(side, '#10162b', 27 * scale(end))
  line(side, '#42577b', 17 * scale(end))
  line(ridge, '#18213d', 29 * scale(end))
  line(ridge, '#526f97', 17 * scale(end))
  for (const edge of [ridge, side, rim]) {
    const snow = edge.map(([x, y]) => [x, y - (edge === rim ? 8 : 6)])
    line(snow, '#6689b2', 14)
    line(
      snow.map(([x, y]) => [x, y - 4]),
      '#a8cde6',
      8,
    )
    for (let i = 0; i < snow.length; i++) {
      const [x, y] = snow[i]
      if (rnd() < 0.49) {
        const a = rnd(5, 22)
        oval(x, y - 4, a, rnd(3, 7), '#b9d9ee')
        oval(x + 3, y - 7, a * 0.8, 2, ice)
      }
    }
  }
  at(...p(end, 1), scale(end), () => {
    art('M-47 20 Q8 1 -26 -50 Q-2 -24 17 -33 L13 -50 Q50 -13 5 13 L-27 22 Z', '#2c3b5a', ink, 5)
    art('M-23 -48 Q-8 -21 17 -32 L13 -51 Q31 -30 26 -18', null, ice, 7)
    oval(4, -10, 9, 9, '#182845', '#82a1c0', 4)
  })
}
function step(u, v, h, d, w) {
  panel(u, v, h, h + w, d, vert(pt(u, h)[1], pt(u, h + w)[1], '#44445d', '#252439'), ink, 4)
  poly([pt(u, h, d - 105), pt(v, h, d - 105), pt(v, h, d), pt(u, h, d)], '#8c8393', '#322236', 3)
  rail(u, v, h, d, '#ddacc0', 4)
  for (let a = u + 100; a < v; a += rnd(146, 410)) {
    line([pt(a, h, d - 105), pt(a, h, d), pt(a + 4, h + w, d)], '#30253e', 3)
    rail(a, Math.min(v, a + 42), h + 10, d, '#6b6a80', 4)
  }
}
function house(u, v, main) {
  const top = main ? (right ? -102 : 176) : right ? 300 : 110,
    ledge = main ? (right ? 502 : 708) : right ? 830 : 650
  const lip = ledge + (right ? 211 : 193),
    posts = main ? [u, right ? 624 : 460, v - 59] : [u, u + 485, v - 65]
  panel(u, v, top - 50, 1906, 0, '#201524', ink, 8)
  for (let a = u; a < v; a += 170)
    panel(a, Math.min(a + 169, v), top + 43, 1840, 0, pick(['#351a2a', '#47212d', '#372032']))
  step(u, v, 1945, 180, 31)
  step(u, v, 1882, 96, 63)
  for (let i = 0; i < 2; i++) {
    const a = posts[i] + 48,
      b = posts[i + 1] + 3
    const center = (a + b) / 2
    for (const [l, r] of [
      [a, center - 10],
      [center + 10, b],
    ]) {
      lattice(l, r, top + 116, ledge - 36, 0, main ? right && i === 0 : right && i === 1)
      lattice(l, r, lip + 160, 1645, 0, main ? !right : !i)
      panel(l, r, 1656, 1874, 0, '#652833', ink, 6)
      panel(l + 23, r - 23, 1686, 1844, 0, '#421f2e', '#995336', 4)
    }
    post(center - 10, top + 73, ledge, 26)
    post(center - 10, lip + 61, 1880, 26)
  }
  for (const a of posts) post(a, top + 72, 1878, 58)
  wood(u, v, top + 58, top + 130, 15)
  wood(u, v, ledge - 52, ledge + 9, 34)
  wood(u, v, lip + 32, lip + 167, 10, true)
  wood(u, v, lip + 131, lip + 165, 10)
  if (main && right) openWindow()
  if (main && !right) {
    panel(u, v, top + 29, ledge - 25, 0, linear(0, 110, 216, 632, '#0a1331c9', '#0b1934a6', '#354a7a26'))
    // 收起的竹帘压暗二楼；街边光只照到帘脚。
    for (let i = 0; i < 23; i++) rail(-66, 455, 300 + i * 10, 28, i % 4 ? '#383045' : '#59394a', 7)
    for (const a of [38, 81, 328, 365]) line([pt(a, 301, 28), pt(a, 522, 28)], '#936049', 4)
    wood(-64, 459, 519, 548, 28, true)
  }
  for (let a = u + 45; a < v; a += 103) {
    const b = Math.min(v, a + 86)
    panel(a, b, ledge - 127, ledge - 53, 77, '#27192e', ink, 5)
    line(
      [
        pt(a, ledge - 95, 77),
        pt((a + b) / 2, ledge - 125, 77),
        pt(b, ledge - 95, 77),
        pt((a + b) / 2, ledge - 58, 77),
        pt(a, ledge - 95, 77),
      ],
      '#b35031',
      6,
    )
  }
  wood(u, v, ledge - 144, ledge - 115, 80)
  for (const a of posts) {
    post(a, ledge - 171, ledge + 24, 44, 86)
    oval(...pt(a + 22, ledge - 180, 86), 19 * scale(a), 13 * scale(a), '#ad5734', ink, 4)
  }
  if (main && right && !quiet) at(96, 183, 0.775, grandpa)
  if (main && !right) winterBranch()
  for (const a of posts) {
    bracket(a - 23, top + 92, 39)
    bracket(a - 6, lip + 96, 39)
  }
  roof(u, v, top, right ? 392 : 530, main ? (right ? 145 : 297) : 184, main)
  roof(u, v, lip, right ? 255 : 194, main ? (right ? 304 : 177) : 148, main)
}
function winterBranch() {
  // 竹帘前横斜的一枝，压住笔直的帘线。
  at(0, 576, 1, () => {
    art(
      'M-18 0 Q70 -9 102 -78 Q131 -126 225 -129 Q285 -141 328 -203 L278 -132 216 -112 148 -97 Q110 -88 94 -38 L3 23Z',
      '#49273c',
      ink,
      5,
    )
    art(
      'M70 -33 Q78 -137 42 -164 L20 -222 M83 -76 L152 -209 M154 -161 L191 -182 M237 -124 L326 -128 391 -164 M194 -115 L241 -88 332 -83',
      null,
      '#27182f',
      9,
    )
    art('M38 -22 Q64 -29 80 -57 M117 -95 Q141 -122 222 -124 M292 -129 L334 -134 386 -163', null, '#90aeca', 6)
    for (let [x, y] of [
      [29, -189],
      [92, -77],
      [129, -162],
      [158, -205],
      [184, -184],
      [235, -126],
      [299, -165],
      [314, -191],
      [335, -128],
      [362, -155],
      [248, -87],
      [306, -84],
    ]) {
      at(x, y, rnd(0.5, 1), () => {
        for (let i = 0; i < 5; i++)
          at(
            0,
            0,
            1,
            () => oval(0, 13, 12, 14, pick(['#bf2d3b', '#ac2342', '#ed5148']), '#67233b', 3),
            i * 1.2566,
          )
        oval(0, 0, 7, 8, '#f6a051')
        oval(-3, -4, 4, 3, '#ffdb90')
        oval(22, -27, 8, 10, '#b32744', '#65203a', 3)
      })
    }
  })
}
function openWindow() {
  panel(142, 630, 40, 453, 32, radial(340, 334, 268, '#fff7bb', '#ffb659', '#be4024', '#5e2330'), ink, 8)
  // 挑窗的侧页与向外撑起的上扇，背后透暖。
  poly(
    [
      [156, 112],
      [86, 67],
      [86, 432],
      [156, 494],
    ],
    '#56232b',
    ink,
    8,
  )
  for (let i = 0; i < 8; i++)
    line(
      [
        [96, 97 + i * 44],
        [147, 138 + i * 44],
      ],
      '#d26534',
      6,
    )
  poly(
    [
      [151, 130],
      [504, 364],
      [600, 276],
      [226, 4],
    ],
    '#42243a',
    ink,
    7,
  )
  for (let i = 1; i < 9; i++)
    line(
      [
        [151 + 8 * i, 130 - 14 * i],
        [503 + 10 * i, 362 - 10 * i],
      ],
      i === 8 ? '#982528' : '#76332e',
      7,
    )
  line(
    [
      [156, 466],
      [231, 30],
    ],
    '#32162c',
    12,
  )
  line(
    [
      [161, 469],
      [235, 28],
    ],
    '#e2833f',
    4,
  )
  // 窗幔从横枋挑向立柱，系结低于撑杆。
  art(
    'M199 82 L531 297 573 566 Q517 590 502 535 L485 452 Q259 296 199 82Z',
    linear(280, 223, 490, 486, '#10304b', '#1c6470', '#103e52', '#2b7770'),
    ink,
    7,
  )
  art(
    'M254 146 Q306 321 484 439 Q379 331 339 190 L297 163 Q315 257 360 302Z M372 200 Q375 333 492 436 Q431 318 435 242Z M500 458 L538 551 548 409Z',
    '#12283e',
  )
  art(
    'M215 101 Q277 298 489 447 M225 99 Q282 289 491 439 M508 539 L563 554 M464 421 Q517 400 533 379',
    null,
    '#efb65f',
    5,
  )
  art('M475 428 Q500 436 525 410', null, '#ba3826', 15)
  oval(485, 430, 13, 13, '#d34425', gold, 4)
  line(
    [
      [485, 441],
      [484, 464],
    ],
    gold,
    5,
  )
  for (let i = -4; i < 5; i++)
    line(
      [
        [485 + i, 465],
        [484 + i * 2, 496],
      ],
      '#e84c2b',
      4,
    )
  halo(322, 352, 200, 190, 0.24)
}
function lamp(x, y, s, rope = 88, cream = false) {
  at(x, y, s, () => {
    line(
      [
        [0, -rope / s],
        [0, -81],
      ],
      ink,
      8,
    )
    line(
      [
        [2, -rope / s],
        [2, -81],
      ],
      '#d27839',
      3,
    )
    halo(0, 0, 209, 221, 0.53)
    line(
      [
        [0, 72],
        [0, 115],
      ],
      '#ffcb68',
      5,
    )
    for (let i = -9; i <= 9; i++) {
      const t = 160 + rnd(-5, 5)
      art(
        `M${i * 0.48} 106 Q${i * 0.66} 140 ${i * 1.34 + 6} ${t}`,
        null,
        pick(['#8e1630', '#c32125', '#e83920', '#fe6120']),
        3,
      )
    }
    oval(0, 99, 10, 11, '#ce2b1b', '#ffbe4c', 3)
    box(-7, 108, 15, 7, gold)
    const body = 'M-36 -73 C-112 -64 -115 54 -36 73 Q0 80 36 73 C115 54 112 -64 36 -73 Q0 -80 -36 -73Z'
    art(
      body,
      cream
        ? radial(0, 4, 99, '#fffbd0', '#ffdf69', '#fe9536', '#b72c15')
        : radial(-8, 3, 104, '#ffe480', '#ffaa32', '#fa441b', '#ce1520', '#6d112a'),
      '#661627',
      5,
    )
    for (let i = -4; i <= 4; i++) {
      const x = i * 8
      art(`M${x} -72 C${x * 3.54} -49 ${x * 3.54} 49 ${x} 72`, null, '#b1412488', 3)
      art(`M${x + 2} -70 C${x * 3.54 + 2} -49 ${x * 3.54 + 2} 49 ${x + 2} 70`, null, '#ffea874d', 2)
    }
    for (let z of [-1, 1]) {
      art(`M-71 ${z * 53} Q0 ${z * 42} 71 ${z * 53}`, null, '#ffce53', 3)
      art(`M-56 ${z * 61} Q0 ${z * 55} 56 ${z * 61}`, null, '#eb9239', 2)
      box(-33, z * 77 - 8, 66, 16, '#601f26', '#511627', 3)
      box(-34, z * 77 - 7, 68, 5, gold)
      for (let i = -3; i <= 3; i++) box(i * 8 - 2, z * 77 + 1, 4, 5, '#d88a42')
    }
    if (cream) label('春', 0, -2, 72, '#a52620')
    else {
      for (let i = 0; i < 18; i++) {
        const h = rnd(-45, 44),
          k = rnd(-80, 80)
        oval(k, h, rnd(1, 3), rnd(1, 3), '#ffe97faa')
      }
      halo(0, 0, 91, 84, 0.32)
    }
  })
}
function flag(x, y, s, title) {
  at(
    x,
    y,
    s,
    () => {
      box(-218, -51, 302, 21, '#692728', ink, 7)
      box(-203, -50, 285, 5, '#d56e3d')
      art('M-140 -48 Q-76 -50 -109 13 T-154 -2', null, '#b75327', 12)
      for (const z of [-48, 48]) {
        box(z - 4, -27, 9, 38, '#a94f27', ink, 4)
        oval(z, -30, 9, 9, '#bd6635', '#4f2433', 4)
      }
      art(
        'M-78 25 Q-54 18 -57 0 H57 Q55 19 78 25 V259 Q55 261 55 280 H-55 Q-57 259 -78 259Z',
        vert(0, 280, '#7c3226', '#c86737', '#7a3027'),
        ink,
        8,
      )
      art(
        'M-67 33 Q-41 24 -47 13 H47 Q46 29 66 33 V248 Q42 251 44 266 H-44 Q-42 250 -66 248Z',
        vert(0, 280, '#1a192c', '#264250', '#16182b'),
        '#e29945',
        5,
      )
      title.split('').forEach((ch, i) => {
        label(ch, 1, 92 + 106 * i, 105, '#74312a')
        label(ch, 0, 88 + 106 * i, 105, '#ffe191')
      })
      for (let z of [-1, 1]) {
        oval(0, 140 + z * 115, 6, 6, gold)
        for (let t of [-1, 1]) oval(66 * t, 140 + z * 114, 4, 4, gold)
      }
    },
    0.038,
  )
}
function bough(x, y, s) {
  at(x, y, s, () => {
    for (let i = 0; i < 7; i++) {
      const x = rnd(-133, 130),
        y = rnd(-290, -53)
      art(`M0 0 Q${x / 4} ${y * 0.82} ${x} ${y}`, null, '#37202a', 6)
      for (let k = 0; k < 7; k++) {
        const X = x + rnd(-32, 32),
          Y = y + rnd(-47, 38)
        at(
          X,
          Y,
          1,
          () => {
            oval(0, 0, 9, 24, pick(['#1b3642', '#336053', '#415a48', '#133746']), ink, 2)
          },
          rnd(-2, 2),
        )
      }
      for (let k = 0; k < 6; k++) {
        const X = x + rnd(-36, 36),
          Y = y + rnd(-35, 35)
        oval(X, Y, 14, 14, pick(['#f57b17', '#dc4316', '#ffa032']), '#98331d', 2)
        oval(X - 3, Y - 4, 5, 3, gold)
      }
    }
    art(
      'M-87 -15 Q-91 78 -55 114 L58 114 Q92 65 87 -15Z',
      linear(-88, 0, 88, 0, '#312037', '#6e3040', '#cf562a', '#91322c'),
      ink,
      6,
    )
    oval(0, -13, 94, 15, '#562732', ink, 6)
    box(-96, -10, 192, 24, '#bb482b', '#462732', 5)
    for (let t of [2, 17, 88, 96]) box(-89 + Math.floor(t / 5), t, 178 - 2 * Math.floor(t / 5), 4, '#efa54f')
    poly(
      [
        [-40, 52],
        [0, 16],
        [40, 52],
        [0, 89],
      ],
      '#e03623',
      gold,
      4,
    )
    label('吉', 0, 54, 48, '#ffde82')
  })
}
const paint = {
  flip: () => c.scale(-1, 1),
  art,
  box,
  oval,
  poly,
  line,
  at,
  linear,
  vert,
  radial,
  ink,
  gold,
  halo,
  pick,
  rnd,
  panel,
  pt,
  wood,
  rail,
  post,
}
const { cook, diner, grandpa, cat } = require('./people.cjs')(paint)
const { buns, workshop } = require('./counter.cjs')(paint)
function pose(f) {
  function ease(a, b) {
    const t = Math.min(1, Math.max(0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)
  }
  const cue = (a, b, d, e) => ease(a, b) - ease(d, e)
  return {
    lid: cue(6, 30, 78, 105) - 0.04 * cue(0, 5, 6, 10) + 0.028 * cue(103, 107, 108, 116),
    steam: cue(10, 35, 54, 112),
    drift: Math.sin(f * 0.132) * cue(2, 23, 97, 118),
    look: cue(19, 41, 82, 104),
    tail: cue(22, 50, 60, 87),
    blink: cue(14, 16, 17, 19) + cue(90, 92, 93, 96),
    lean: cue(32, 52, 66, 92),
    blow: cue(40, 51, 61, 68),
  }
}
function leftEvent(f) {
  const a = pose(f)
  if (!quiet) cook(a)
  buns(a, quiet)
  if (!quiet) {
    diner(a)
    cat(a)
  }
  lamp(612, 1148, 0.72, 142)
}
function bake(side) {
  right = side === 'right'
  seed = right ? 8735 : 222
  const canvas = createCanvas(W, H)
  c = canvas.getContext('2d')
  c.lineJoin = c.lineCap = 'round'
  if (right) {
    c.translate(W, 0)
    c.scale(-1, 1)
  }
  house(right ? 940 : 1120, right ? 2210 : 2310, false)
  lamp(1024, right ? 1222 : 1156, 0.48, 145)
  if (right) lamp(1036, 917, 0.51, 197, true)
  house(-386, right ? 1030 : 1200, true)
  if (right) {
    lamp(79, 273, 1.28, 378)
    lamp(654, 538, 0.72, 219)
    flag(872, 952, 0.93, '花燈')
    lamp(388, 989, 0.76, 228)
    lamp(206, 980, 0.96, 286, true)
    lamp(29, 1065, 1.33, 338)
    lamp(531, 1094, 1.08, 304)
    lamp(704, 1029, 0.77, 179)
    workshop()
    // 柜边一束盘长结，不再把第二盆桔树照搬过来。
    at(779, 1396, 0.83, () => {
      line(
        [
          [0, -459],
          [0, 220],
        ],
        '#891727',
        7,
      )
      line(
        [
          [0, -459],
          [0, 210],
        ],
        '#f35424',
        3,
      )
      for (const i of [-1, 1]) {
        oval(0, i * 99, 14, 14, '#d12324', gold, 4)
        for (let j = -2; j < 3; j++)
          at(
            0,
            0,
            1,
            () => {
              const d = `M${j * 21} -50 q-21 -29 -21 0 v93 q0 30 21 0Z`
              art(d, null, '#891229', 12)
              art(d, null, '#eb331e', 8)
              art(d, null, '#ff9630', 2)
            },
            i * 0.785,
          )
      }
      poly(
        [
          [0, -49],
          [49, 0],
          [0, 49],
          [-49, 0],
        ],
        '#ba1922',
        gold,
        3,
      )
      label('福', 0, -2, 58, '#ffdd75')
      for (let i = -9; i <= 9; i++)
        line(
          [
            [i, 124],
            [i * 2 + 9, 207 + rnd(-5, 6)],
          ],
          pick(['#f45921', '#d52a24', '#9a1722']),
          4,
        )
      box(-12, 121, 24, 8, gold)
    })
  } else {
    lamp(614, 644, 0.98, 226)
    lamp(65, 1004, 0.89, 105)
    flag(868, 1102, 0.92, quiet ? '桂糕' : '包子')
    // 灶口的蓝印布让暖汽有一块能读得清的暗底。
    for (const [x, y, w, h] of [
      [138, 1064, 119, 100],
      [252, 1074, 105, 100],
      [352, 1081, 109, 97],
      [456, 1092, 88, 84],
    ]) {
      at(
        x,
        y,
        1,
        () => {
          art(
            `M0 0 L${w} 9 L${w - 3} ${h} Q${w - 41} ${h + 29} 6 ${h - 9}Z`,
            vert(0, h, '#1d1c33', '#254755', '#27656a'),
            ink,
            5,
          )
          art(`M11 4 L16 ${h - 18} Q${w - 38} ${h + 8} ${w - 13} ${h - 8} L${w - 9} 12`, null, '#cc8c4f', 4)
          at(w / 2, h * 0.5, 0.76, () => {
            art('M-28 7 Q-28 -12 -7 -16 L1 -22 17 -13 Q44 11 18 17 Q-16 22 -28 7Z', null, '#ffdc87', 4)
            art('M-9 -13 L-15 2 M-2 -11 L0 0 M5 -12 L15 -3', null, gold, 3)
          })
        },
        -0.03,
      )
    }
    oval(894, 1699, 73, 16, '#201731aa')
    bough(897, 1624, 0.66)
  }
  return canvas
}

// 原幅直接取色；2×2 的硬边簇与单像素材质共存，不缩小画布。噪点锁在画面上，换帧不重撒。
function finish(canvas, originY = 0) {
  const w = canvas.width,
    h = canvas.height
  const img = c.getImageData(0, 0, w, h),
    data = img.data
  let L = w,
    R = 0,
    T = h,
    B = 0
  for (let y = 0; y < h; y += 2)
    for (let x = 0; x < w; x += 2) {
      const i = (y * w + x) * 4,
        j = i + w * 4
      if (!(data[i + 3] || data[i + 7] || data[j + 3] || data[j + 7])) continue
      const hash = Math.imul(x, 371291) ^ Math.imul(y + originY, 11883911)
      const grain = ((hash ^ (hash >>> 11)) & 15) - 7
      for (let k = 0; k < 4; k++) {
        const a = i + k,
          b = j + k,
          p = data[a],
          q = data[a + 4],
          r = data[b],
          s = data[b + 4]
        const avg = (p + q + r + s) / 4
        if (k === 3) {
          const alpha = Math.round(avg)
          data[a] = data[a + 4] = data[b] = data[b + 4] = alpha
          if (alpha) {
            L = Math.min(x, L)
            R = Math.max(x + 1, R)
            T = Math.min(y, T)
            B = Math.max(y + 1, B)
          }
        } else {
          const contrast = Math.abs(p - s) + Math.abs(q - r)
          const t = contrast > 57 ? 0.2 : 0.75,
            base = avg * (1 - t) + grain * 0.54
          data[a] = base + p * t
          data[a + 4] = base + q * t
          data[b] = base + r * t
          data[b + 4] = base + s * t
        }
      }
    }
  c.resetTransform()
  c.putImageData(img, 0, 0)
  return { L, R, T, B }
}
function save(canvas, filename) {
  writeFileSync(filename, canvas.toBuffer('image/png'))
}
function stills() {
  for (const side of ['left', 'right']) {
    const canvas = bake(side)
    if (!right) leftEvent(0)
    const bounds = finish(canvas)
    assert(right ? bounds.L >= 720 : bounds.R < 1200)
    assert(bounds.B >= 1950 && bounds.B <= 2060)
    console.log(side, bounds)
    save(canvas, path.join(quiet ? process.argv[3] : __dirname, side + '.png'))
  }
}
function event(dir) {
  mkdirSync(dir, { recursive: true })
  bake('left')
  const fixed = seed,
    bg = c.getImageData(0, 1000, 816, 1020),
    full = c
  const canvas = createCanvas(816, 1020),
    patch = canvas.getContext('2d')
  for (let f = 0; f < 120; f++) {
    seed = fixed
    c = full
    c.putImageData(bg, 0, 1000)
    leftEvent(f)
    patch.putImageData(full.getImageData(0, 1000, 816, 1020), 0, 0)
    c = patch
    finish(canvas, 1000)
    save(canvas, path.join(dir, String(f).padStart(3, '0') + '.png'))
  }
}
if (!quiet && process.argv[2]) event(process.argv[2])
else stills()
