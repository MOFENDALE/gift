// 案台、蒸食与篾扎灯。
module.exports = ({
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
}) => {
  const straw = '#fff3af',
    red = '#cc3122',
    brown = '#732630'
  function counter(v, h) {
    const u = -478,
      d = 418
    panel(u, v, h, 1847, d, '#462332', ink, 7)
    for (let a = u; a < v - 44; a += 124) {
      const b = Math.min(v, a + 124)
      panel(a, b, h + 54, 1846, d, pick(['#882f26', '#8a3d2b', '#7d3627']), ink, 5)
      panel(a + 16, b - 16, h + 65, 1813, d, '#642528', '#bd5a39', 4)
      for (let i = 0; i < 17; i++) {
        const z = rnd(h + 65, 1790),
          x = rnd(a + 10, b - 5)
        line(
          [pt(x, z, d), pt(x + rnd(-2, 2), Math.min(z + rnd(16, 145), 1825), d)],
          pick(['#ef803337', '#48142988']),
          rnd(1, 4),
        )
      }
    }
    wood(u, v, 1808, 1852, d)
    post(v - 72, h, 1868, 73, d)
    wood(u, v + 24, h, h + 54, d)
    poly([pt(u, h, 57), pt(v + 24, h, 57), pt(v + 24, h, d), pt(u, h, d)], '#ce7743', ink, 5)
    rail(u, v + 24, h, d, '#ffb760', 7)
    for (let i = 0; i < 36; i++) {
      const a = rnd(u, v),
        s = rnd(67, d)
      line(
        [pt(a, h, s), pt(Math.min(v, a + rnd(28, 108)), h, s)],
        pick(['#ffd77d99', '#7f302660']),
        rnd(1.5, 4),
      )
    }
  }
  function bun(x, y, s) {
    at(x, y, s, () => {
      art(
        'M-45 4 Q-48 -18 -25 -29 L-15 -38 -4 -34 5 -41 14 -35 28 -28 Q49 -19 47 6 Q45 26 6 29 Q-42 31 -45 4Z',
        radial(-9, -25, 60, '#ffffd3', '#fff0bf', '#f4bd6e', '#ba6a39'),
        '#893e29',
        3,
      )
      art(
        'M-20 -28 Q-35 -10 -32 -6 M-11 -31 Q-19 -23 -14 -16 M-2 -27 Q9 -22 6 -10 M7 -34 Q34 -17 29 -7',
        null,
        '#db9654',
        4,
      )
      art('M-13 -34 Q3 -24 15 -34 L3 -32Z', '#ffe18d', '#ffe18d', 4)
    })
  }
  function basket(x, y, s, n) {
    at(x, y, s, () => {
      oval(0, 0, 147, 32, '#22193192')
      for (let i = 1; i <= n; i++)
        at(0, -61 * i, 1, () => {
          art(
            'M-139 0 L-136 48 C-128 94 120 93 136 48 L139 0Z',
            linear(-136, 0, 136, 0, '#642930', '#be6430', '#f6ad4e', '#d3742d', '#79332a'),
            '#4a2330',
            6,
          )
          for (let j = 0; j < 9; j++) {
            const h = 5 + j * 5
            art(
              `M-135 ${h} C-109 ${h + 36} 108 ${h + 36} 135 ${h}`,
              null,
              pick(['#ffa84276', '#78322594', '#ffdf7199']),
              2,
            )
          }
          art('M-134 41 C-116 82 118 82 135 41', null, '#ffc86b', 5)
          for (let k of [-110, -36, 86]) {
            const z = 32 - 13 * Math.abs(k / 90)
            box(k, z, 10, 47, '#8b3e29')
            box(k + 1, z, 4, 43, '#ffcc72')
            line(
              [
                [k, z + 16],
                [k + 9, z + 10],
              ],
              '#6e2724',
              4,
            )
          }
          oval(0, 0, 139, 32, '#7f3727', '#fba94e', 6)
          if (i === n) {
            for (const [x, y] of [
              [-74, -14],
              [0, -22],
              [74, -18],
              [-98, 1],
              [-36, 6],
              [37, 4],
              [95, -3],
            ])
              bun(x, y, 0.79)
            art('M-139 -3 C-118 38 121 38 139 -3 L137 18 C92 54 -104 51 -137 16Z', '#ce6b27', '#87361f', 4)
            art('M-139 -3 C-118 38 121 38 139 -3', null, '#ffdb7a', 8)
          }
        })
    })
  }
  function vapor(x, y, s, drift = 0) {
    at(x, y, s, () => {
      for (let j = 0; j < 4; j++)
        at(-75 + j * 49, rnd(-34, 0), rnd(0.62, 1), () => {
          const t = pick([-1, 1]) * rnd(38, 74) + drift * 47
          const puff = `M0 0 C${-t} -62 ${t} -113 ${t * 0.34} -166 S${-t * 0.92} -253 ${t} -313 Q${-t * 0.8} -260 ${t} -172 C${t * 2} -116 ${-t * 0.65} -65 34 -5Z`
          art(puff, vert(-313, 0, '#e1eff922', '#ffecc049', '#fff8d9ac'))
          for (let z = 0; z < 6; z++) {
            const a = rnd(-38, 45),
              b = rnd(-120, -10),
              r = rnd(36, 95)
            oval(a, b, r, r, radial(a, b, r, '#fffbdf34', '#ffd9b100'))
          }
        })
    })
  }
  function carp(x, y, s) {
    at(
      x,
      y,
      s,
      () => {
        halo(0, 0, 336, 252, 0.55)
        line(
          [
            [-70, -70],
            [44, -256],
            [93, -61],
          ],
          '#8b3325',
          5,
        )
        line(
          [
            [44, -256],
            [67, -510],
          ],
          ink,
          6,
        )
        line(
          [
            [44, -256],
            [67, -510],
          ],
          '#c57635',
          3,
        )
        oval(44, -256, 8, 8, red, gold, 3)
        art('M-72 -68 Q-105 -143 -21 -126 Q41 -120 52 -72Z', red, brown, 6)
        for (let k = -69; k <= 16; k += 17)
          line(
            [
              [k, -116],
              [k + 18, -81],
            ],
            gold,
            3,
          )
        for (let z of [-1, 1]) {
          art(
            `M-127 0 C-177 ${z * 72} -237 ${z * 19} -289 ${z * 127} Q-246 ${z * 94} -212 ${z * 94} Q-159 ${z * 97} -131 ${z * 21}Z`,
            vert(0, z * 120, '#ffb92c', '#f63719', '#ac1832'),
            brown,
            6,
          )
          art(
            `M-132 ${z * 10} Q-209 ${z * 33} -282 ${z * 121} M-141 ${z * 19} Q-195 ${z * 107} -266 ${z * 109}`,
            null,
            '#ffd76b',
            5,
          )
        }
        art(
          'M-156 0 Q-118 -85 6 -91 Q107 -100 168 -17 Q196 -12 173 5 Q187 25 150 22 Q89 89 -9 79 Q-100 85 -156 0Z',
          radial(29, -8, 160, '#fffbb3', '#ffcd46', '#fa6825', '#d61d1b'),
          brown,
          7,
        )
        art('M-141 1 Q0 91 150 16 Q47 104 -70 65Z', '#ffde62')
        for (let k = -122; k <= 40; k += 34) {
          const h = 88 - Math.max(0, -k - 25) * 0.5
          art(`M${k} ${-h} Q${k + 54} 0 ${k} ${h - 16}`, null, '#952e27', 7)
          art(`M${k + 4} ${-h} Q${k + 58} 0 ${k + 4} ${h - 14}`, null, straw, 4)
        }
        for (let j = 0; j < 3; j++)
          for (let k = -103; k < 15; k += 35) {
            const h = -36 + j * 23
            art(`M${k + 4} ${h} Q${k + 35} ${h + 10} ${k + 9} ${h + 24}`, null, '#d34a25aa', 4)
          }
        art('M-154 -3 Q23 -54 70 -20 M-137 9 Q-34 66 55 43', null, '#ffed8d', 4)
        art(
          'M43 -85 Q123 0 52 69 Q117 55 154 20 Q184 22 171 6 Q193 -12 163 -18 Q111 -74 43 -85Z',
          radial(107, -14, 88, '#ffdb60', '#ff8f1b', '#e5331b'),
          '#b53121',
          5,
        )
        art('M45 -81 Q123 -2 57 67 M65 -72 Q121 -8 79 48 M-149 -5 Q-84 -112 60 -81', null, straw, 5)
        oval(117, -19, 32, 31, '#fbe47e', brown, 5)
        oval(120, -18, 23, 23, ink, '#e88033', 4)
        oval(128, -26, 8, 8, '#fffbd8')
        art('M141 3 Q158 14 172 5 M152 15 Q192 78 207 27', null, '#ac281d', 5)
        art('M153 16 Q188 79 206 29', null, straw, 2)
        art(
          'M44 25 Q-5 22 -39 64 Q-18 96 -64 122 Q14 122 44 25Z',
          vert(25, 120, '#f99c2e', '#f5341d', '#a41c34'),
          brown,
          6,
        )
        art('M39 29 Q4 58 -54 119 M36 30 Q-16 46 -33 70', null, gold, 4)
        oval(-146, 1, 17, 19, red, brown, 4)
        box(-149, -15, 7, 31, gold)
        line(
          [
            [21, 77],
            [20, 124],
          ],
          gold,
          5,
        )
        oval(20, 104, 11, 12, '#ba2320', gold, 3)
        for (let k = -6; k <= 6; k++)
          line(
            [
              [19 + k, 121],
              [21 + k * 2, rnd(165, 177)],
            ],
            pick([red, '#fb4f25', '#ff9d22']),
            3,
          )
        box(10, 116, 19, 7, gold)
      },
      -0.095,
    )
  }
  function cover(lid) {
    // 把手和盖子同一支点，指头扣在环上，翻起露出笼里。
    at(
      56 + 22 * lid,
      1356 - 105 * lid,
      1,
      () => {
        art(
          'M-125 -19 L-124 5 C-75 40 91 31 124 5 L125 -19Z',
          linear(-110, 0, 110, 0, '#693228', '#efaa50', '#ab5127'),
          ink,
          5,
        )
        oval(0, -18, 125, 27, '#f6b452', '#773025', 5)
        oval(0, -18, 112, 19, '#bc6131', '#ffe38a', 4)
        for (let i = -102; i < 110; i += 9) {
          const w = 17 * Math.sqrt(1 - (i / 111) ** 2)
          line(
            [
              [i - 3, -18 - w],
              [i + 3, -18 + w],
            ],
            i % 2 ? '#f6bb62' : '#cb803a',
            4,
          )
        }
        art('M-127 -4 C-66 24 95 25 124 -5 M-99 -22 Q-10 -50 106 -22', null, '#ffe797', 4)
        art('M-38 -18 Q-27 -86 36 -18', null, '#6f3024', 16)
        art('M-38 -18 Q-27 -86 36 -18', null, '#ffd481', 8)
        art('M77 -18 L67 -48 Q37 -62 14 -50 L13 -29Z', '#f8c887', '#733142', 4)
        art('M57 -31 L53 -52 M64 -30 L61 -45', null, '#d79356', 4)
        art(
          'M45 -40 Q17 -78 -9 -73 Q-52 -67 -43 -48 L-34 -38 Q-32 -26 -10 -35 L13 -42 24 -29Z',
          '#ffce8c',
          '#672e32',
          5,
        )
        for (let i = -30; i < 5; i += 11) art(`M${i} -55 L${i + 5} -38`, null, '#bf6c47', 3)
        art('M-31 -61 Q-18 -68 -4 -65', null, '#fff2b2', 4)
      },
      -0.17 - 0.41 * lid,
    )
  }
  function buns({ lid, steam, drift }, quiet = false) {
    counter(256, 1563)
    basket(60, 1592, 0.96, 3)
    basket(389, 1555, 0.94, 1)
    if (quiet) {
      vapor(120, 1404, 0.8, drift)
      vapor(360, 1478, 0.65, -drift)
      return
    }
    bun(438, 1405, 0.91)
    at(21, -3, 1, () => {
      art(
        'M378 1424 Q366 1416 371 1404 Q375 1398 393 1416 M432 1426 Q452 1412 457 1417 Q464 1425 439 1435',
        '#ffcf8a',
        '#81332d',
        4,
      )
    })
    cover(lid)
    vapor(120 + steam * 7, 1404, 0.69 + 0.34 * steam, drift)
    vapor(360, 1478, 0.55 + 0.17 * steam, -drift)
  }
  function workshop() {
    counter(364, 1596)
    for (let i = 0; i < 4; i++) {
      const x = 104 + i * 27,
        y = 1629 - i * 14
      poly(
        [
          [x, y],
          [x + 123, y - 20],
          [x + 269, y - 23],
          [x + 163, y - 2],
        ],
        pick(['#d52727', '#f9642c', '#f2c877']),
        brown,
        4,
      )
    }
    for (let i = 0; i < 28; i++)
      line(
        [
          [525 + rnd(-25, 32), 1581],
          [535 + rnd(-76, 94), rnd(1349, 1507)],
        ],
        pick(['#af5c28', '#ffbf5e', '#d59649']),
        4,
      )
    art(
      'M472 1504 L490 1571 Q532 1586 566 1560 L581 1498Z',
      linear(472, 0, 581, 0, '#362033', '#c4632e', '#68302b'),
      ink,
      5,
    )
    oval(527, 1501, 56, 10, '#ba542b', '#ecaa66', 5)
    for (let h of [1518, 1548])
      line(
        [
          [485, h],
          [532, h + 7],
          [569, h - 3],
        ],
        '#ffb251',
        4,
      )
    // 未糊绢纸的灯胎留在案角。
    at(30, 1515, 0.88, () => {
      for (let k = -4; k <= 4; k++) {
        const a = k * 9,
          d = a * 4.26
        art(`M${a} -106 C${d} -68 ${d} 61 ${a} 103`, null, '#6d2b22', 10)
        art(`M${a} -106 C${d} -68 ${d} 61 ${a} 103`, null, '#f8be61', 5)
      }
      for (let y of [-53, 0, 58]) oval(0, y, 123 - y * y * 0.006, 12, null, '#ffc76e', 4)
      for (let z of [-1, 1]) {
        box(-45, 104 * z - 10, 90, 20, '#8a3427', ink, 4)
        box(-42, z * 104 - 6, 84, 6, gold)
      }
    })
    oval(348, 1582, 72, 10, '#281a3096')
    line(
      [
        [262, 1598],
        [402, 1562],
      ],
      '#63262a',
      9,
    )
    line(
      [
        [269, 1596],
        [400, 1562],
      ],
      '#e69843',
      4,
    )
    art('M278 1594 Q258 1583 238 1604 Q271 1609 278 1594Z', ink)
    oval(441, 1550, 35, 14, '#342032', ink, 5)
    oval(441, 1546, 29, 8, '#11132a', '#a47569', 3)
    carp(332, 1354, 0.95)
    halo(293, 1384, 284, 191, 0.32)
  }
  return { buns, workshop }
}
