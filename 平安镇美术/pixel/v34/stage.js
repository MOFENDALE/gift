const scenery = Promise.all([
  actors,
  load('stage', 'street/stage.png'),
  load('lane', 'street/lane.png'),
  load('rabbit', '../v33/sprites/pearl.png'),
  load('fox', '../v33/sprites/ember.png'),
])
const tau = Math.PI * 2
function glow(g, x, y, r, amount, color = '255,146,47') {
  if (amount <= 0) return
  const grad = g.createRadialGradient(x, y, 0, x, y, r)
  grad.addColorStop(0, `rgba(${color},${amount})`)
  grad.addColorStop(0.44, `rgba(${color},${amount * 0.38})`)
  grad.addColorStop(1, `rgba(${color},0)`)
  g.fillStyle = grad
  g.fillRect(x - r, y - r, r * 2, r * 2)
}
function firework(g, t, x, y, r, color) {
  if (t < 0 || t >= 55) return
  const u = t / 55
  glow(g, x, y, r * 1.4, 0.35 * (1 - u), color)
  for (let i = 0; i < 33; i++) {
    const a = (tau * i) / 33,
      d = r * (i % 3 === 0 ? 0.59 : 1) * (0.96 + 0.09 * Math.sin(i * 5))
    for (let k = 0; k < 4; k++) {
      const b = Math.max(0, u - k * 0.024),
        len = d * (1 - (1 - b) ** 4)
      g.fillStyle = `rgba(${color},${clamp(1.4 - u * 1.5 - k * 0.16)})`
      g.fillRect(
        Math.round(x + len * Math.sin(a)),
        Math.round(y - len * Math.cos(a) + b * b * r * 0.45),
        k ? 1 : 3,
        k ? 2 : 3,
      )
    }
  }
}
function street(g, f, lane, light) {
  const pic = images[lane ? 'lane' : 'stage']
  g.imageSmoothingEnabled = true
  g.drawImage(pic, 0, 0, 540, 960)
  const x0 = lane ? 282 : 115,
    width = lane ? 247 : 321
  for (let i = 0; i < 33; i++) {
    const y = lane ? 469 + i : 434 + i * 2
    const wave = Math.sin(i * 1.37 + f * 0.064),
      x = x0 + ((i * 97) % width)
    g.drawImage(pic, (x0 + wave * 1.8) * 2, y * 2, width * 2, 2, x0, y, width, 1)
    g.fillStyle = `rgba(255,209,116,${0.1 + wave * 0.1})`
    g.fillRect(x, y, 6 + (i % 16), 1)
  }
  const lights = lane
    ? [
        [101, 206],
        [100, 380],
        [410, 256],
        [305, 349],
        [512, 349],
      ]
    : [
        [270, 249],
        [179, 330],
        [361, 330],
        [102, 393],
        [451, 416],
        [50, 61],
        [171, 39],
      ]
  lights.forEach(([x, y], i) =>
    glow(g, x, y, i ? 46 : 81, 0.14 + 0.075 * Math.cos(f * 0.084 + i * 5) + light * 0.16),
  )
  if (lane) {
    for (let i = 0; i < 14; i++) {
      const u = ((f + 17 * i) % 84) / 84
      glow(
        g,
        17 + (i % 3) * 21 + 12 * Math.sin(u * 4 + i),
        491 - u * 106,
        14 + u * 18,
        0.16 * (1 - u),
        '255,250,220',
      )
    }
  } else {
    firework(g, f - 220, 373, 137, 58, '255,194,100')
    firework(g, f - 269, 134, 128, 69, '255,157,100')
    firework(g, f - 410, 186, 116, 87, '255,221,138')
    firework(g, f - 424, 377, 161, 77, '255,131,99')
    firework(g, f - 447, 307, 74, 52, '255,229,163')
  }
}
function snow(g, f) {
  for (let i = 1; i < 122; i++) {
    const y = ((i * 197 + f * (0.47 + (i % 7) * 0.115)) % 975) - 8,
      x = ((i * 319 + 18 * Math.sin(f * 0.017 + i) + f * 0.12 + 550) % 560) - 10
    g.fillStyle = `rgba(241,247,255,${0.16 + 0.075 * (i % 6)})`
    const d = i % 8 ? 1.5 : 3
    g.fillRect(Math.round(x), Math.round(y), d, d)
  }
}
function lantern(g, amount, label, frame) {
  g.save()
  g.translate(105, 752)
  oval(g, 0, 56, 63, 9, '#100e21ad')
  glow(g, 0, 25, 174, 0.78 * amount)
  oval(g, 0, 56, 74, 11, `rgba(255,172,55,${amount * 0.42})`)
  function box(x, y, w, h, c) {
    g.fillStyle = c
    g.fillRect(x, y, w, h)
  }
  const gold = amount > 0.25 ? '#ffcd64' : '#b88654'
  for (const [w, y] of [
    [43, 49],
    [34, 41],
    [39, -54],
  ]) {
    box(-w, y, 2 * w, 9, '#361428')
    box(1 - w, y, 2 * w - 2, 3, gold)
    box(3 - w, y + 4, 2 * w - 6, 3, '#94402d')
  }
  g.strokeStyle = '#421329'
  g.lineWidth = 6
  g.beginPath()
  g.arc(0, -53, 23, Math.PI, tau)
  g.stroke()
  g.strokeStyle = gold
  g.lineWidth = 3
  g.stroke()
  oval(g, 0, -2, 56, 50, '#33152b')
  oval(g, 0, -2, 54, 48, '#7b2d39')
  g.save()
  g.globalAlpha = amount
  oval(g, 0, -2, 54, 48, '#ef3820')
  oval(g, 0, -2, 48, 47, '#ff711e')
  glow(g, 0, -2, 56, 1, '255,233,85')
  g.restore()
  for (const w of [26, 43, 53]) {
    g.strokeStyle = gold
    g.lineWidth = 1.5
    g.beginPath()
    g.ellipse(0, -2, w, 48, 0, 0, tau)
    g.stroke()
  }
  for (const y of [-48, 39]) {
    box(-32, y, 64, 5, '#6b1e25')
    box(-31, y, 62, 2, gold)
  }
  const text = Array.from(label || '福')
  const short = text.length <= 3
  g.translate(0, -2)
  g.rotate(Math.PI / 4)
  box(-23, -23, 46, 46, gold)
  box(-21, -21, 42, 42, amount > 0.25 ? '#ffe992' : '#e1bc89')
  g.rotate(-Math.PI / 4)
  g.textAlign = 'center'
  g.textBaseline = 'middle'
  g.font = `bold ${short && text.length > 1 ? 18 : 31}px KaiTi,serif`
  g.fillStyle = '#8f201d'
  g.fillText(short ? text.join('') : '福', 0, 1, 45)
  if (amount) glow(g, 0, 0, 110, (0.15 + 0.04 * Math.sin(frame * 0.25)) * amount)
  g.restore()
}
function neighbour(g, f, kind, x, y) {
  const im = images[kind],
    w = im.width,
    h = im.height
  g.save()
  g.translate(x, y)
  oval(g, 0, 0, w * 0.48, 7, '#100e21bf')
  g.imageSmoothingEnabled = false
  const a =
    kind === 'rabbit'
      ? ease((f - 106) / 10) - ease((f - 123) / 13)
      : ease((f - 22) / 12) - ease((f - 57) / 20)
  // Keep the paws fixed. A small nod while the messenger passes.
  g.translate(-Math.floor(w / 2), -h)
  for (let j = 0; j < h; j++) {
    const dx = Math.round((kind === 'rabbit' ? 4 : -3) * a * (1 - j / h)),
      dy = Math.round(3 * a * (1 - j / h))
    g.drawImage(im, 0, j, w, 1, dx, j + dy, w, 1)
  }
  g.restore()
}
function spark(g, f, source, lion) {
  // 从蒸笼旁的小火星到额镜，交给狮子带过长街。
  for (let i = 8; i >= 0; i--) {
    const k = f - i,
      t = ease((k - 116) / 44)
    if (k < 110 || k > 180) continue
    const x = source + (lion - 44 - source) * t + 98 * Math.sin(t * Math.PI),
      y = 490 + 131 * t - 62 * Math.sin(t * Math.PI)
    const light = ease((k - 110) / 8) * (1 - ease((k - 160) / 14)) * (1 - i / 9)
    glow(g, x, y, 31, light * 0.74)
    oval(g, x, y, 5 * light, 6 * light, '#ffec97')
  }
}
function stage(g, f, who, ribbon) {
  const lane = f >= 90 && f < 210,
    light = ease((f - 401) / 12)
  g.save()
  if (lane) {
    // Track the front paws in world space, moving street and neighbours together.
    const pan = Math.round(-score[f][0] * 1.06)
    g.translate(pan - 212, -295)
    g.scale(1.4, 1.4)
    street(g, f, true, 0)
    g.restore()
    g.save()
    neighbour(g, f, 'rabbit', 89 + pan, 518)
    actor(g, f, 365 + score[f][0] * 2 + pan, 866, 2, ribbon)
    spark(g, f, 89 + pan, 365 + score[f][0] * 2 + pan)
  } else {
    street(g, f, false, light)
    if (f < 90) neighbour(g, f, 'fox', 449, 580)
    if (f >= 210 && f < 360) {
      const beat = [210, 240, 260, 282, 296, 306, 328, 351].reduce(
        (a, b) => a + Math.max(0, 1 - Math.abs(f - b) / 5),
        0,
      )
      glow(g, 270, 249, 200, 0.33 * beat)
      for (let i = 0; i < 24; i++) {
        const t = f - 282 - (i % 4)
        if (t >= 0 && t < 20) {
          g.fillStyle = `rgba(255,239,194,${(20 - t) / 24})`
          g.fillRect(265 + (i % 2 ? 1 : -1) * (i * 3 + t * 3), 808 - 4 * t + 0.19 * t * t + (i % 6), 3, 2)
        }
      }
    }
    lantern(g, light, who, f)
    actor(g, f, 325, 812, 2, ribbon)
    glow(g, 157, 759, 80, Math.max(0, 1 - Math.abs(f - 404) / 8), '255,235,132')
    if (f > 402) glow(g, 141, 710, 154, light * 0.26)
  }
  g.restore()
  snow(g, f)
}
function keepsake(g, ribbon, who, lit, age = 100) {
  street(g, 452, false, lit ? 1 : 0)
  g.save()
  g.translate(0, -44)
  lantern(g, lit ? 1 : 0, who, 0)
  g.restore()
  actor(g, lit ? 479 : 68, 325, 768, 2, ribbon, age)
  if (age < 42) firework(g, age, 399, 699, 59, '255,222,124')
}
