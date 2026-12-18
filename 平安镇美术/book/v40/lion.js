// 回灯渡 · 阿穗。坐标以两眼之间为原点，左右分别描画远近的眼鼓与颊花。
function drawLion(g, p = {}) {
  const { abs, min, max, cos, sin, PI } = Math,
    rad = PI / 180,
    v = p.variant || 'B',
    y = p.headYaw ?? p.yaw ?? 1,
    u = min(2, abs(y)),
    k = min(1, u),
    side = max(0, u - 1),
    round = v === 'B',
    bold = v === 'C' || v === 'black',
    dark = v === 'black',
    pink = v === 'pink',
    pale = v === 'white',
    jade = v === 'jade',
    gold = v === 'gold',
    t = p.t || 0
  const [red, light, shade, ink, stone, leaf] = {
    black: ['#292842', '#625572', '#151226', '#241524', '#cc3c23', '#f2b02e'],
    gold: ['#ea8921', '#ffe770', '#af360f', '#6c2123', '#04938c', '#fff0b0'],
    white: ['#d5e5ed', '#fffef8', '#7899b9', '#333059', '#2e62bd', '#3abac8'],
    jade: ['#069381', '#94e66e', '#005467', '#143c40', '#fe7441', '#cbef92'],
    pink: ['#ef6086', '#ffbec2', '#ac295e', '#691e44', '#e63564', '#71aea1'],
  }[v] || ['#df251e', '#ff7940', '#8d0b29', '#57172a', '#098b87', '#64e0cd']
  const buff = dark ? '#514355' : pale ? '#d8e3fb' : pink ? '#ffcdc7' : '#ffd6b6',
    fur = dark ? '#262335' : '#fff9e9',
    silk = dark ? '#675973' : '#fffdf1',
    root = dark ? '#151323' : pale ? '#9ca8cf' : '#ce7773',
    line = dark ? '#160f20' : pale ? '#594464' : '#8e3b3e',
    amber = '#ae4617',
    shine = '#fff6bd',
    gilt = '#ffc14b',
    edge = '#421327',
    soft = '#fff8e6'
  function at(x, y, fn, sx = 1, sy = 1, a = 0) {
    g.save()
    g.translate(x, y)
    if (a) g.rotate(a * rad)
    g.scale(sx, sy)
    fn()
    g.restore()
  }
  function stops(gr, cs) {
    cs.forEach((c, i) => gr.addColorStop(i / (cs.length - 1), c))
    return gr
  }
  function wash(a, b, ...cs) {
    return stops(g.createLinearGradient(0, a, 0, b), cs)
  }
  function pool(x, y, r, ...cs) {
    return stops(g.createRadialGradient(x, y, 0, x, y, r), cs)
  }
  const brass = (a, b) => wash(a, b, shine, '#ffbd36', '#df721b', '#ffce5b', '#9e351c')
  function paint(c, s, w, path) {
    if (c) {
      g.fillStyle = c
      path ? g.fill(path) : g.fill()
    }
    if (s && w) {
      g.strokeStyle = s
      g.lineWidth = w
      path ? g.stroke(path) : g.stroke()
    }
  }
  function d(path, c, s, w = 3) {
    paint(c, s, w, new Path2D(path))
  }
  const pen = (path, s, w = 3) => d(path, null, s, w)
  function oval(x, y, a, b, c, s, w = 3, angle = 0) {
    g.beginPath()
    g.ellipse(x, y, a, b, angle * rad, 0, PI * 2)
    paint(c, s, w)
  }
  function ball(x, y, r, c, s, w = 3) {
    oval(x, y, r, r, c, s, w)
  }
  function mirror(fn) {
    for (const j of [-1, 1]) at(0, 0, () => fn(j), j)
  }
  function curl(x, y, s, a, c) {
    at(
      x,
      y,
      () => {
        d(
          'M-33 13C-9 16 -19 -17 3 -18C30 -19 24 13 5 9C-5 7 -2 -6 6 -4C1 -5 0 3 6 3C17 4 19 -12 4 -12C-13 -13 -6 24 -33 13Z',
          c,
        )
      },
      s,
      s,
      a,
    )
  }
  function plum(x, y, r, col) {
    at(
      x,
      y,
      () => {
        for (let i = 0; i < 5; i++)
          at(
            0,
            0,
            () => {
              d('M0 1C-19 -6 -10 -26 0 -18C10 -26 20 -7 0 1Z', col, amber, 1.6)
              pen('M0 -3L0 -11', shine, 1.5)
            },
            1,
            1,
            i * 72,
          )
        ball(0, 0, 4, gilt, amber, 1.5)
      },
      r / 20,
      r / 20,
    )
  }
  // 末端收尖的排线，明暗随毛流而非均匀勾边。
  function rake(x, y, x2, y2, h, n, c, amp = 1) {
    const vx = x2 - x,
      vy = y2 - y,
      l = Math.hypot(vx, vy)
    at(
      x,
      y,
      () => {
        for (let i = 0; i < n; i++) {
          let b = (i / n - 0.5) * h,
            a = 1.5 + sin(i * 14.2) * 1.6,
            f = l * (0.74 + 0.23 * cos(i * 7.6)),
            o = amp * (5 + 5 * sin(i * 13))
          d(`M0 ${b}Q${f * 0.55} ${b + o + a} ${f} ${b * 0.73}Q${f * 0.62} ${b + o - a} 0 ${b}`, c)
        }
      },
      1,
      1,
      Math.atan2(vy, vx) / rad,
    )
  }
  function gem(x, y, r, col) {
    at(
      x,
      y,
      () => {
        ball(0, 0, 20, brass(-20, 20), ink, 2)
        ball(0, 0, 14, pool(-6, -7, 23, shine, col, ink), amber, 1.4)
        oval(-6, -6, 5, 3, shine, null, 0, -35)
        pen('M5 12Q12 10 13 3', gilt, 1.7)
      },
      r / 20,
      r / 20,
    )
  }
  function ear(j) {
    const high = jade || pale
    at(
      0,
      0,
      () => {
        d(
          'M-52 40Q-39 -42 25 -85Q65 -108 75 -48C103 50 57 99 -14 99L-49 72Z',
          wash(-90, 70, light, red, shade),
          ink,
          6,
        )
        d(
          'M-38 23Q-33 -24 11 -72L11 -63Q45 -108 60 -73C84 -25 87 24 59 60L61 42Q45 85 3 86Z',
          wash(-76, 70, silk, fur, root),
          line,
          3,
        )
        d(
          'M-17 26C-10 -10 12 -39 40 -54Q58 -18 49 2L58 -8Q61 40 15 61Z',
          wash(-58, 55, '#92324a', '#f78574', '#ffc38f'),
          ink,
          3,
        )
        pen('M44 -38Q47 21 22 31M36 -23Q35 -2 26 8', '#ffb69b', 4)
        d('M-34 48Q-26 10 -7 4L-11 23Q12 -6 28 -5L14 18L37 13Q24 58 -12 74', fur, line, 3)
        rake(7, 32, 33, 1, 22, 8, '#d2796459')
        rake(59, -61, 67, -8, 12, 6, '#fff5c296')
        if (bold || high) {
          pen('M-50 19Q-27 -52 18 -84', gilt, 9)
          curl(-13, -44, 0.7, -32, shine)
        }
      },
      1,
      high ? 1.18 : round ? 0.93 : 1,
      j * (p[j > 0 ? 'ear' : 'ear2'] || 0) * 21 + (round ? 10 : 0),
    )
  }
  function pendant() {
    pen('M-14 -55 Q-25 2 2 40', ink, 13)
    pen('M-14 -55 Q-25 2 2 40', gilt, 7)
    if (pink || pale || jade) {
      at(
        0,
        0,
        () => {
          for (let j = -3; j <= 3; j++)
            pen(`M0 18Q${j * 2} 62 ${j * 4 + 9} ${95 - abs(j) * 5}`, j % 2 ? light : red, 4)
          gem(0, 33, 11, stone)
          ball(4, 55, 5, gilt)
        },
        1,
        1,
        5 * sin(t * 4),
      )
    }
    oval(0, 0, 34, 45, brass(-46, 46), ink, 5)
    oval(3, 0, 23, 34, shade, amber, 3)
    oval(4, 0, 21, 31, brass(-31, 31))
    oval(4, 0, 12, 21, stone, amber, 2)
    d('M4 -11L11 0L4 11L-3 0Z', shine)
    pen('M-23 -19Q-17 -34 -7 -35', shine, 5)
    if (pink) plum(0, 0, 32, '#ffc6c9')
  }
  function mirrorPlate() {
    const r = bold ? 1.08 : round ? 0.83 : 1
    at(
      0,
      0,
      () => {
        if (!round) {
          for (let j = 0; j < 12; j++)
            at(0, 0, () => d('M-14 -57L0 -77L14 -57Z', brass(-76, -53), ink, 2.5), 1, 1, j * 30)
        }
        ball(0, 0, 64, shade, ink, 4)
        ball(0, -2, 59, brass(-62, 59), amber, 2)
        ball(0, -2, 49, ink, shine, 2)
        ball(0, -3, 44, wash(-47, 41, '#407b96', '#76c2cb', '#eaffea', '#a2cdd1'), amber, 2)
        d('M-42 0Q-37 -45 5 -45L19 -40L-36 15Z', '#ffffffae')
        d('M-30 25L30 -31L35 -24L-25 31Z', '#fffffba1')
        pen('M-30 -25Q-21 -39 -3 -40', soft, 5)
        if (bold || gold || jade || pink) plum(0, -4, 22, pink ? '#fa8183' : gilt)
        else d('M-1 -17L4 -7L14 -3L3 1L0 12L-4 1L-15 -3L-5 -8Z', shine, amber, 1.7)
      },
      r,
      r,
    )
  }
  function horn() {
    d(
      'M-89 13Q-89 -34 -34 -39L-47 -47Q18 -55 47 -28L45 -36Q85 -20 89 13Q14 57 -89 13Z',
      wash(-31, 40, silk, fur, root),
      line,
      4,
    )
    oval(0, 1, 64, 25, brass(-20, 25), ink, 4)
    d(
      'M-55 2C-47 -42 -60 -79 -79 -119Q-27 -124 10 -84Q47 -50 55 0C28 24 -28 25 -55 2Z',
      wash(-120, 12, light, red, shade),
      ink,
      5,
    )
    for (let i = 0; i < 3; i++)
      at(
        -i * i * 6,
        -i * 28 - 3,
        () => d('M-54 -9Q-2 8 50 -15L56 -1Q6 24 -54 7Z', brass(-14, 10), amber, 2.6),
        1 - 0.16 * i,
        1,
        i * -9,
      )
    if (!bold) {
      let c = dark ? '#ec391f' : red
      ball(-68, -106, 42, pool(-83, -128, 69, '#ffd27d', dark ? '#ff6137' : light, c, shade), ink, 4)
      for (let j = 0; j < 33; j++)
        at(
          -68,
          -106,
          () => {
            d('M-5 -37Q0 -46 8 -44L5 -39L11 -41L7 -31Z', j > 16 ? light : c)
          },
          1,
          1,
          j * 11,
        )
      rake(-90, -109, -70, -136, 25, 10, '#fff3b798')
      rake(-78, -85, -45, -100, 15, 9, '#6f122447')
      for (let j = 0; j < 32; j++)
        at(
          -68,
          -106,
          () => {
            let z = 27 + 8 * sin(j * 53)
            pen(`M${z} 0q5 5 4 11`, j % 2 ? '#fff29b50' : '#98201744', 1.6)
          },
          1,
          1,
          j * 11.25,
        )
      if (pink) plum(-68, -106, 23, '#ffd0c9')
    } else d('M-59 -67Q-66 -107 -103 -133Q-58 -142 -18 -94Q-27 -70 -59 -67Z', brass(-132, -66), ink, 4)
  }
  const mood = p.mood || '',
    happy = mood === '开心',
    tired = mood === '困倦',
    shy = mood === '害羞',
    surprise = mood === '惊喜',
    proud = mood === '得意',
    joy = mood === '亲近',
    hope = mood === '期待',
    curious = mood === '好奇'
  const blink = max(
      p.blink || 0,
      tired ? 0.72 : shy ? 0.19 : proud ? 0.28 : dark ? 0.32 : jade ? 0.18 : 0,
    ),
    smile = max(p.smile || 0, happy ? 0.88 : joy ? 1 : 0),
    shut = max(blink, smile),
    open =
      p.mouth ??
      (surprise
        ? 0.92
        : happy
          ? 0.95
          : shy
            ? 0.04
            : tired
              ? 0.16
              : hope
                ? 0.4
                : joy
                  ? 0.29
                  : dark
                    ? 0.33
                    : gold
                      ? 0.47
                      : jade
                        ? 0.25
                        : pink
                          ? 0.62
                          : pale
                            ? 0.19
                            : round
                              ? 0.52
                              : bold
                                ? 0.82
                                : 0.83)
  function eye(j) {
    const a = j > 0 ? 1 : -1
    oval(0, 0, 120, 120, brass(-110, 120), ink, 5)
    oval(0, 0, 113, 113, wash(-108, 112, shade, red, shade), ink, 3)
    for (let i = 0; i < 11; i++) at(0, 0, () => oval(0, -107, 3.4, 4.5, shine), 1, 1, i * 14 + 32)
    ball(0, 0, 101, wash(-80, 110, root, fur, silk), ink, 4)
    ball(0, -3, 88, pool(9, 34, 117, '#fff7d9', '#ffefcf', '#c79079'), edge, 7)
    g.save()
    g.beginPath()
    g.arc(0, -3, 86, 0, 2 * PI)
    g.clip()
    const lookX = (p.lookX ?? (shy ? -0.6 : proud ? 0.43 : pale ? 0.64 : pink ? -0.4 : 0)) * 16,
      lookY = (p.lookY ?? (hope ? -0.9 : shy ? 0.8 : 0)) * 13
    at(
      -8 + lookX * a - 3 * u * a,
      6 + lookY,
      () => {
        const iris = pale ? '#82cae0' : jade ? '#ffdc5d' : pink ? '#ffad9e' : '#ffb246'
        ball(0, 0, 69, wash(-75, 74, '#25102a', '#451427', pale ? '#275087' : '#883424', iris), edge, 5)
        for (let i = 0; i < 30; i++)
          at(
            0,
            0,
            () => {
              d('M-3 63L0 49L4 64Z', i % 3 ? '#ffe69148' : '#ffef9955')
            },
            1,
            1,
            i * 5 - 75,
          )
        ball(0, -10, 54, pool(0, 0, 60, '#1c1222', '#2b1021', '#421329'))
        pen('M-42 43Q-12 68 29 52', iris, 5)
        oval(-25 * a, -39, 16, 13, '#fffdec', null, 0, -30 * a)
        ball(33 * a, 25, 7, shine)
        ball(-44 * a, -17, 4, soft)
      },
      (round ? 1.04 : 1) * (surprise ? 0.91 : 1),
      round ? 1.04 : 1,
    )
    g.restore()
    // 翻帘的前缘横向铺下；下弧及外圈留在原位。
    if (shut > 0.001) {
      const fold = min(1, smile * 1.37),
        b = -96 + shut * (140 - 10 * fold),
        bend = 28 - 104 * fold
      g.save()
      g.beginPath()
      g.arc(0, -2, 90, 0, PI * 2)
      g.clip()
      d(`M-116 ${b}Q0 ${b + bend} 116 ${b - 5}V-142H-116Z`, wash(-94, 48, root, buff, fur), line, 4)
      // 上帘翻到正面时，瞳心最后藏进下弧，笑时内侧先拢。
      let lower = Math.max(0, Math.min(1, (shut - 0.38) / 0.62))
      let edgeY = 94 - lower * (92 - 30 * (1 - fold))
      d(
        `M-101 ${edgeY - 12}Q0 ${edgeY - 15 - 45 * fold} 101 ${edgeY - 12}V101H-101Z`,
        wash(7, 96, buff, fur, silk),
        line,
        2,
      )
      if (shut > 0.58) {
        g.globalAlpha *= min(1, (shut - 0.58) * 3)
        ball(0, -2, 90, wash(-88, 89, root, buff, fur, buff, silk))
        g.restore()
        g.save()
        rake(5, -62, 42, -21, 42, 12, '#cc684626', 1)
        rake(-17, -59, -58, -21, 29, 8, '#db704024', 1)
      }
      if (shut > 0.58) {
        g.save()
        g.beginPath()
        g.arc(0, -2, 89, 0, 2 * PI)
        g.clip()
        g.globalAlpha *= min(1, (shut - 0.58) * 3.1)
        d('M-96 54Q-35 80 3 62L-12 73Q58 63 95 29L93 95H-94Z', buff)
        rake(-53, 29, -25, 61, 34, 13, '#ba55352e', 0.7)
        rake(42, 19, 13, 62, 29, 12, '#bf58322e', -0.7)
        pen('M-53 50Q-9 71 22 57', silk, 4)
        g.restore()
      }
      g.restore()
      const arc = b + 4 * shut
      if (shut > 0.16) {
        g.save()
        g.beginPath()
        g.arc(0, 0, 94, 0, PI * 2)
        g.clip()
        d(
          `M-94 ${arc - 15}Q-24 ${arc + bend - 6} 92 ${arc - 24}L88 ${arc}Q10 ${arc + bend + 13} -94 ${arc + 2}Z`,
          fur,
          line,
          3,
        )
        pen(`M-89 ${arc}Q-1 ${arc + bend + 11} 93 ${arc - 4}`, edge, 11)
        g.restore()
        if (shut > 0.64)
          at(65, arc + bend * 0.2, () => {
            d('M-16 1Q18 0 46 -21L37 -5L52 -9Q40 9 9 10Z', fur, line, 2)
          })
      }
    }
    // 上眼沿和三束外绒。
    d(
      'M-88 4C-94 -117 45 -122 77 -70L120 -90Q115 -75 101 -66L133 -70Q123 -50 102 -46L124 -44Q117 -29 90 -25C56 -93 -43 -98 -88 4Z',
      edge,
    )
    d(
      'M56 -66Q113 -67 133 -92Q126 -74 107 -62L145 -74Q133 -53 110 -48L143 -53Q120 -29 88 -34Z',
      wash(-89, -33, silk, fur, root),
      line,
      2.5,
    )
    for (let i = 0; i < 5; i++)
      at(
        58 + i * 8,
        -65 + 6 * i,
        () => {
          d('M0 0Q14 4 45 -12Q28 5 4 5Z', silk, line, 0.9)
        },
        1,
        1,
        8 - 3 * i,
      )
    // 长眉从内眼角包过鼓缘，眉梢不与眼珠同缩。
    at(
      0,
      -10 - (surprise ? 14 : 0) + (bold ? 6 : 0) + (curious ? j * 12 : 0),
      () => {
        d(
          'M-114 10C-132 -73 -62 -144 4 -146L-7 -159Q37 -160 73 -141L62 -158Q124 -138 144 -105L139 -116Q165 -92 158 -58Q129 -77 104 -66C35 -96 9 -99 -33 -76C-75 -59 -98 -1 -97 32Z',
          wash(-152, 28, silk, fur, buff, root),
          ink,
          4,
        )
        d(
          'M-109 -23C-90 -114 4 -156 81 -111L70 -124Q125 -114 149 -80Q105 -97 62 -78Q-29 -115 -109 -23Z',
          fur,
        )
        d(
          'M-106 -39Q-85 -103 -18 -127L-30 -111Q13 -147 75 -122Q34 -125 6 -103L18 -119Q-52 -106 -106 -39Z',
          silk,
        )
        rake(-83, -66, -25, -124, 21, 10, '#bd675435', -0.45)
        rake(5, -110, 85, -119, 20, 13, '#c25b4e32', -1)
        rake(64, -100, 125, -87, 21, 11, '#e0836436', -1)
        d('M-101 -9Q-75 -77 -14 -87Q-67 -71 -101 12Z', silk)
        pen('M-50 -90Q-14 -110 28 -103', silk, 4)
        // 迎光绒尖，内侧根簇交短线。
        d('M-114 -8Q-111 -98 -29 -132Q-76 -107 -81 -83L-59 -98Q-105 -33 -114 -8Z', fur)
        for (let z = 0; z < 7; z++)
          at(
            -35 + z * 16,
            -110 + (z - 2) * (z - 2) * 1.4,
            () => {
              d('M-7 5Q4 -13 26 -9Q9 -8 0 4L8 2Q-4 10 -7 5Z', z % 2 ? silk : buff)
            },
            1,
            1,
            (z - 3) * 11,
          )
        if (v === 'A') {
          // 从原画取红白交替的额绒和圆眼鼓。耳侧留整团白绒，不以描金代替厚度。
          d(
            'M-112 -55 Q-97 -108 -59 -122 L-72 -129 Q-23 -167 9 -156 L-3 -169 Q56 -171 94 -143 L92 -155 Q128 -138 154 -103 L129 -110 Q115 -101 93 -110 Q20 -157 -39 -119 Q-70 -97 -112 -55Z',
            wash(-164, -83, '#ff9780', red, shade),
            ink,
            3,
          )
          pen('M-89 -87Q-3 -190 114 -119', '#ffe295', 4)
          d(
            'M-92 -84C-60 -119 -47 -105 -19 -121L-26 -108Q14 -128 58 -107L48 -118Q86 -101 125 -104Q108 -86 85 -91L105 -80Q57 -77 43 -89Q-5 -103 -32 -83L-26 -92Q-74 -74 -93 -33Z',
            wash(-117, -63, fur, silk, buff),
            line,
            2,
          )
          rake(28, -104, 93, -90, 15, -2, '#ab4f4838', 1.25)
        }
        if (dark || jade) {
          d(
            'M-104 -47Q-22 -90 32 -124L12 -137Q88 -148 145 -123L115 -126Q131 -118 142 -99C71 -135 -13 -33 -104 -47Z',
            wash(-143, -65, light, red, shade),
            ink,
            3,
          )
          pen('M-70 -49Q6 -53 88 -125', gilt, 6)
        }
        if (v === 'C') {
          d(
            'M-118 -23Q-144 -67 -86 -101L-96 -84Q-44 -150 17 -159C74 -175 140 -148 150 -181Q171 -121 108 -116Q126 -112 130 -99Q79 -133 7 -125Q-63 -125 -118 -23Z',
            wash(-171, -34, silk, buff, root),
            ink,
            3,
          )
          pen('M-75 -106Q-10 -165 76 -146Q123 -134 142 -156', silk, 5)
        }
        if (bold || gold) {
          curl(44, -111, 1.5, 14, amber)
          curl(43, -113, 1.5, 14, gilt)
        }
      },
      1,
      1,
      bold ? -12 : round ? 7 : 0,
    )
    d(
      'M-67 72Q12 119 79 63L67 82Q96 71 108 52Q101 88 64 101L78 102Q13 147 -65 96L-53 100Z',
      wash(72, 130, silk, fur, root),
      line,
      3,
    )
    rake(16, 107, 77, 87, 19, 9, '#b5686038')
    rake(-24, 104, 24, 103, 14, 7, silk)
  }
  function jaw() {
    at(
      0,
      open * 41,
      () => {
        d(
          'M-162 104Q-142 229 -83 227L-95 241L-53 240Q-52 264 -18 277L-28 259L0 297Q27 280 39 253L38 270Q87 249 84 230Q133 222 161 122Z',
          wash(170, 284, root, buff, fur, root),
          ink,
          5,
        )
        d('M-73 212Q-34 235 12 217L56 216L44 235L67 229L17 267L21 252L-4 278L-19 248L-21 261Z', silk)
        rake(14, 240, -5, 275, 20, 5, '#c68a6937')
        rake(-36, 225, -24, 251, 24, 6, '#ce70544a')
        d(
          'M-164 99C-178 177 -89 231 0 223C95 230 163 178 166 103Q0 185 -164 99Z',
          wash(139, 228, root, buff, silk, fur),
          line,
          4,
        )
        rake(-42, 206, 81, 196, 16, 8, '#b7574038', 1.9)
        rake(-109, 181, -51, 208, 14, 8, silk)
      },
      1,
      1,
    )
    const m = 0.14 + open * 0.86
    at(
      0,
      107,
      () => {
        d(
          'M-157 -10C-168 97 -87 157 0 151C89 154 165 90 157 -10Z',
          wash(0, 150, shade, red, light),
          ink,
          7,
        )
        d(
          'M-144 -7C-148 92 -83 135 4 132C101 131 141 67 144 -7Z',
          wash(15, 129, '#280e23', '#601622', '#ad3e34'),
          edge,
          5,
        )
        d('M-86 102Q-63 69 0 81Q72 59 91 99Q18 154 -86 102Z', wash(65, 131, '#eb5755', '#ffa080'), ink, 3)
        pen('M0 81L3 92', '#b42c40', 4)
        if (open > 0.73)
          for (let i = -2; i <= 2; i++)
            at(
              i * 31,
              117 - i * i * 3,
              () =>
                d('M-15 6Q-21 -12 -11 -12L6 -12Q18 -12 15 6Z', wash(-12, 7, soft, '#ffcc9a'), line, 1.6),
              1,
              0.85 * min(1, (open - 0.73) / 0.19),
              -i * 9,
            )
        mirror(() => {
          d('M56 33L93 32Q92 78 69 89Q57 77 56 33Z', wash(-3, 44, buff, soft), ink, 3)
          d('M-1 25Q50 23 56 36L83 4L-2 -2Z', soft, line, 2)
        })
      },
      1,
      m,
    )
  }
  function pipes() {
    mirror((j) => {
      if (j < 0) g.globalAlpha *= min(1, (1 - side) * 2.1)
      at(
        0,
        0,
        () => {
          d(
            'M-10 99C40 39 134 156 211 106L199 104Q237 100 247 65L250 89Q269 78 265 51Q301 88 269 126L289 117Q271 163 228 170L240 174Q182 202 146 177L160 189Q95 176 36 138Q6 125 -7 134Z',
            wash(81, 188, fur, silk, buff, root),
            ink,
            5,
          )
          d(
            'M2 111C44 68 155 197 253 102Q227 145 178 144L197 152Q134 161 94 132L113 149Q43 108 2 111Z',
            silk,
          )
          for (let l = 0; l < 6; l++) {
            let a = l * 3
            pen(
              `M${57 + a * 2} ${107 + a}Q${145 + a} ${148 + a * 3.4} ${215 + a * 2} ${119 + a * 0.4}`,
              l % 2 ? silk : '#a3443c40',
              1.25 + l * 0.1,
            )
          }
          rake(77, 113, 158, 151, 27, 13, '#c5927520', 1.35)
          rake(206, 148, 248, 113, 18, 16, '#e0a18236', 1.45)
          if (v === 'C' || dark) {
            d(
              'M121 171Q212 189 255 129Q229 180 197 182L205 196Q185 190 168 188L183 209Q154 202 123 179Z',
              wash(148, 210, fur, buff, root),
              line,
              2,
            )
          }
          rake(48, 106, 124, 142, 17, 8, '#c0554930')
          rake(144, 165, 234, 150, 19, 10, '#ab4a3a39')
          rake(210, 130, 266, 98, 13, 9, silk)
          pen('M65 118Q99 144 130 146', fur, 3)
          rake(132, 147, 205, 153, 20, 13, '#b852412b')
          rake(174, 156, 255, 114, 19, 7, '#fffdecc7', 2.2)
          if (v === 'A') {
            d(
              'M126 174Q223 179 257 137L244 156L274 140Q235 190 190 184L197 195Q161 192 126 174Z',
              wash(150, 196, fur, buff, root),
              line,
              3,
            )
            pen('M165 181Q202 183 233 164', silk, 4)
          }
          if (jade || gold || bold) curl(208, 142, 1.03, -20, gilt)
        },
        j > 0 ? 1 + k * 0.11 + side * 2.05 : max(0.04, 1 - k * 0.11 - side * 0.84),
        1,
        shy ? -7 : 0,
      )
    })
  }
  function nose() {
    mirror(() => {
      at(52, 30, () => {
        d('M-26 5Q-13 -37 9 -28Q38 -30 24 10L10 20L-18 12Z', brass(-29, 24), ink, 4)
        gem(2, -14, 18, stone)
        d('M0 7Q64 46 73 88L48 82Q11 84 -20 37Z', wash(9, 83, leaf, stone, ink), ink, 4)
        oval(27, 43, 22, 16, brass(25, 64), ink, 3, 29)
        pen('M16 33Q29 30 36 42', shine, 3)
      })
    })
    d(
      'M-59 94Q-70 63 -41 50Q-7 36 0 44Q35 36 54 58Q70 77 53 95Q28 87 0 100Z',
      wash(45, 91, light, red, shade),
      ink,
      4,
    )
    mirror(() => {
      d('M21 83Q31 53 48 71Q56 77 44 91Q39 82 21 83Z', ink)
      pen('M32 62Q45 53 54 70', gilt, 4)
    })
    oval(0, 66, 31, 30, pool(-11, 48, 54, shine, gilt, '#d65521', ink), ink, 4)
    oval(-10, 52, 10, 6, shine, null, 0, -24)
  }
  function face() {
    const shift = -51 * k - 92 * side,
      near = 137 - 21 * side,
      ori = round ? 0.958 : bold ? 0.81 : 0.86
    // 远耳从颅后消失，近耳随转头向中线移。
    if (side < 0.85)
      at(
        -201 - 24 * k + 144 * side,
        -174 + 158 * side,
        () => ear(-1),
        -max(0.03, 1 - 0.35 * k - 0.69 * side),
        1,
        -18,
      )
    at(
      199 + 30 * k - 12 * side,
      -177 - 34 * side,
      () => ear(1),
      round ? 1.23 : 1,
      round ? 1.1 : 1,
      round ? 23 : 13,
    )
    d(
      'M-260 55C-340 -75 -221 -218 -132 -216Q-11 -249 112 -213C248 -212 330 -80 278 46Q305 164 212 191Q118 238 9 220C-144 222 -297 176 -260 55Z',
      pool(-75, -149, 397, light, red, shade, ink),
      ink,
      6,
    )
    if (side > 0.01)
      at(201, 14, () => {
        g.globalAlpha *= side
        d(
          'M-60 -154C59 -154 91 -46 73 55L83 45Q96 145 -26 182L1 162Q-53 180 -128 165Q-9 63 -60 -154Z',
          wash(-130, 172, red, light, shade),
          ink,
          4,
        )
        d(
          'M-17 -82Q16 -56 15 -2L30 -17Q61 39 30 82L50 74Q12 161 -75 129L-53 122Q-117 113 -115 59Q-38 -24 -17 -82Z',
          wash(-86, 131, buff, fur, root),
          line,
          4,
        )
        curl(-5, 48, 1.9, -50, red)
        rake(26, 36, 7, 89, 22, 9, '#b9684e46', -1.9)
      })
    // 沿头盔弧面走笔，先覆暗绸再勾缠枝金线。
    mirror((j) => {
      at(0, 0, () => {
        g.globalAlpha *= 1 - side
        d(
          'M155 -196Q237 -180 255 -97L247 -114Q225 -159 182 -153L206 -149Q175 -126 121 -161Q192 -149 184 -177Q182 -190 155 -196Z',
          wash(-196, -122, light, red, shade),
        )
        pen('M115 -173Q188 -121 213 -166', gilt, 3.5)
        curl(187, -174, 0.8, 58, gilt)
        for (let i = 0; i < 5; i++) ball(213 + i * 7, -149 + i * 7 + i * i, 3.1 - i * 0.27, shine)
        if (gold || v === 'C' || dark) {
          d('M119 -188Q154 -196 177 -228Q166 -191 183 -178Q139 -192 110 -164Z', brass(-227, -170), ink, 3)
          gem(159, -196, 11, stone)
        }
      })
    })
    at(shift * 0.46 - 52 * side, -209 + 4 * (1 - k), () => horn(), 1, 0.93, 32.5 * (1 - k) - 8 * k)
    mirror((j) => {
      at(
        0,
        0,
        () => {
          g.globalAlpha *= 1 - side * 0.67
          d(
            'M31 -196Q69 -163 90 -181Q125 -225 174 -181Q141 -192 131 -164C98 -126 58 -147 31 -196Z',
            brass(-196, -155),
            ink,
            2,
          )
          curl(127, -177, 1.1, 12, shine)
          pen('M43 -86Q67 -74 81 -109', gilt, 7)
          curl(52, -53, 0.88, -54, shine)
        },
        1 + j * 0.12 * k,
        1,
      )
      at(199 - 114 * side, 95, () => {
        g.globalAlpha *= 1 - side
        oval(0, 0, 75, 59, wash(-58, 58, red, light, shade), line, 4)
        oval(-4, 3, 55, 35, pool(0, -2, 51, '#ffb285', light, red))
        for (let i = -1; i <= 1; i++) pen(`M${i * 15} -3l-6 11`, '#ffe2b6', 4)
      })
    })
    // 颊侧逆毛与覆耳小扇。
    mirror((j) => {
      if (j < 0 && side > 0.02) g.globalAlpha *= max(0, 1 - side * 2)
      at(
        224 - (j > 0 ? 111 : 96) * side,
        66,
        () => {
          d(
            'M16 -31C48 -15 68 8 77 30L56 23Q79 43 74 70L57 63Q68 86 56 106L38 93Q30 135 -21 145L-7 129Q-52 161 -109 143L-145 106Q-31 104 -5 32Z',
            wash(-5, 145, shade, red, light, shade),
            ink,
            4,
          )
          d(
            'M-2 -1Q44 14 53 47L37 39Q55 70 37 90L37 71Q-4 126 -76 129L-20 42Z',
            wash(8, 132, buff, silk, fur, root),
            line,
            3,
          )
          rake(27, 66, -11, 105, 21, 9, '#9a403d38', -1.3)
          rake(23, 42, 48, 52, 11, 8, silk)
          curl(4, 55, 1.1, -14, shade)
          curl(4, 52, 1.03, -14, gilt)
        },
        1,
        1,
      )
    })
    if (side < 0.65)
      at(
        -270,
        -7,
        () => {
          g.globalAlpha *= max(0, 1 - 3 * side)
          pendant()
        },
        -(0.8 - 0.26 * k - 0.47 * side),
        1,
      )
    at(260 + 11 * k - 144 * side, 4, pendant, 1, 1, 8)
    at(shift, -10, () => {
      g.globalAlpha *= 1 - side
      mirror(() => {
        d('M1 41Q44 13 47 -16Q12 19 2 -6Z', shade)
        pen('M5 19Q28 9 33 -1', gilt, 3)
      })
    })
    if (gold || pale || v === 'C')
      at(
        shift * 0.95,
        -129,
        () => {
          mirror(() => {
            d(
              'M17 -49C85 -60 80 -97 138 -68L123 -66L151 -52L115 -57Q105 -22 38 -12Z',
              wash(-81, -17, shine, gilt, amber),
              ink,
              3,
            )
            curl(86, -50, 1.1, -16, red)
            pen('M34 -28Q65 -20 119 -65', shine, 3)
          })
        },
        1 - 0.6 * side,
        1,
      )
    at(shift * 0.98 - 71 * side, -126, mirrorPlate, 1 - 0.08 * k - 0.55 * side, 1, -7 * k)
    const noseX = shift * 1.12 - 104 * side
    at(noseX * 0.91 + 59 * side, 2, jaw, (round ? 0.74 : 0.88) - 0.025 * k - 0.16 * side, 1)
    if (side < 0.93)
      at(
        shift - 137 + 6 * k + 55 * side,
        0,
        () => {
          g.globalAlpha *= min(1, max(0, 4 - 5 * side))
          eye(-1)
        },
        -ori * max(0.01, 1 - 0.22 * k - 0.82 * side),
        ori * (1 - 0.09 * k - 0.23 * side),
        -6,
      )
    at(shift + near + 4 * k - 88 * side, 0, () => eye(1), ori * (1 + 0.04 * k + 0.02 * side), ori, 6)
    if (side > 0.02)
      at(-130, 92, () => {
        g.globalAlpha *= side
        d(
          'M-72 -26Q20 45 100 -9L90 4Q151 -2 173 -61Q175 26 117 57L130 59Q46 108 -55 33Z',
          wash(0, 80, fur, buff, root),
          ink,
          3,
        )
        rake(55, 56, 124, 48, 23, 13, silk, 1.7)
      })
    at(
      noseX,
      -22 * side,
      () => {
        pipes()
        at(55 * side, 0, nose, 1 + side * 1.17, 1)
      },
      1 - 0.113 * k - 0.599 * side,
      1,
    )
    // 金粟与软腮
    // 额头小火苗，两侧回云
    if (side < 0.9)
      at(shift, -42, () => {
        g.globalAlpha *= 1 - side
        d('M0 -11L8 -3Q9 10 0 18Q-9 10 -8 -3Z', brass(-10, 17), ink, 2)
        pen('M-2 1L0 9', shine, 2)
      })
    if (round && side < 0.8)
      mirror((j) => {
        at(179 - j * 38 * k, 95, () => {
          g.globalAlpha *= 1 - min(1, side * 1.3)
          oval(0, 0, shy ? 40 : 30, shy ? 17 : 13, shy ? '#ff5848d0' : '#ff796790')
          for (let i = -1; i <= 1; i++) oval(12 * i, 0, 2, 6, '#fff1bb', null, 0, 26)
        })
      })
    if (v === 'C' || dark || gold || jade)
      at(258 + 9 * k - 145 * side, 29, () => {
        // 独绘流苏：中间古钱与耳旁穗头分离。
        g.globalAlpha *= 1 - side
        at(
          2,
          15,
          () => {
            pen('M0 0Q24 36 8 50', ink, 7)
            pen('M0 0Q24 36 8 50', gilt, 4)
            gem(10, 50, 13, stone)
            for (let j = -3; j <= 3; j++)
              pen(`M10 61Q${13 + j * 3} 84 ${19 + j * 5} ${119 - abs(j) * 4}`, j % 2 ? shade : red, 4)
            pen('M5 68L17 68', shine, 4)
          },
          1,
          1,
          -9 + sin(t * 3) * 6,
        )
      })
    if (pale || pink)
      at(260 + 11 * k - 144 * side, 4, () => {
        at(
          0,
          0,
          () => {
            for (let h = -3; h <= 3; h++)
              pen(`M0 68Q${h * 3} 94 ${h * 6 + 16} ${157 - abs(h) * 6}`, h % 2 ? stone : leaf, 4)
            ball(0, 50, 7, shine, amber)
            gem(0, 70, 16, stone)
            ball(3, 88, 5, gilt)
          },
          1,
          1,
          Math.sin(t * 3) * 6 - 7,
        )
      })
    if (jade || pale)
      at(216, -157, () => {
        for (let i = -1; i <= 1; i++)
          at(
            0,
            0,
            () => {
              d('M0 8Q-11 -39 32 -81Q50 -14 0 8Z', wash(-82, 8, leaf, stone, shade), ink, 2)
              pen('M1 3Q23 -22 29 -69', gilt, 2.8)
            },
            0.76,
            0.9 - i * 0.11,
            i * 32,
          )
        gem(0, 0, 18, stone)
      })
    if (pink)
      at(224, -135, () => {
        plum(0, 0, 44, '#fff3d8')
        plum(31, 28, 23, '#ff95a2')
      })
  }
  g.save()
  g.lineJoin = 'round'
  g.lineCap = 'round'

  if (p.rearParts) {
    p.rearParts({ face, eye, nose, pipes, jaw, ear, pendant, mirrorPlate, horn })
    g.restore()
    return
  }
  const by = abs(p.yaw ?? 1)
  if (by > 2) {
    const a = Math.sign(p.yaw) * (4 - by)
    drawRear(g, a, (1 - a) / 2, p)
    g.restore()
    return
  }
  if ((p.yaw ?? 1) < 0) {
    g.translate(1000, 0)
    g.scale(-1, 1)
  }
  const info =
    typeof drawBody === 'function' ? drawBody(g, { ...p, yaw: by }) : { head: { x: 385, y: 390 } }
  const s = (round ? 1.012 : v === 'C' ? 0.98 : 1) * (1 - 0.06 * (p.lie || 0)),
    pitch = p.nod || 0
  at(
    info.head.x + pitch * 0.09 * u,
    info.head.y + pitch * 1.47 + (p.breath || 0) * 2,
    face,
    (y * (p.yaw < 0 ? -1 : 1) < 0 ? -1 : 1) * s,
    s * (1 - abs(pitch) * 0.0022),
    (p.tilt || 0) - pitch * 0.59 * u,
  )
  g.restore()
}
