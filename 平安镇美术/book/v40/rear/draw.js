// 阿穗 · 转过肩。画幅与正身共用，调用者不加二次镜像或位移。
;(function (root) {
  'use strict'
  const { min, max, sin, cos, abs, PI } = Math
  const rad = PI / 180,
    fit = (x, l = 0, h = 1) => min(h, max(l, x))
  const mix = (a, b, t) => a + (b - a) * t
  function s(x, l = 0, h = 1) {
    const u = fit((x - l) / (h - l))
    return u * u * (3 - 2 * u)
  }
  // 一侧两次换撑。角度从侧向背递减；每行：离地、接地、新足印、抬起量。
  const marks = {
    near: [
      [1.98, 1.53, 218, 883, 57],
      [0.97, 0.55, 357, 814, 51],
    ],
    back: [
      [1.93, 1.5, 553, 876, 41],
      [0.93, 0.5, 375, 920, 47],
    ],
    far: [
      [1.48, 1.04, 413, 826, 54],
      [0.48, 0.03, 643, 814, 51],
    ],
    hind: [
      [1.46, 1.01, 761, 920, 39],
      [0.45, 0.01, 625, 920, 43],
    ],
  }
  function pose(angle, step) {
    if (typeof angle === 'object') ({ angle, step } = angle)
    const a = fit(angle || 0, -2, 2),
      k = abs(a),
      q = sin((k * PI) / 4),
      phase = fit(step ?? (1 - a) / 2)
    const p = lionFeet({ yaw: 2 })
    let load = 0
    for (const [part, changes] of Object.entries(marks)) {
      const foot = p[part]
      for (const [lift, plant, x, y, height] of changes) {
        if (k >= lift) break
        const b = fit((lift - k) / (lift - plant)),
          v = s(b),
          u = sin(b * PI) ** 2
        foot.x = mix(foot.x, x, v)
        foot.y = mix(foot.y, y, v)
        foot.lift = u * height
        foot.flex = u
        foot.fold = 0.64 * u * cos(b * PI)
        load = max(load, u)
      }
    }
    const crest = 9 * load,
      hipX = 500 + 150 * k - 30 * s(k, 1, 2)
    p.head = { x: 500 - 150 * sin((k * PI) / 4) - 34 * sin((k * PI) / 2), y: 390 - crest }
    p.chest = { x: 500 - 128 * q - 36 * sin((k * PI) / 2), y: 659 - crest }
    p.hip = { x: hipX, y: 660 - 10 * min(k, 1) - crest * 0.6 }
    return Object.assign(p, { k, sign: a < 0 ? -1 : 1, phase, q, load })
  }
  function rearFeet(angle, step) {
    const p = pose(angle, step)
    if (p.sign < 0)
      for (const part of ['head', 'chest', 'hip', 'near', 'far', 'hind', 'back'])
        p[part].x = 1000 - p[part].x
    return p
  }
  function drawRear(g, angle, step, adornment = {}) {
    const P = pose(angle, step),
      { k, sign, head, hip, chest, q, phase } = P
    if (k === 2) {
      drawLion(g, { yaw: sign * 2, variant: 'B' })
      return
    }
    const ink = '#57172a',
      edge = '#8c2a33',
      line = '#9e443c',
      buff = '#ffd6b6',
      silk = '#fffdf1',
      root = '#cf746f',
      fur = '#fff8e7',
      shade = '#8d0b29',
      red = '#df251e',
      hi = '#ff7940',
      sun = '#ffc14b',
      gleam = '#fff6bd'
    const stops = (grad, colors) => {
      colors.forEach((c, i) => grad.addColorStop(i / (colors.length - 1), c))
      return grad
    }
    const wash = (a, b, ...c) => stops(g.createLinearGradient(0, a, 0, b), c)
    const pool = (x, y, r, ...c) => stops(g.createRadialGradient(x, y, 0, x, y, r), c)
    const brass = (a, b) => wash(a, b, gleam, '#ffc443', '#df701d', '#ffd669', '#ac3b1c')
    function at(x, y, fn, sx = 1, sy = 1, rot = 0) {
      g.save()
      g.translate(x, y)
      g.rotate(rot * rad)
      g.scale(sx, sy)
      fn()
      g.restore()
    }
    function mark(p, c, l, w) {
      if (c) {
        g.fillStyle = c
        g.fill(p)
      }
      if (l) {
        g.strokeStyle = l
        g.lineWidth = w
        g.stroke(p)
      }
    }
    const d = (p, c, l, w = 3) => mark(new Path2D(p), c, l, w)
    const pen = (p, l, w) => d(p, null, l, w)
    function o(x, y, a, b, c, l, w = 3, t = 0) {
      const p = new Path2D()
      p.ellipse(x, y, a, b, t * rad, 0, 2 * PI)
      mark(p, c, l, w)
    }
    function clip(path, fn) {
      g.save()
      g.clip(new Path2D(path))
      fn()
      g.restore()
    }
    function rake(x, y, dx, dy, width, bend, c, n = 8) {
      const len = Math.hypot(dx, dy)
      at(
        x,
        y,
        () => {
          for (let j = 0; j < n; j++) {
            const b = width * (j / (n - 1) - 0.5),
              h = len * (0.79 + 0.21 * sin(9.81 * j + x)),
              a = 1.7 + 0.93 * cos(j * 13.8),
              z = b + bend + sin(27 * j) * 2
            d(`M0 ${b}Q${h * 0.5} ${z - a} ${h} ${b * 0.46}Q${h * 0.51} ${z + a} 0 ${b}`, c)
          }
        },
        1,
        1,
        Math.atan2(dy, dx) / rad,
      )
    }
    // 顶针细丝与长绒共根，根处暗，过肩后逐渐向下收尖。
    function lock(x, y, size, t, deep = false) {
      at(
        x,
        y,
        () => {
          d(
            'M-42 -17Q-38 10 -17 25L-22 15Q-14 31 9 40L4 32Q24 34 43 -16Q26 -9 15 -16L18 -11Q-13 -12 -24 -23L-19 -14Q-32 -14 -42 -17',
            wash(-17, 39, deep ? buff : silk, fur, '#ffe1c7', root),
          )
          d('M-33 -14Q-23 5 -7 12L-16 -3Q-7 11 7 20Q26 7 28 -9Q-5 -13 -16 -18L-13 -12Z', silk)
          rake(-23, -5, 23, 31, 11, 6, '#ab463732', 6)
          rake(23, -11, -9, 26, 13, -4, '#e88b6544', 5)
          pen('M-24 -14Q-8 1 9 4M-13 -8Q-3 10 5 11', fur, 2)
        },
        size,
        size,
        t,
      )
    }
    function cloud(x, y, size, t) {
      at(
        x,
        y,
        () => {
          d(
            'M-44 7Q-25 15 -16 -11C-7 -36 25 -27 28 -11Q30 6 14 11C-9 15 -9 -12 8 -12Q16 -11 15 -4C7 -6 8 3 15 1C26 -3 18 -20 5 -17C-8 -13 -4 5 -19 12Q-34 21 -44 7Z',
            brass(-22, 18),
            edge,
            1.7,
          )
          pen('M-30 12C-13 11 -17 -18 3 -21', gleam, 2.3)
        },
        size,
        abs(size),
        t,
      )
    }
    function seal() {
      // 贴金菱镜，中芯红梅；底纹在绣被上，不随镜面反光移动。
      const leaf =
        'M0 -108C22 -74 65 -67 74 -49Q87 -19 110 0Q82 21 74 47Q59 74 0 108Q-50 71 -72 50Q-76 30 -109 0Q-81 -19 -72 -51Q-64 -68 0 -108Z'
      d(leaf, brass(-100, 100), ink, 5)
      at(0, 0, () => d(leaf, wash(-80, 78, shade, '#ff6c26', shade), edge, 3), 0.89, 0.89)
      for (let j = 0; j < 4; j++)
        at(
          0,
          0,
          () => {
            d('M-11 -81L0 -95L11 -81L0 -73Z', '#068683', ink, 2.6)
            o(-2, -85, 3, 2, gleam)
            pen('M19 -70L39 -62Q57 -57 62 -39L70 -19', gleam, 3)
          },
          1,
          1,
          j * 90,
        )
      o(0, 0, 74, 74, brass(-71, 71), ink, 4)
      o(0, 0, 64, 64, ink, gleam, 2)
      o(0, 0, 57, 57, wash(-55, 56, '#237589', '#76d7cb', '#fff6d4', '#6fb39f'), edge, 2)
      d('M-55 -5Q-53 -47 -17 -51L4 -55L-49 12Z M-51 23L22 -51L26 -48L-48 29Z', '#ffffffbb')
      for (let i = 0; i < 5; i++)
        at(
          0,
          0,
          () => {
            d(
              'M-2 2C-23 -1 -34 -43 -12 -45Q-4 -47 0 -40C20 -57 32 -24 13 -9Q8 -1 -2 2Z',
              wash(-43, 0, '#ffd396', '#fc633d', '#be1431'),
              ink,
              3,
            )
            pen('M-14 -37Q-11 -42 -5 -39M-6 -17L-3 -9M5 -20L2 -10', gleam, 2.6)
            o(0, -23, 2.9, 3.8, gleam)
          },
          1,
          1,
          72 * i,
        )
      o(0, 0, 12, 12, brass(-12, 12), ink, 2.6)
      o(-3, -4, 5, 3, gleam)
    }
    const flank = s(k, 1, 2)
    let parts, body
    g.save()
    g.lineJoin = 'round'
    g.lineCap = 'round'
    if (sign < 0) {
      g.translate(1000, 0)
      g.scale(-1, 1)
    }
    drawLion(g, { yaw: 2, variant: 'B', rearParts: (p) => (parts = p) })
    drawBody(g, { yaw: 2, variant: 'B', rearPose: P, rearBody: (p) => (body = p) })
    function mantle() {
      // 弧面贴花：从正背中心沿头围行至右缘，侧转时从左边露出耳钱、眼和颌须。
      const e = -316 + 35 * s(k, 0, 1) + 582 * s(k, 0.86, 2.03)
      const r = 316 - 22 * flank,
        w = r - e,
        m = (e + r) * 0.5
      const y = -234 + 55 * flank + 145 * s(k, 1.58, 2)
      const base = 241 - 58 * flank - 139 * s(k, 1.62, 2)
      const hood = `M${e} -19 C${e} ${y * 0.56} ${m - w * 0.42} ${y} ${m} ${y} C${m + w * 0.34} ${y} ${r} ${y * 0.57} ${r} -16 C${r} ${base * 0.51} ${m + w * 0.4} ${base} ${m} ${base} C${m - w * 0.37} ${base} ${e} ${base * 0.44} ${e} -19Z`
      d(hood, pool(-64 * sign, -164, 453, '#ff9953', '#ee3921', '#c4132c', '#6c102d'), ink, 5)
      clip(hood, () => {
        g.scale(sign, 1)
        const cx = sign * (170 * k + 107 * flank)
        at(cx, -37, () => {
          for (const dir of [-1, 1])
            at(
              0,
              0,
              () => {
                d(
                  'M67 -76C167 -113 206 -65 235 -136C253 -87 194 -63 155 -66L188 -59Q162 -45 123 -54Q91 -66 67 -76Z',
                  brass(-129, -49),
                  edge,
                  2,
                )
                cloud(177, -79, 1.27, 13)
                o(213, -53, 6, 6, sun, edge, 1.3)
                rake(102, -135, 58, 23, 22, 9, '#ffcb7e55', 9)
              },
              dir,
              1,
            )
        })
        for (let i = 0; i < 3; i++) {
          const base = 29 + i * 75,
            offset = sign * (45 * sin(k * 1.65) - 18 * i * q)
          at(offset, base, () => {
            const wave =
              'M-528 -26Q-471 12 -398 -12C-328 -50 -312 -84 -256 -36Q-197 13 -136 -34C-81 -4 -78 21 0 18C67 23 91 -17 136 -34C187 5 213 2 266 -36C328 -87 345 -29 409 -25Q462 -5 518 -35'
            d(wave + 'V215H-528Z', wash(-32, 69, '#7c0b27', '#ca1b24', '#fe552a', '#a5152e'))
            pen(wave, ink, i === 0 ? 27 : 46)
            pen(wave, i === 0 ? brass(-39, 26) : wash(-46, 43, fur, silk, buff, root), i === 0 ? 18 : 37)
            at(0, -25, () => {
              pen(wave, edge, 12)
              pen(wave, sun, 7)
              pen(wave, gleam, 2)
            })
            if (!i) {
              pen(wave, gleam, 2.7)
              return
            }
            for (let j = -8; j <= 8; j++) {
              const x = j * 51,
                y = abs(x) < 144 ? 18 - 51 * (x / 143) ** 2 : -10 - 24 * ((abs(x) - 203) / 70) ** 2
              lock(x, y, 0.78 + 0.085 * cos(j * 19), -16 * sin(j * 1.12), true)
            }
          })
        }
        at(cx, -39, seal, 1 - 0.38 * q, 1, 5 * q * sign)
      })
    }
    function face() {
      const orbit = s(k, 0.68, 2),
        turn = 1 - orbit,
        fold = 1 - s(k, 0.71, 1.32)
      const x = -258 + 147 * orbit,
        nose = -267 + 3 * orbit
      if (k > 0.68)
        at(173 * fold, 0, () => {
          const jawScale = 0.52 + 0.48 * orbit
          at(
            -253 + 72 * orbit,
            2 - 15 * fold,
            parts.jaw,
            0.555 * jawScale,
            0.99 - 0.48 * (1 - s(k, 0.86, 1.69)),
          )
          at(-278 + 67 * orbit, -126, parts.mirrorPlate, 0.37 * (1 - 0.4 * fold), 1, -7)
          at(x, 0, () => parts.eye(1), 1.015 * orbit + 0.38 * turn, 0.958, 6)
          at(
            -240 + 110 * orbit,
            92,
            () => {
              d(
                'M-72 -26Q20 45 100 -9L90 4Q151 -2 173 -61Q175 26 117 57L130 59Q46 108 -55 33Z',
                wash(0, 80, fur, buff, root),
                ink,
                3,
              )
              rake(53, 59, 77, -12, 23, 9, '#ae563c39')
            },
            0.35 + 0.65 * orbit,
            1,
          )
          at(
            nose,
            -22,
            () => {
              parts.pipes()
              at(55, 0, parts.nose, 2.17, 1)
            },
            0.288 * (0.49 + 0.51 * orbit),
            1,
          )
        })
    }
    function shell() {
      const rot = s(k, 0.25, 2),
        coin = -301 + 428 * rot,
        earX = -233 + 450 * rot
      const sink = s(k, 0.76, 1.65)
      if (k < 1.65)
        at(233 - 95 * sink, -148 + 115 * sink, () => parts.ear(1), -1.15 + 0.35 * sink, 1.06, 104)
      // 耳根绕冠顶背后走弧，内耳跟着耳尖，始终在后脑外轮廓之后。
      at(
        earX,
        -148 - 63 * rot - 44 * sin(PI * rot),
        () => parts.ear(1),
        1.15 + 0.08 * rot,
        1.06 + 0.04 * rot,
        -104 + 127 * rot,
      )
      d(
        'M-260 55C-340 -75 -221 -218 -132 -216Q-11 -249 112 -213C248 -212 330 -80 278 46Q305 164 212 191Q118 238 9 220C-144 222 -297 176 -260 55Z',
        pool(-75, -149, 397, hi, red, shade, ink),
        ink,
        6,
      )
      if (flank > 0)
        at(201, 14, () => {
          d(
            'M-60 -154C59 -154 91 -46 73 55L83 45Q96 145 -26 182L1 162Q-53 180 -128 165Q-9 63 -60 -154Z',
            wash(-130, 172, red, hi, shade),
            ink,
            4,
          )
          d(
            'M-17 -82Q16 -56 15 -2L30 -17Q61 39 30 82L50 74Q12 161 -75 129L-53 122Q-117 113 -115 59Q-38 -24 -17 -82Z',
            wash(-86, 131, buff, fur, root),
            line,
            4,
          )
          cloud(-4, 49, 1.83, -48)
        })
      face()
      if (k < 1.93) mantle()
      // 耳钱底下的一撮颊绒向后盖住下颌的根部。
      const tuft = s(k, 0.35, 0.98) * (1 - s(k, 1.54, 1.96))
      if (tuft > 0)
        at(
          coin,
          7,
          () => {
            d(
              'M-2 -48Q4 -98 57 -124L41 -99Q87 -123 105 -116Q84 -79 42 -60L60 -59Q37 -35 13 -25Z',
              wash(-117, -28, silk, fur, buff, root),
              line,
              3,
            )
            d(
              'M-6 -2Q23 26 48 16L30 35Q84 55 105 48L94 63Q129 92 135 103L107 96Q99 138 54 152L62 138Q28 162 -6 149L10 134Q-32 121 -39 80Q-14 89 -9 59L-27 64Q-4 44 -6 -2Z',
              wash(0, 146, '#dc896c', fur, silk, buff, root),
              ink,
              4,
            )
            rake(32, 39, -21, 91, 28, 8, '#da674854')
            rake(76, 68, -18, 69, 23, 5, '#da674859')
            cloud(51, 75, 0.95, -41)
          },
          tuft,
          tuft,
        )
      if (k > 1.21)
        at(
          coin - 14,
          66,
          () => {
            d(
              'M16 -31C48 -15 68 8 77 30L56 23Q79 43 74 70L57 63Q68 86 56 106L38 93Q30 135 -21 145L-7 129Q-52 161 -109 143L-145 106Q-31 104 -5 32Z',
              wash(-5, 145, shade, red, hi, shade),
              ink,
              4,
            )
            d(
              'M-2 -1Q44 14 53 47L37 39Q55 70 37 90L37 71Q-4 126 -76 129L-20 42Z',
              wash(8, 132, buff, silk, fur, root),
              line,
              3,
            )
            cloud(3, 48, 1, -14)
          },
          s(k, 1.21, 1.84),
          s(k, 1.21, 1.84),
        )
      // 角根保持贴在头顶。角尖和三箍一起绕头转，正背不翻转底座。
      at(
        -117.78 * q,
        -206 - 3 * q,
        () => {
          d(
            'M-89 13Q-89 -34 -34 -39L-47 -47Q18 -55 47 -28L45 -36Q85 -20 89 13Q14 57 -89 13Z',
            wash(-31, 40, silk, fur, root),
            line,
            4,
          )
          o(0, 1, 64, 25, brass(-20, 25), ink, 4)
          const tx = -68 * q,
            ty = -119 + 13 * q
          d(
            `M-55 2 Q-55 -63 ${tx - 11} ${ty - 13} Q${tx + 49} ${ty - 18} 27 -67 Q47 -50 55 0 C28 24 -28 25 -55 2Z`,
            wash(-120, 12, hi, red, shade),
            ink,
            5,
          )
          for (let i = 0; i < 3; i++)
            at(
              -i * i * 6 * q,
              -i * 28 - 3,
              () => d('M-54 -9Q-2 8 50 -15L56 -1Q6 24 -54 7Z', brass(-14, 10), '#ae481f', 2.6),
              1 - 0.16 * i,
              1,
              i * -9 * q,
            )
          at(
            tx,
            ty,
            () => {
              o(0, 0, 42, 42, pool(-15, -22, 69, '#ffd27d', hi, red, shade), ink, 4)
              for (let j = 0; j < 33; j++)
                at(
                  0,
                  0,
                  () => d('M-5 -37Q0 -46 8 -44L5 -39L11 -41L7 -31Z', j > 16 ? hi : red),
                  1,
                  1,
                  j * 11,
                )
              rake(-23, -2, 20, -27, 25, 10, '#fff3b798')
              rake(-11, 21, 33, -15, 15, 9, '#6f122447')
            },
            sign,
            1,
          )
        },
        1,
        0.93,
        -8 * q,
      )
      at(coin, 4, parts.pendant, 0.71 + 0.29 * q, 1, 8 * q)
      if (k < 0.51)
        at(301 + 19 * s(k, 0, 0.51), 4, parts.pendant, -0.71 * (1 - s(k, 0.05, 0.51)), 1, -8 * q)
    }
    function frame() {
      const { near, far, hind, back } = P
      const stepIn = 1 - s(k, 0.93, 1.93)
      const w = 1 + 0.45 * stepIn,
        dx = 42 * q,
        dy = 38 * stepIn
      const pivot = hip.x - dx
      const foot = (f, farther, front) => body.leg(f, farther, front)
      if (k > 1.65) body.tail()
      if (k < 1.24) {
        foot(far, true, true)
        foot(near, false, true)
      }
      if (k < 0.88)
        at(
          hip.x,
          0,
          () => {
            g.translate(-hip.x, 0)
            foot({ ...back, x: 2 * hip.x - back.x }, false, false)
          },
          -1,
          1,
        )
      else foot(back, true, false)
      foot(hind, false, false)
      at((chest.x + hip.x) * 0.5, (chest.y + hip.y) * 0.5, () => {
        o(0, 0, 220 + 88 * q, 146, pool(-48, -86, 276, hi, red, shade, ink), ink, 6)
        o(-53 * q, 43, 142 + 48 * q, 95, wash(-33, 143, root, fur, '#c36649'), ink, 4)
      })
      if (k >= 1.24) {
        foot(far, true, true)
        foot(near, false, true)
      }
      const bib = chest.x - 24 * q
      at(chest.x, chest.y - 50, () => {
        d(
          'M-150 -40Q15 -119 186 -54L191 46Q148 37 119 81Q80 61 45 93Q13 78 -12 110Q-54 74 -91 88L-150 42Z',
          wash(-20, 101, red, shade, ink),
          ink,
          4,
        )
        pen('M-148 36Q-102 22 -76 62Q-48 50 -11 89Q16 58 54 74Q83 36 128 51Q148 22 188 27', sun, 8)
        for (let j = -3; j <= 3; j++) lock(j * 38, 46 - 3 * j * j, 0.94, j * 8)
      })
      // 绕向背面，紫带随胸扣藏进近臂与被下。尾根的青扣始终不挂带。
      const frontKnot = () => body.jewelKnot(bib, chest.y + 84, adornment.ribbon, adornment.t)
      if (adornment.ribbon && k < 1.48) {
        const edgeX = bib + 280 * s(k, 0.74, 1.48) - 140
        clip(`M0 0H${edgeX}V680q-12 154 -95 290H0Z`, frontKnot)
      } else frontKnot()
      at(
        pivot,
        hip.y + dy,
        () => {
          g.translate(42 * q - hip.x, -hip.y)
          body.cover()
        },
        w * sign,
        1,
        sign < 0 ? 10.3 * s(k, 0.05, 2) : 0,
      )
      at(head.x, head.y, shell, 1.012, 1.012)
      if (k < 1.96) {
        // 尾杆随转体从被沿后翻出，露出整根后才见青扣。尾梢沿原来的弧线走。
        const edgeY = hip.y + mix(155, -125, fit((k - 1.32) / 0.64))
        g.save()
        if (k > 1.32) {
          g.clip(
            new Path2D(
              `M0 0H1000V${edgeY + 84}H${hip.x + 208}Q${hip.x + 105} ${edgeY - 130} ${hip.x - 130} ${edgeY + 40}H0Z`,
            ),
          )
        }
        const x = hip.x + 129 * s(k, 0, 1.65) + 26 * sign * sin(phase * PI),
          y = hip.y - 121 + 35 * (1 - q)
        if (k > 1.65) {
          // 侧面尾尖仍在被后；只露出箍底以下的杆。
          g.clip(new Path2D(`M0 ${y + 21}H1000V1000H0Z`))
        }
        const stem = `M${hip.x + 24 * q} ${hip.y + 41} Q${x - 14 * sign} ${hip.y + 9} ${x} ${y - 6}`
        pen(stem, ink, 47)
        pen(stem, red, 37)
        pen(stem, sun, 17)
        pen(stem, gleam, 5)
        if (k <= 1.65)
          at(
            x,
            y,
            () => {
              d(
                'M-4 16C-62 -12 -62 -49 -48 -76L-40 -59Q-36 -83 -17 -92L-22 -76Q4 -95 -2 -129C30 -103 33 -81 28 -59L47 -85Q64 -45 37 -19L54 -25Q45 1 10 13Z',
                wash(-100, 12, silk, fur, buff, root),
                ink,
                5,
              )
              d(
                'M-18 -8Q-42 -18 -43 -50L-29 -36Q-30 -53 -15 -68L-17 -45Q9 -79 8 -106Q28 -84 10 -40L43 -62Q34 -17 -18 -8',
                silk,
              )
              rake(-17, -26, 30, -60, 29, 8, '#c7705742', 11)
              rake(8, -24, 33, -32, 25, -6, '#c7705752', 6)
              d('M-29 -7Q-4 7 27 -2L23 22Q-4 28 -31 14Z', brass(-8, 24), ink, 4)
            },
            sign,
            1,
            8 * sign + 14 * q,
          )
        at(hip.x + 18 * q, hip.y + 46, () => body.jewelKnot(0, 0), sign, 1)
        g.restore()
      }
    }
    frame()
    g.restore()
  }
  Object.assign(root, { drawRear, rearFeet })
})(globalThis)
