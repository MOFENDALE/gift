// 回灯渡 · 醒狮的四足、狮被与尾帚。原画框 1000 方；脚影由镜头据 lionFeet 单独处理。
;(function (world) {
  'use strict'
  const { PI, sin, cos, min, max, abs } = Math,
    tau = PI * 2
  const unit = (x) => max(0, min(1, x || 0))
  const mix = (a, b, t) => a + (b - a) * t
  function pose(p = {}) {
    const yaw = min(2, abs(p.yaw ?? 1)),
      q = min(1, yaw),
      side = yaw - q
    const view = (a, b, c) => mix(mix(a, b, q), c, side)
    const sit = unit(p.sit),
      lie = unit(p.lie),
      stretch = unit(p.stretch),
      crouch = unit(p.crouch),
      paw = unit(p.paw)
    const run = unit(p.run),
      phase = ((p.phase || 0) % 1) + 1,
      cycle = tau * phase
    const stride = view(0, 260, 308),
      depth = view(124, 72, 0)
    const dip = (d) => run * (17 * cos(2 * (cycle - tau * d)) - 7)
    const bounce = p.bounce || 0,
      breath = p.breath || 0
    const chestY =
      29 * sit + 142 * lie + 130 * stretch + 81 * crouch - 12 * paw + dip(0.22) + bounce + breath * 4
    const hipY =
      121 * sit + 100 * lie - 46 * stretch + 72 * crouch + dip(0.15) + bounce * 0.52 + breath * 2.3
    const sway = run * 8 * sin(cycle - 0.5)
    const head = {
      x: max(
        342,
        view(500, 385, 350) + q * (7 * sit - 50 * lie - 48 * stretch - 23 * crouch) + 18 * paw + sway,
      ),
      y: 390 + 20 * sit + 165 * lie + 130 * stretch + 83 * crouch - 19 * paw + dip(0.27) + bounce * 0.83,
    }
    const chest = { x: head.x + view(0, 10, 22) - 14 * paw, y: 659 + chestY }
    const hip = {
      x: view(500, 752, 770) + q * (12 * stretch - 47 * sit - 12 * lie) + sway * 0.55,
      y: 650 + hipY,
    }
    // 对角小跑；承重匀速，回摆两端速度连续，腕先折而后伸掌。
    function foot(x, y, start, front, raise) {
      const f = (phase - start) % 1,
        s = unit((f - 0.42) / 0.58),
        sweep = run * (f - 0.21 - s * s * (3 - 2 * s))
      const flex = sin(PI * s) ** 2 * run
      return {
        x: x + stride * sweep,
        y: y - depth * sweep,
        lift: raise + flex * (front ? 108 : 89) * (1 + 0.19 * sin(tau * s)),
        flex,
        fold: flex * cos(PI * s),
      }
    }
    // 伏地时远掌先够，近掌接上。坐落后收近后趾；鼓胯伸腰时两后掌不滑。
    const sprawl = unit(lie + stretch),
      tuck = unit(sit + lie)
    const reach = unit((sprawl - 0.17) / 0.83),
      trail = unit(sprawl / 0.82)
    const lift = (s, h) => (s === 1 ? 0 : sin(PI * s) ** 2 * h)
    const near = foot(
      view(629, 453, 366) - q * (137 * reach + 30 * stretch),
      920,
      0,
      true,
      lift(reach, 21),
    )
    const far = foot(
      view(371, 245, 257) - q * (94 * trail + 14 * stretch) - view(76, 127, 148) * paw,
      view(920, 881, 866),
      0.5,
      true,
      view(178, 184, 166) * paw + lift(trail, 17),
    )
    const hind = foot(
      view(671, 775, 791) - q * 159 * tuck,
      view(836, 908, 913),
      0.5,
      false,
      lift(tuck, 31),
    )
    const back = foot(view(329, 610, 675), view(836, 863, 864), 0, false, 0)
    return {
      head,
      near,
      far,
      hind,
      back,
      chest,
      hip,
      q,
      side,
      paw,
      stretch,
      lie,
      sit,
      crouch,
      run,
      cycle,
    }
  }
  function drawBody(g, p = {}) {
    const P = p.rearPose || pose(p),
      { near, far, hind, back, chest, hip, q, paw, stretch, lie, sit, crouch, run, cycle } = P
    const v = p.variant || 'B',
      t = p.t || 0,
      baby = v === 'B',
      strong = v === 'C',
      dark = v === 'black',
      pale = v === 'white',
      pink = v === 'pink',
      jade = v === 'jade',
      gold = v === 'gold'
    const [ink, shade, red, hi, shadow, cream, light, stone, jewel] = {
      black: [
        '#180e22',
        '#151226',
        '#312943',
        '#685575',
        '#181329',
        '#50465c',
        '#a69291',
        '#a2172e',
        '#ff6641',
      ],
      white: [
        '#373456',
        '#7892b5',
        '#d5e5ed',
        '#fffef8',
        '#8b9bcc',
        '#fcffff',
        '#ffffff',
        '#244fbb',
        '#73eefb',
      ],
      pink: [
        '#691e44',
        '#ac295e',
        '#ef6086',
        '#ffbec2',
        '#e8969a',
        '#fff0e8',
        '#fffced',
        '#cb3267',
        '#ff91a2',
      ],
      jade: [
        '#143c40',
        '#005467',
        '#069381',
        '#79da83',
        '#0e8379',
        '#a3f0af',
        '#fffec6',
        '#bd3926',
        '#ff8654',
      ],
      gold: [
        '#6c2123',
        '#ad3a15',
        '#ea8921',
        '#ffe770',
        '#d16c20',
        '#ffe381',
        '#fffacf',
        '#04786b',
        '#7cfac7',
      ],
    }[v] || [
      '#521929',
      '#831637',
      '#e63929',
      '#ff8644',
      '#d58380',
      '#fff7df',
      '#fffef2',
      '#027973',
      '#55e9cb',
    ]
    const edge = dark ? ink : pale ? '#594464' : '#923544',
      copper = '#a63d1b',
      sun = '#ffc255',
      gleam = '#fff2a9'
    const silk = dark ? '#352b41' : pale ? '#d4e5fd' : gold ? '#ffc33d' : jade ? '#53c48f' : '#ffddbd'
    function at(x, y, fn, a = 0, sx = 1, sy = sx) {
      g.save()
      g.translate(x, y)
      if (a) g.rotate(a)
      g.scale(sx, sy)
      fn()
      g.restore()
    }
    function wash(y, z, ...colors) {
      const k = g.createLinearGradient(0, y, 0, z)
      colors.forEach((c, i) => k.addColorStop(i / (colors.length - 1), c))
      return k
    }
    function glow(x, y, r, ...colors) {
      const k = g.createRadialGradient(x, y, 0, x, y, r)
      colors.forEach((c, i) => k.addColorStop(i / (colors.length - 1), c))
      return k
    }
    const brass = (a, b) => wash(a, b, gleam, sun, '#e47118', '#ffce60', '#ac3c1d')
    function mark(path, c, l, w) {
      if (c) {
        g.fillStyle = c
        g.fill(path)
      }
      if (l) {
        g.strokeStyle = l
        g.lineWidth = w
        g.stroke(path)
      }
    }
    const d = (path, c, l, w = 3) => mark(new Path2D(path), c, l, w)
    const pen = (path, l, w = 3) => d(path, null, l, w)
    function oval(x, y, rx, ry, c, l, w = 3, a = 0) {
      const path = new Path2D()
      path.ellipse(x, y, rx, ry, a, 0, tau)
      mark(path, c, l, w)
    }
    function tuft(x, y, angle, scale = 1) {
      at(
        x,
        y,
        () => {
          d(
            'M-25 -11Q-19 11 -3 15L-8 9Q2 17 8 16L5 12Q19 14 27 -10Q15 -6 11 -11Q3 1 -1 -9Q-11 -4 -25 -11',
            wash(-8, 17, cream, silk, shadow),
          )
          d('M-19 -8Q-14 3 -7 6L-10 -1Q-1 7 6 7L2 3Q11 5 22 -9Q10 -6 6 -12Q-2 -9 -19 -8', light)
          pen('M-17 -2Q-12 9 -6 10M13 3L9 9', shadow + '9c', 1.4)
        },
        angle,
        scale,
      )
    }
    function curls(x, y, s, flip = 1) {
      at(
        x,
        y,
        () => {
          d(
            'M-41 10C-15 17 -18 -14 1 -17C24 -22 32 7 10 9C-4 11 -6 -9 9 -6C4 -6 5 4 12 2Q20 -3 12 -9C-7 -22 -10 18 -41 10Z',
            brass(-18, 13),
            copper,
            1.4,
          )
          pen('M-19 5Q-4 -20 9 -14', gleam, 1.9)
        },
        0,
        s * flip,
        s,
      )
    }
    // 以相同的局部发根发笔，换步时不抖动。
    function streak(x, y, w, h, c, angle, n = 7) {
      at(
        x,
        y,
        () => {
          for (let i = 0; i < n; i++) {
            const a = (i / n - 0.5) * w,
              b = h * (0.69 + 0.31 * cos(i * 5.84)),
              k = 2 + 1.6 * sin(i * 7.8)
            d(
              `M${a} 0 Q${a - 3 - k} ${b * 0.43} ${a * 0.63 + 4} ${b} Q${a - 3 + k} ${b * 0.34} ${a} 0`,
              c,
            )
          }
        },
        angle,
      )
    }
    function flower(x, y, s, blossom) {
      at(
        x,
        y,
        () => {
          const n = blossom ? 5 : 6
          for (let i = 0; i < n; i++)
            at(
              0,
              0,
              () => {
                d(
                  'M0 -1Q-19 -22 -5 -28L0 -25L4 -29Q17 -24 0 -1Z',
                  blossom ? wash(-28, -1, light, '#ff94a7', red) : brass(-27, 0),
                  edge,
                  1.7,
                )
                pen('M0 -6Q-3 -17 1 -21', light, 1.5)
              },
              (i * tau) / n,
            )
          oval(0, 0, 7, 7, stone, gleam, 2)
        },
        0.15,
        s,
      )
    }
    function tail() {
      const sway = sin(3.7 * t - 0.7) + run * 0.7 * sin(cycle - 1.2)
      const x = min(907, hip.x + q * (137 + 13 * sway) + (1 - q) * 202),
        y = hip.y - 141 + 20 * cos(3.7 * t) + 22 * run * sin(cycle - 0.8)
      const stem = `M${hip.x + 35} ${hip.y + 15} Q${x - 7} ${hip.y - 15 + 17 * sway} ${x} ${y - 6}`
      pen(stem, ink, 49)
      pen(stem, shade, 41)
      pen(stem, red, 30)
      pen(stem, sun, 16)
      pen(stem, gleam, 5)
      at(
        x,
        y,
        () => {
          const narrow = jade || pale || strong
          if (narrow)
            d(
              'M-9 0Q-86 -37 -44 -111Q-44 -73 -27 -84Q-32 -49 -9 0',
              wash(-102, 0, light, cream, shadow),
              ink,
              4,
            )
          d(
            'M-5 15C-48 -4 -69 -29 -46 -78L-40 -61Q-32 -83 -21 -90L-20 -76Q7 -104 -6 -136Q29 -115 32 -66L43 -94Q66 -60 35 -24L58 -34Q47 -3 12 12Z',
            wash(-126, 10, light, cream, silk, shadow),
            ink,
            5,
          )
          d(
            'M-33 -29Q-50 -34 -45 -60L-36 -42Q-30 -65 -14 -77L-18 -59Q10 -85 1 -118Q28 -78 11 -39L39 -71Q40 -34 3 -17L14 -32Q-9 -6 -18 -11L-22 -35L-18 -20Z',
            light,
          )
          d(
            'M-19 6Q24 -1 47 -25L29 -21Q42 -37 45 -47Q10 -22 -10 -23L-2 -17Q-24 -20 -40 -46Q-37 -13 -19 6',
            shadow + '93',
          )
          pen('M-18 -11Q13 -43 13 -69M-8 -17Q21 -34 27 -48M-24 -25Q-32 -41 -22 -52', shadow + '95', 2.6)
          streak(-9, -23, 32, 64, shadow + '69', -2.89, 11)
          streak(4, -29, 28, 40, light + 'bc', -2.54)
          streak(-32, -31, 16, 46, light + '90', -2.82)
          if (gold || strong || dark) {
            curls(-2, -32, 0.67, -1)
            pen('M-32 -25L-14 -14L2 -19L26 -10', sun, 3)
          }
          d('M-28 -5Q-4 10 26 0L22 22Q-8 31 -32 14Z', brass(-8, 24), ink, 3.6)
          pen('M-24 3Q-6 15 20 9', gleam, 3)
          if (pink || baby) flower(-3, 9, pink ? 0.84 : 0.56, pink)
          if (jade || pale) {
            d('M-29 5Q-79 1 -67 -39Q-30 -32 -29 5', wash(-40, 2, gleam, jewel, stone), ink, 3)
            pen('M-62 -33L-29 6', gleam, 1.9)
          }
        },
        0.22 + 0.16 * sway,
        baby ? 1.09 : dark ? 1.14 : 1,
        strong || gold ? 1.17 : baby ? 0.88 : 1,
      )
    }
    function toes(f, farther, up, r) {
      const { x, y, lift, fold } = f
      // 从背爪到亮掌均沿用这一列三趾，不把缩小的掌垫另贴在趾上。
      const pad = unit((up - 0.12) / 0.82),
        turn = pad * pad * (3 - 2 * pad)
      const heel = y - lift
      const base = farther ? '#ce8046' : pink ? '#ffc59e' : '#ffc264'

      at(
        x,
        heel - r * (33 + 26 * turn),
        () => {
          // 上翻时脚掌由短变长，趾列的侧面先露再展。
          at(
            0,
            0,
            () => {
              const coat = glow(
                -16,
                -24,
                83,
                dark ? '#645575' : farther ? '#fcb467' : '#ffe098',
                dark ? '#30293f' : base,
                dark ? '#170f21' : '#c86532',
              )

              at(
                0,
                -3 * turn,
                () =>
                  d(
                    'M-57 17Q-66 1 -45 -20C-25 -40 35 -40 50 -17Q69 13 48 24Q34 32 12 28L-32 27Z',
                    coat,
                    ink,
                    4.5,
                  ),
                0,
                1,
                1 + 0.54 * turn,
              )
              for (const j of [1, -1, 0])
                at(
                  j * 35,
                  (j ? 29 : 32) + turn * (j ? 8 : 29),
                  () => {
                    d('M-21 -6C-29 -33 -14 -46 3 -45Q27 -42 21 -8Q4 3 -21 -6', coat)
                    pen('M-17 -37Q-32 -10 -16 -4Q-6 0 11 -2Q20 -4 21 -12', ink, 4)
                    d(
                      'M-16 -25Q-10 -41 6 -36L-4 -30L7 -31Q-7 -28 -16 -25',
                      dark ? '#a28870' : farther ? '#ffca79' : gleam,
                    )
                    pen('M12 -17L13 -12M14 -23L17 -17', edge + '70', 1.8)
                    if (dark || strong) d('M-11 -11Q-3 -23 5 -12L0 -1Z', brass(-14, 0), ink, 2)
                    if (turn > 0)
                      at(
                        0,
                        -19,
                        () => {
                          oval(
                            0,
                            0,
                            12,
                            15,
                            wash(-15, 15, '#dc5056', '#ff7b6e', '#ffada3'),
                            '#942841',
                            2.8,
                          )
                          oval(2, 6, 4, 2.6, '#ffe4ba')
                        },
                        0,
                        turn,
                      )
                  },
                  -j * 0.31 * turn,
                  j ? 0.94 : 1,
                  j ? 0.94 : 1,
                )
              if (turn > 0)
                at(
                  0,
                  -10,
                  () => {
                    d(
                      'M-30 20C-38 9 -19 -4 -11 -10Q1 -20 14 -10C48 13 30 35 16 30Q0 25 -13 31Q-24 32 -30 20Z',
                      wash(-13, 30, '#ffaea2', '#ff7b6e', '#dc5056', '#ff9c76'),
                      '#8a2539',
                      3,
                    )
                    pen('M-23 9Q-18 1 -10 -2', '#ffc6a5', 3)
                  },
                  PI,
                  turn,
                )
            },
            0,
            1 - 0.2 * sin(PI * turn),
            1,
          )
        },
        -fold * 0.43 + 2.6 * turn,
        r,
      )
    }
    function leg(f, farther, isFront, up = 0) {
      const ax = isFront
        ? chest.x + (farther ? -107 : 106) + (farther ? -5 : -37) * q
        : hip.x + (farther ? -109 : 97) + (farther ? -15 : -57) * q
      const ay = (isFront ? chest : hip).y + 5
      const low = unit(isFront ? lie + stretch : lie + sit)
      const wx = f.x + 11 * q + up * 48 + q * low * (isFront ? 54 : 42),
        wy = f.y - f.lift - 55 - up * 6 + low * (isFront ? -4 : -8)
      const dx = ax - wx,
        dy = min(-14, ay - wy),
        len = Math.max(44, Math.hypot(dx, dy))
      const angle = Math.atan2(dx, -dy)
      const bent = (isFront ? 1 : -1) * (13 + f.flex * 31 + 20 * crouch + 16 * stretch + 13 * lie)
      const r = (farther ? 1 - 0.12 * (isFront ? q : 1) : 1) * (baby ? 1.04 : 1)
      // 伏地前伸时腕横过来，掌根在绒圈后继续向趾心收窄。
      if (low && isFront) {
        const wrist = `M${wx} ${wy} L${f.x + 16} ${f.y - f.lift - 36}`
        pen(wrist, ink, 58 * r)
        pen(wrist, dark ? shade : farther ? '#ce8046' : '#e59244', 49 * r)
      }
      at(
        wx,
        wy,
        () => {
          const k = len / r
          const b = `M-52 0 Q${-92 + bent} ${-k * 0.53} -65 ${-k} Q0 ${-k - 93} 65 ${-k} Q${95 + bent} ${-k * 0.53} 52 0 Q-7 33 -52 0Z`
          d(
            b,
            glow(-38, -k * 0.5, k * 0.58 + 68, farther ? red : hi, farther ? shade : red, shade, ink),
            ink,
            5,
          )
          g.save()
          g.clip(new Path2D(b))
          d(`M-66 ${-k}Q-45 ${-k * 0.5} 33 -28Q-28 -24 -42 -54L-36 -41Q-64 -38 -92 -96`, ink + '36')
          d(`M38 ${-k}Q87 ${-k * 0.64} 25 -43L32 -64L-5 -51Q42 -81 38 ${-k}`, ink + '42')
          streak(-34, -k * 0.78, 42, k * 0.35, gleam + '3b', -0.23, 9)
          d('M-47 -93Q-32 -69 -16 -64Q-50 -72 -51 -79L-37 -75Z', hi + 'a5')
          pen('M-49 -70L-41 -66M26 -70L38 -75M29 -66L43 -71', gleam + '70', 2)
          d(
            'M-64 -55Q-41 -43 -26 -58Q0 -31 27 -57Q44 -43 64 -56L63 -37Q44 -26 27 -40Q1 -15 -25 -39Q-41 -26 -65 -39Z',
            brass(-57, -26),
            edge,
            2.8,
          )
          pen('M-60 -50Q-37 -40 -26 -53Q0 -27 27 -52Q43 -41 60 -50', gleam, 2.6)
          if (isFront) {
            curls(-7, -87, 0.61)
            oval(16, -90, 3, 3, sun)
            d('M20 -100Q26 -110 33 -105Q28 -98 20 -100M20 -98Q30 -94 36 -102Q27 -103 20 -98', sun)
            pen('M-36 -92Q-29 -83 -18 -83', gleam + '99', 2.6)
          }
          d('M-8 -50L0 -64L9 -50L0 -42Z', sun, copper, 1.8)
          g.restore()
        },
        angle,
        r,
      )
      toes(f, farther, up, r)
      at(
        wx,
        wy,
        () => {
          d(
            'M-59 -14Q-35 -18 -18 -9Q5 -5 27 -12L50 -19Q68 -18 60 7L56 4Q48 20 24 16L29 19Q2 27 -19 16Q-45 26 -55 12L-63 14Q-69 0 -59 -14Z',
            wash(-16, 23, cream, silk, shadow),
            ink,
            4,
          )
          for (let i = -2; i <= 2; i++) tuft(i * 23, 2 - i * i * 1.65, -i * 0.12, 0.62)
        },
        angle,
        r,
      )
    }
    // 每一家的上披是独绣；下摆用小回纹压线，不在上一层绒下露半朵花。
    function embroidery() {
      if (pink) {
        pen('M-56 -31Q-7 -22 21 -48L61 -59M-21 -32L-4 -57M22 -48L39 -35', copper, 6)
        pen('M-56 -33Q-7 -24 21 -50L61 -61M-21 -34L-4 -59M22 -50L39 -37', sun, 3)
        flower(-1, -59, 0.7, true)
        flower(48, -31, 0.87, true)
        flower(-38, -27, 0.44, true)
      } else if (jade) {
        pen('M-53 -10Q-20 -30 24 -79', sun, 3.5)
        for (const i of [0, 1, 2])
          at(
            -30 + i * 22,
            -27 - i * 20,
            () => {
              d(
                'M0 0Q29 -17 61 -4Q41 7 0 0M0 0Q-7 -29 -34 -33Q-18 -4 0 0',
                wash(-28, 5, light, sun, cream),
                edge,
                1.2,
              )
              pen('M8 -3L42 -5M-8 -8L-20 -20', stone, 1.6)
            },
            i * 0.18,
          )
      } else if (pale) {
        d(
          'M-53 -17Q-29 -4 8 -54Q13 -79 62 -94L45 -71L78 -77Q52 -54 19 -52L47 -47Q29 -36 9 -44Q-17 -7 -53 -17Z',
          wash(-82, -20, light, cream, shadow),
          shade,
          2.3,
        )
        pen('M-53 -15Q-10 -12 12 -55L53 -79', sun, 3)
        curls(43, -25, 0.81)
      } else if (dark) {
        const bolt =
          'M-67 -18L-13 -76L-17 -51L4 -50L25 -93L43 -82L21 -38L79 -58L37 -21L46 -40L-8 -21L2 -37L-21 -39Z'
        d(bolt, brass(-78, -23), ink, 3)
        pen('M-42 -39L-17 -65M12 -67L26 -88M29 -44L51 -49', gleam, 2)
        oval(64, -33, 5, 5, jewel, sun, 2)
      } else if (gold) {
        for (let i = 0; i < 9; i++)
          at(0, -49, () => d('M-6 -28L3 -49L7 -29L1 -22Z', brass(-46, -27), copper, 1.8), (i * tau) / 9)
        oval(0, -49, 22, 22, glow(-8, -62, 39, gleam, '#fa7427', ink), gleam, 3)
        curls(-54, -39, 0.8)
        curls(60, -39, 0.8, -1)
      } else if (strong) {
        d(
          'M-51 -42Q-28 -14 -33 -56L-15 -50Q5 -68 0 -95Q29 -72 19 -49L40 -69Q45 -37 29 -22L58 -31C28 5 -24 8 -51 -42Z',
          brass(-81, -7),
          copper,
          3,
        )
        d('M-17 -19Q5 -29 4 -61Q33 -19 4 -13Z', red, edge, 2)
        for (let i = -1; i <= 1; i += 2) curls(i * 71, -38, 0.72, i)
      } else if (baby) {
        flower(12, -41, 0.87, false)
        for (const i of [-1, 1])
          at(
            12,
            -41,
            () => {
              d(
                'M28 -4Q44 -24 62 -22Q53 -10 28 -4M27 6Q53 15 57 -3Q42 -6 27 6',
                wash(-20, 8, gleam, sun),
                copper,
                1.2,
              )
              oval(73, -13, 4, 4, gleam)
            },
            0,
            i,
            1,
          )
      } else {
        curls(-19, -32, 1.05)
        curls(57, -49, 1.14, -1)
        d(
          'M-35 -62Q-13 -60 -3 -76Q15 -62 30 -74Q7 -50 -10 -61Q-26 -53 -35 -62Z',
          brass(-75, -51),
          copper,
          2,
        )
        oval(11, -26, 6, 6, gleam, copper, 2)
      }
    }
    function cover() {
      // 三层披沿着同一脊背；越靠下的边缘越迟回摆。
      const sway = run * sin(2 * cycle - 0.88)
      at(
        hip.x - 42 * q,
        hip.y - 24 - 12 * sit - 9 * lie,
        () => {
          for (let i = 0; i < 3; i++)
            at(
              0,
              94 - i * 74 + (2 - i) * 4 * sway,
              () => {
                const hem = 'M-177 0Q-154 29 -121 7Q-85 56 -51 19Q-3 78 42 20Q87 62 126 6Q150 27 182 -2'
                const panel = 'M-177 0C-168 -78 -103 -112 -19 -118Q147 -127 182 -2'
                const shape =
                  panel + 'Q150 27 126 6Q87 62 42 20Q-3 78 -51 19Q-85 56 -121 7Q-154 29 -177 0Z'
                d(shape, glow(-38, -49, 186, hi, red, shade), ink, 6)
                g.save()
                g.clip(new Path2D(shape))
                for (let j = -2; j <= 2; j++)
                  at(
                    j * 80,
                    21 - j * j * 6,
                    () => {
                      d('M-40 -83Q-24 -34 3 -16Q-15 -52 -12 -98Z', '#fff7ce21')
                      d('M29 -106Q47 -61 30 -15L53 -27L55 -86Z', ink + '36')
                      streak(21, -82, 17, 49, ink + '4b', -0.18)
                      streak(-18, -93, 24, 64, light + '3d', -0.31)
                      pen('M-16 -25L-9 -19M-11 -27L-5 -22M11 -21L15 -24', sun + '70', 1.4)
                    },
                    0,
                    0.8,
                    1,
                  )
                if (i === 2) embroidery()
                else
                  for (let j = -2; j <= 2; j++)
                    at(
                      86 * j,
                      -10 - j * j * 4,
                      () => {
                        if (!j || abs(j) === 1) {
                          d('M-17 -2L0 6L17 -2L0 13Z', brass(-2, 13), copper, 1.3)
                          oval(0, -4, 4, 4, gleam, copper, 1.4)
                        }
                      },
                      -0.17 * j,
                      1,
                      0.9,
                    )
                g.restore()
                const border = i === 2 || strong || (dark && i === 1)
                pen(hem, ink, border ? 24 : 41)
                pen(hem, border ? brass(-9, 46) : wash(-18, 51, cream, silk, shadow), border ? 16 : 32)
                at(
                  0,
                  -22,
                  () => {
                    pen(hem, edge, 12)
                    pen(hem, sun, 8)
                    pen(hem, gleam, 2)
                  },
                  0,
                  0.96,
                  1,
                )
                if (!border) {
                  for (let j = -7; j <= 7; j++) {
                    const x = j * 24,
                      y = 11 + 20 * (1 - Math.abs(x) / 175) + 10 * cos(x / 13)
                    tuft(x, y, -0.38 * sin(x / 13), 0.68 + 0.06 * cos(j * 3))
                  }
                } else at(0, -3, () => pen(hem, gleam, 3))
                if (!i || strong)
                  for (let j = -2; j <= 2; j++)
                    at(
                      j * 85,
                      19 - 4 * j * j,
                      () => {
                        for (let k = -2; k <= 2; k++) oval(k * 4, -k * k, 1.4, 2.5, gleam, 0, 0, k * 0.25)
                      },
                      -0.1 * j,
                    )
              },
              0.018 * sway * (2 - i),
              1 - i * 0.08,
              1,
            )
        },
        -0.09 - 0.14 * stretch - 0.14 * sit - 0.1 * run * sin(cycle),
        1.03 - 0.14 * (1 - q),
        1 - 0.12 * lie - 0.23 * sit,
      )
    }
    function jewelKnot(x, y, ribbon = p.ribbon, time = t) {
      at(
        x,
        y,
        () => {
          if (ribbon > 0)
            at(
              0,
              3,
              () => {
                // 先穿过结下，再翻出反面的白金里缎。
                d(
                  'M4 0Q49 46 21 114L41 103L56 119Q77 54 16 0Z',
                  wash(0, 121, '#4a215b', '#cb528a', '#f690a7', '#8c1b60'),
                  ink,
                  3,
                )
                pen('M25 14Q67 60 50 101M28 35Q43 67 32 96', sun, 2)
                const front = 'M-22 -1C-10 63 -66 96 -60 147L-39 128L-17 152C-29 110 38 64 16 -1Z'
                d(
                  front,
                  wash(-2, 148, '#341443', '#9649a8', '#d38cd8', '#893882', '#652465', '#cd79a9'),
                  ink,
                  3.7,
                )
                pen('M-16 9C-10 63 -53 98 -54 132L-38 119L-24 135C-21 93 25 62 11 9', gleam, 2.8)
                d('M-9 18Q-14 62 -29 91Q-4 65 -9 18M-28 117Q-25 81 -8 72Q-29 109 -28 117', light + '43')
                flower(-26, 91, 0.44, false)
                pen('M-13 66L-8 54M-7 70L1 52', sun, 2.6)
              },
              0.14 * sin(3.2 * time) + 0.24 * run * sin(cycle - 1) - 0.11 * q,
              1.26,
              // 拜低时缎面收折在胸前；不让末梢穿过青石。
              unit(ribbon) * min(1 - 0.88 * lie - 0.78 * stretch, unit((886 - y) / 155)),
            )
          for (let j = 0; j < 4; j++)
            at(
              0,
              0,
              () => {
                const loop = 'M-9 0C-29 -54 30 -54 9 0'
                pen(loop, ink, 14)
                pen(loop, stone, 10)
                pen(loop, jewel, 3)
                pen('M-7 -38Q-1 -42 7 -38', light, 2.4)
              },
              (j * PI) / 2,
            )
          d('M0 -29L31 0L0 29L-31 0Z', brass(-28, 28), ink, 3.5)
          d('M0 -18L18 0L0 18L-18 0Z', glow(-7, -8, 24, gleam, jewel, stone, ink), edge, 1.6)
          oval(-4, -6, 5, 3, light)
        },
        -0.13 * q + 0.05 * run * sin(cycle - 0.8),
        1 - 0.19 * lie - 0.14 * stretch,
      )
    }
    if (p.rearBody) {
      p.rearBody({ leg, cover, jewelKnot, tail })
      return P
    }
    g.save()
    g.lineJoin = 'round'
    g.lineCap = 'round'
    tail()
    leg(back, true, false)
    leg(hind, false, false)

    const mid = (chest.x + hip.x) * 0.5,
      cy = (chest.y + hip.y) * 0.5
    at(
      mid,
      cy - 16 * lie - 44 * sit,
      () => {
        oval(0, 0, 224 + 84 * q, 146, glow(-48, -86, 276, hi, red, shade, ink), ink, 6)
        oval(
          -53,
          43,
          142 + 48 * q,
          95,
          wash(-33, 143, shadow, silk, dark ? '#19101f' : '#c36649'),
          ink,
          4,
        )
        for (let i = 0; i < 4; i++) streak(-114 + i * 51, 91 - i * 4, 29, 32, light + '40', -0.56)
      },
      Math.atan2(hip.y - chest.y, Math.max(246, hip.x - chest.x)),
      1,
      1 - 0.19 * lie - 0.11 * stretch - 0.19 * sit,
    )
    cover()
    leg(far, true, true, paw)
    leg(near, false, true)
    at(chest.x, chest.y - 50 - 14 * lie, () => {
      d(
        'M-174 -43C-147 -127 151 -119 194 -51L190 47Q151 37 131 79Q80 58 52 97Q13 83 -12 110Q-63 72 -80 87Q-119 55 -156 61Z',
        wash(-20, 101, red, shade, ink),
        ink,
        4,
      )
      pen('M-150 36Q-115 27 -78 65Q-49 50 -13 86Q15 57 46 74Q75 34 118 52Q144 17 185 26', sun, 9)
      d(
        'M-165 -19Q-108 -75 169 -39Q168 29 107 47L122 20Q94 61 43 55L61 44Q14 54 -16 79Q-37 55 -94 48L-76 44Q-161 35 -165 -19',
        wash(-19, 73, cream, silk, shadow),
        ink,
        4,
      )
      for (let i = -3; i <= 3; i++) tuft(i * 38, 46 - i * i * 3, 0.14 * i, 0.96)
    })
    jewelKnot(chest.x - 24 * q + 121 * lie + 113 * stretch, chest.y + 84 - 45 * lie - 35 * stretch)
    g.restore()
    return P
  }
  world.lionFeet = pose
  world.drawBody = drawBody
})(globalThis)
