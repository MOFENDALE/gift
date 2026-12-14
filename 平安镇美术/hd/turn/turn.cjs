// 离线原画。沿用 B 稿绘图单位；头顶 4、眼轴 102、下巴 166、鞋底 581。
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas')
const sharp = require('sharp')
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const { study } = require('../family/draw.cjs')
for (const font of ['Noto Serif SC', 'Microsoft YaHei']) assert(GlobalFonts.has(font), `缺少字体：${font}`)
const poses = [
  [0, '正面'],
  [45, '右前'],
  [90, '朝右'],
  [135, '右后'],
  [180, '背面'],
  [-90, '朝左'],
]
const W = 332,
  H = 630,
  top = 31,
  scale = 3
function figure(angle) {
  const tile = createCanvas(W * scale, H * scale)
  const ctx = tile.getContext('2d')
  ctx.scale(scale, scale)
  ctx.translate(W / 2, top)
  study(
    ctx,
    ({
      c,
      at,
      p,
      l,
      dot,
      grad,
      wash,
      clip,
      plum,
      bead,
      twig,
      frog,
      collar,
      jacket,
      childHead,
      ink,
      hair,
      gold,
      sun,
      ice,
    }) => {
      const side = Math.abs(angle) === 90,
        left = angle < 0,
        back = angle >= 135
      const warm = '#ffc36a',
        umber = '#682635',
        lip = '#c34d3c'
      const shine = left ? ice : warm,
        rim = left ? warm : ice
      function flip(sign, fn) {
        c.save()
        c.scale(sign, 1)
        fn()
        c.restore()
      }
      function knot(x, y, rot, size) {
        at(x, y, rot, size, () => {
          p(
            grad(-15, -42, 25, 42, '#634259', '#33253e', '#151325'),
            'M-50 16C-64-27-12-62 27-41C63-23 60 22 26 39Q-17 61-50 16Z',
            ink,
            4,
          )
          p(
            '#1d182d',
            'M-47 9Q-44-22-13-39Q-36-18-28 16Q-19-33 21-40Q-10-28-8 20Q10-24 47-16Q22-10 15 25L46 7Q33 41-5 43Z',
          )
          p(
            '#755774',
            'M-50-4L-37-24L-37-18L-18-35L-24-24L-7-35L8-40L-4-31L4-32L-15-15L-13-23L-27-10L-26-17L-39-6L-38-11Z',
          )
          l('#a68aa1', 1.6, 'M-48 3Q-44-28-11-39M-19-13Q-9-35 18-38')
          l('#955d58', 2, 'M-3-13Q13-38 36-27M9-8Q26-24 45-18')
          l(ice, 3, 'M-52 4Q-54-19-30-35L-19-40')
          l(warm, 3, 'M12-44Q44-39 51-10')
          const band = 'M-47 20Q-3 0 45 19'
          l('#63233a', 8, band)
          l(gold, 4, band)
          l(sun, 1.4, 'M3 10Q27 10 41 16')
        })
      }
      function ribbons(x, y, rot) {
        at(x, y, rot, 1, () => {
          p('#b82636', 'M2 1C-29-19-45 20-72 2L-68 18L-78 22C-49 38-22-4 2 11Z', ink, 2.5)
          p('#ff6937', 'M-2 4C-36-6-45 31-69 13Q-55 18-38 6Q-14-7-2 4')
          p('#ee412b', 'M-4 2Q-30 27-64 36L-50 41L-53 51Q-17 35 5 10Z', ink, 2.4)
          l('#ffa546', 2, 'M-47 38Q-23 28-8 14')
        })
      }
      function spray(x, y, dir, tilt) {
        at(x, y, 0, 1, () =>
          flip(dir, () => {
            const tip = angle === 135 ? 24 : 42
            l('#ba2836', 6, `M-10 8Q7-24 ${tip}-32`)
            l(gold, 2.1, `M-14 9Q9-27 ${tip - 1}-35`)
            plum(0, 0, 1.22, 8)
            plum(20, -16, 0.62, -10, false)
            plum(-18, 13, 0.61, 31, false)
            at(-16, 17, tilt, 0.88, () => {
              l('#81263b', 3, 'M0 0V18')
              l(gold, 1, 'M0 0V16')
              bead(0, 9, 0.74)
              p('#b62036', 'M-4 19L5 19Q2 43 6 57L0 54L-1 59L-6 55L-10 57Q-4 40-4 19Z', '#581a31', 1.4)
              l('#ff6437', 1.8, 'M-1 24Q-2 45-4 54M3 25Q1 42 3 48')
              l(sun, 1.7, 'M-5 19H5M-5 22H5')
            })
          }),
        )
      }
      function ear(x, y, dir, rear = false) {
        at(x, y, -9 * dir, 1, () =>
          flip(dir, () => {
            if (rear) {
              p('#e78654', 'M9-13C-14-23-19 6-4 16Q2 20 7 15L11 5Z', umber, 2.3)
              l('#ffd58b', 2.4, 'M-8 4Q-12-10 3-12')
              l('#ba4a3d', 2, 'M-4 4Q-6-5 4-6')
            } else {
              p('#f59f63', 'M10-2C4-17-12-19-15-7C-19 6-7 20 2 18Q10 17 10 10', umber, 2.3)
              p('#b94a42', 'M-11-1Q-11-12-2-8Q5-5 5 4L1 9Q-6 12-6 4L-1 1Q-4-6-11-1')
              l('#ffdc95', 2.3, 'M-13-1Q-13-11-7-12M-3 15Q3 18 7 12')
            }
            bead(angle === 180 ? -5 : 2, 16, 0.48)
          }),
        )
      }
      // 侧眼的睑裂、眼球、眉弓各另起笔；圆眼的反光仍朝画右。
      function eye(x, y, dir, profile) {
        at(x, y, 0, 1, () =>
          flip(dir, () => {
            const shape = profile
              ? 'M-16-3Q-6-15 6-12Q14-8 13 6Q7 14-3 13Q-11 11-16-3Z'
              : 'M-21-4Q-6-19 12-12Q20-8 20 2Q17 13 3 14Q-13 16-21-4Z'
            p('#fff5d9', shape)
            clip(shape, () => {
              const r = profile ? 9.3 : 13.4,
                u = profile ? 4 : 1.6,
                light = (left ? -1 : 1) * dir
              dot(u, 0, r, 16.8, '#37172c')
              dot(u, 1, r - 2, 14.1, grad(0, -6, 0, 14, '#35182a', '#903b24', '#ff9933'))
              dot(u, -2, r * 0.59, 11.4, '#26172a')
              p('#782c384a', 'M-21 4Q-2-7 21-3V-19H-21Z')
              dot(u + light * r * 0.34, -5.3, profile ? 2.9 : 3.8, profile ? 3 : 3.6, '#fffced')
              dot(u - light * 4, -1.3, 1.9, 1.9, '#f0ebff')
              dot(u + light * 2, 8, 1.5, 1.3, '#fff3ab')
              l('#ffcb53', 1.1, profile ? 'M2 10Q7 13 10 8' : 'M-5 9Q4 15 10 7')
            })
            if (profile) {
              p('#321628', 'M-23-8Q-17-6-13-10Q-3-18 7-13Q14-9 14 0Q11-10 4-10Q-6-11-13-1L-12 6L-17-3Q-21-4-23-8')
              l('#4b1d31', 2, 'M-15-5L-22-4M-14-8L-18-12')
              l('#b85c41', 1.6, 'M-6 12Q1 15 6 12M-12-14Q0-21 7-16')
              p('#4b2032', 'M-12-19Q0-32 12-22Q15-19 10-20Q4-23-12-19')
            } else {
              p('#321628', 'M-28-9Q-23-5-17-9Q-4-19 10-15Q20-12 21 1Q17-10 8-11Q-8-12-17-2L-17 6L-21-2Q-26-4-28-9')
              l('#4c1e2d', 2, 'M-21-5L-27-4M-19-8L-23-12')
              l('#ba583c', 1.6, 'M-12 12Q-6 15 0 14M13 12L18 8M-13-15Q-4-21 7-19')
              p('#4b2032', 'M-17-19Q-4-31 14-21Q17-19 12-19Q-3-23-17-19')
            }
          }),
        )
      }
      function frontHead() {
        ribbons(-66, 20, -8)
        knot(-72, 26, -26, 0.8)
        knot(72, 26, 26, 0.8)
        p(hair, 'M-79 130C-114 42-55 2 0 4C74 3 105 68 78 132Q60 171 0 170Q-57 172-79 130Z', ink, 4)
        const face = 'M-73 102Q-76 28 0 28Q77 28 73 103C84 145 38 165 0 166C-37 165-84 146-73 102Z'
        p(grad(-51, 144, 40, 65, '#d75443', '#ffa35d', '#ffda95', '#fff1bc'), face, umber, 3)
        clip(face, () => {
          p('#ffdfa2', 'M-54 63L68 63L73 117Q68 148 26 159C-13 171-63 145-62 115Z')
          p('#fff1bc', 'M51 77L75 85L73 121L66 114L59 116L64 101Z')
          p('#ce594556', 'M-72 102L-58 81L-39 84L-40 80L-5 82L-7 77L28 80L30 75L69 84L70 41L-70 40Z')
          l('#fff4c1', 3, 'M72 105Q80 139 40 155')
        })
        for (const dir of [1, -1]) {
          wash(-50 * dir, 127, 26, 19, '#ff6151dc')
          eye(-32 * dir, 103, dir, false)
          flip(dir, () => l(lip, 1.45, 'M-56 129L-52 125M-50 130L-46 126M-44 129L-41 126'))
          ear(-74 * dir, 119, dir)
        }
        p('#d25a3e', 'M-5 120Q0 118 5 120Q2 124-5 120')
        dot(1, 117, 3, 1.5, '#fff2bd')
        p('#86212e', 'M-19 133Q-2 138 19 133Q16 153 0 153Q-14 153-19 133Z', umber, 1.7)
        p('#ff7b62', 'M-12 146Q0 137 13 146Q1 157-12 146')
        p('#fff9d7', 'M-16 135Q0 139 17 135L14 139Q0 143-14 139Z')
        l('#fff2bf', 2, 'M-4 157L4 157')
        p(
          grad(-34, 9, 11, 117, '#442e47', '#221d30', '#131426'),
          'M-73 111C-96 87-91 44-59 23Q-13-13 45 15Q93 41 81 96L70 114L64 75L49 74L41 62L42 74L19 76L11 54L13 76L-11 76L-18 62L-18 76L-43 75L-52 67L-54 75L-64 74Z',
          ink,
          3,
        )
        p(
          '#49334b',
          'M-80 75Q-74 34-26 16Q-59 34-58 59Q-34 21-8 18Q-30 39-32 60L-43 52L-50 65L-50 48L-70 69L-64 49ZM-15 48Q-12 17 6 14Q45 12 66 45L52 36L63 56L47 43L37 37L39 49L23 31L25 51L14 42L14 60L2 43L-3 50L-5 37Z',
        )
        p('#745676', 'M-69 47L-42 26L-47 34L-31 24L-36 33L-21 24L-31 40L-47 48L-47 43L-61 55L-60 48Z')
        p('#965e53', 'M6 23L29 24L51 43L39 36L40 43L28 34L27 39L17 29L19 38L9 33L-1 36Z')
        l(
          '#654253',
          1.6,
          'M-67 76Q-57 35-13 16M-41 68Q-35 37-6 24M-15 70L-10 41M6 65L3 40M32 65L18 29M62 69Q52 41 29 30',
        )
        l(ice, 3.2, 'M-86 96Q-92 52-56 25')
        l(warm, 3, 'M10 5Q74 12 84 73')
        l(sun, 1.5, 'M40 14Q66 25 76 51')
        for (const dir of [1, -1])
          flip(dir, () => {
            p(hair, 'M-72 75Q-81 120-60 136Q-67 109-58 71L-66 63')
            l(hair, 1.6, 'M-70 109Q-69 135-53 141M-80 136Q-71 155-46 158')
          })
        spray(-76, 58, 1, 10)
        plum(84, 52, 0.84, 30)
      }
      function profileHead() {
        if (left) ribbons(-59, 17, -5)

        p(hair, 'M-63 143C-120 74-72 1-3 4Q78 0 81 86Q76 144 38 161L-15 171Q-43 168-63 143Z', ink, 4)
        const cheek =
          'M-13 104L18 46L65 53Q84 70 81 98Q80 107 89 115Q95 120 85 123L84 129Q86 134 83 136Q82 141 79 142C78 157 65 168 48 166Q15 160-11 132Z'
        p(grad(-7, 147, 76, 77, '#d25843', '#f3965b', '#ffd18a', '#ffebb8'), cheek, umber, 3)
        clip(cheek, () => {
          p('#ffdfa1', 'M6 73Q50 54 84 75L95 121L86 148Q66 178 22 144L14 122Z')
          p('#fff0b9', 'M63 75L80 94L95 119L85 121L74 114L68 116L74 99Z')
          p('#c8574459', 'M8 106L20 82L35 85L38 80L57 83L59 78L82 82L75 49L14 58Z')
          wash(37, 128, 32, 21, '#ff6453df')
          l(left ? '#ffd893' : '#fff5be', 2.5, 'M81 100L83 109L90 117M79 144Q76 159 61 163')
        })
        eye(55, 102, 1, true)
        l(lip, 1.6, 'M28 129L32 125M34 130L38 126M40 129L43 126')
        p('#c85b3b', 'M76 121Q79 120 83 122Q80 124 76 121')
        dot(82, 118, 2.4, 1.5, '#fff7c6')
        p('#861f2f', 'M54 132Q62 135 81 131C80 146 67 155 54 132Z', umber, 1.6)
        p('#ff8061', 'M63 141Q70 136 76 141Q70 149 63 141')
        p('#fffae0', 'M57 133Q68 135 80 132L79 135Q72 138 60 136')
        l('#fff2ba', 1.8, 'M67 149L73 148')
        p(
          grad(-67, 17, 11, 130, '#402e49', '#211a2d', '#141426'),
          'M-55 149C-103 110-94 23-26 8Q32-8 66 31Q85 51 88 82L77 72L67 73L56 51L59 73L40 76L30 61L31 77L17 76Q8 92 12 113L-7 117L-2 141Q9 156 32 160Q-16 184-55 149Z',
          ink,
          3,
        )
        p(
          '#49354f',
          'M-80 91Q-81 37-36 22Q-66 42-59 83L-52 68L-52 87L-44 76L-36 108L-31 97Q-31 71-11 35Q-42 66-66 51L-71 74ZM-6 48Q16 11 33 21Q59 24 74 55L59 42L62 54L45 36L46 50L33 39L30 56L19 38L9 53L12 42Z',
        )
        p('#925c52', 'M27 23L44 27L60 44L48 37L50 43L37 34L36 39L26 30L27 37L16 32L7 36Z')
        l(
          '#624055',
          1.6,
          'M-67 110Q-64 74-40 48M-48 135Q-51 85-26 59M-31 119Q-29 83-8 60M6 94Q10 51 22 33M22 69L26 43M50 69L36 37M-51 145Q-21 168 11 162',
        )
        l(rim, 3.3, 'M-87 91Q-88 52-58 26M-80 115L-72 130L-62 140')
        l(shine, 3.1, 'M10 5Q67 11 85 69M68 70L76 69L85 77')
        l(left ? '#bfdded' : sun, 1.5, 'M40 14Q68 31 75 53')
        ear(-3, 119, 1)
        p(hair, 'M9 74Q0 118 23 136Q12 111 26 70Z')
        l(hair, 1.6, 'M11 105Q9 130 29 140M-10 137Q5 158 32 154M-80 114Q-70 160-29 165')
        if (!left) ribbons(-42, 23, -6)
        flip(left ? -1 : 1, () => knot(left ? 30 : -30, 26, left ? 22 : -22, 0.8))
        if (left) {
          l(gold, 2, 'M-50 53Q-32 28-6 29')
          plum(-31, 49, 0.86, 26)
        } else spray(-31, 60, 1, 12)
      }
      function backHead(quarter) {
        // 两束发从颈后收往髻根，头转开后分缝向画左让，右侧只剩一窄条颊光。
        knot(quarter ? -66 : -72, quarter ? 35 : 26, -26, quarter ? 0.72 : 0.8)
        if (quarter) plum(-85, 46, 0.81, 33)
        else {
          ribbons(72, 24, -137)
          knot(72, 26, 26, 0.8)
        }
        if (quarter) {
          p(
            grad(38, 143, 85, 90, '#cb4e38', '#f49155', '#ffe298'),
            'M35 104L81 72Q83 102 86 119Q89 140 61 154L36 157Z',
            umber,
            3,
          )
          p('#ffdc92', 'M69 89L80 93L84 121Q85 139 61 149Q69 137 64 122Q61 105 69 89Z')
          wash(74, 129, 12, 13, '#fa6150b3')
          l('#fff4bd', 2.8, 'M84 113Q90 136 70 144')
        } else for (const dir of [1, -1]) flip(dir, () => ear(-77, 119, 1, true))
        const cap = quarter
          ? 'M-87 91C-89 31-45 3 0 4C40 1 90 28 85 91Q81 85 79 77Q68 87 62 103Q57 119 52 144Q26 177-24 165Q-84 153-87 91Z'
          : 'M-84 90C-91 41-49 4 0 4C58 4 92 46 84 91Q80 157 23 165L10 167L4 164L-5 168Q-75 165-84 90Z'
        p(grad(-44, 5, 0, 157, '#49314b', '#241e32', '#1a1729', '#161426'), cap, ink, 4)
        clip(cap, () => {
          // 头发按发流分成大色面与少量反光，给后脑和颈窝各自的体积。
          if (quarter) {
            p(
              '#453149',
              'M-90 65Q-79 19-13 7Q-50 18-57 50L-50 41L-54 64L-45 52L-43 76L-35 69L-32 87Q-25 61 23 30Q-7 65-11 93L-5 84L-4 98L5 78L7 83L19 67L18 89L32 64L31 90Q33 72 61 45Q76 59 69 99L63 78L56 94L58 74L48 94L50 81L42 91L46 82L22 108L26 96L11 109L12 94L-9 115L-11 108L-22 122L-24 110L-36 121L-40 105L-45 117L-55 94L-57 105L-65 85L-64 98L-76 74L-79 83Z',
            )
            p(
              '#765677',
              'M-82 67L-72 41L-72 55L-60 36L-62 49L-55 45L-62 65L-69 60L-76 75L-74 65ZM-29 89L-12 64L-14 76L-4 68L-9 84L-15 98L-20 91L-28 99Z',
            )
            l('#754e5a', 1.35, 'M-21 7Q-38 13-44 43L-47 55M-46 66L-50 82L-47 98Q-49 121-31 156')
            l(
              '#624052',
              1.6,
              'M-64 36Q-62 90-50 110M-76 41Q-76 107-39 148M-15 24Q-43 53-43 104M5 30Q-28 59-32 95M9 41Q-38 100-25 137M26 53Q-7 102-14 144M38 56Q33 117-2 154M55 49Q43 136 10 156M65 47Q68 71 73 92M-73 126Q-56 153-39 155',
            )
            l('#9b6158', 2, 'M65 41Q80 60 83 87M48 50Q45 88 29 109')
          } else {
            for (const dir of [1, -1])
              flip(dir, () => {
                p(
                  '#49354e',
                  'M-84 55Q-68 17-12 7Q-21 15-50 22Q-24 22-3 12L-4 45Q-17 59-46 52L-34 58L-69 57L-56 68L-80 65ZM-81 80Q-33 94-9 65L-14 81L-4 72L-2 100L-12 110L-11 103L-25 115L-23 104L-42 110L-37 102L-58 106L-53 100L-67 98L-64 96Z',
                )
                p(
                  dir === 1 ? '#7c5b7d' : '#8a585c',
                  'M-61 34L-41 29L-45 34L-22 27L-25 33L-11 26L-15 38L-28 45L-26 41L-50 45L-45 40L-66 45ZM-73 86L-54 91L-57 86L-35 92L-40 88L-22 87L-36 96L-56 94L-51 99Z',
                )
                l(
                  '#624357',
                  1.55,
                  'M-4 15Q-25 31-54 27M-4 37Q-22 52-58 47M-4 52Q-38 79-67 56M-3 79Q-38 109-76 66M-6 105Q-51 116-75 76M-6 124Q-57 126-75 89M-4 142Q-41 146-69 113M-12 156Q-41 154-61 138',
                )
                p(
                  '#2d213b',
                  'M-2 62Q-45 99-79 51Q-62 83-32 81L-42 87L-29 83Q-8 77-2 62M-5 121Q-58 129-78 88Q-67 125-30 128L-35 131Q-14 130-5 121',
                )
                p(
                  '#493047',
                  'M-70 103Q-50 139-11 134L-17 138L-11 138Q-54 138-70 103M-69 119Q-45 153-9 147Q-30 155-53 138Z',
                )
                l('#20192c', 2.4, 'M-10 113Q-47 118-72 84M-8 153Q-43 158-71 115')
                l(
                  dir === 1 ? '#8e708c' : '#a66c5c',
                  1.2,
                  'M-4 50Q-25 64-47 60M-47 110Q-64 101-71 83M-51 131Q-39 140-19 143',
                )
              })
            p('#774552', 'M1 6L-1 26L2 21L0 52L2 47L1 69L-2 56L-1 26L-4 30Z')
            l('#604054', 1.2, 'M-1 78L1 102L-1 115M2 123L0 133L1 147L-2 159')
            l('#1b1729', 2.6, 'M-10 119L1 112L12 117M-9 147L1 141L11 147')
          }
        })
        l(
          ice,
          3.1,
          quarter ? 'M-85 94Q-90 43-57 22M-79 118L-72 132L-64 139' : 'M-83 101Q-88 55-68 38M-77 117L-67 133',
        )
        l(warm, 3, quarter ? 'M14 5Q75 12 85 74L79 69' : 'M4 5Q58 7 78 51M82 91L79 109L71 126')
        l(
          hair,
          1.6,
          quarter
            ? 'M-79 111Q-73 157-28 166M-23 161Q6 181 39 153'
            : 'M-76 114Q-69 153-34 161M75 120Q65 155 32 163M-19 161Q0 175 23 161',
        )
        if (quarter) {
          ear(54, 119, 1, true)
          p(
            grad(62, 94, 68, 134, hair, '#2f2033', '#673748'),
            'M61 75C58 94 54 124 73 134C63 120 63 103 76 79Z',
          )
          p('#6b3a45ab', 'M71 82Q63 101 69 114Q61 106 71 82M64 114Q68 129 79 132Q66 131 64 114')
          ribbons(31, 36, 4)
          knot(33, 26, 14, 0.8)
          spray(39, 61, 1, 13)
        } else {
          plum(-84, 52, 0.84, 30)
          spray(76, 58, -1, 10)
        }
      }
      function boot(kind, dir, lit) {
        const red = lit ? '#df3929' : '#b82631',
          base = lit ? '#a42632' : '#801c31'
        const highlight = lit ? '#ff7636' : '#ea4d31'
        flip(dir, () => {
          let shape, trim
          if (kind === 180) {
            shape = 'M-34-46Q-2-39 32-47L40-23Q44-6 33-1L-28-1Q-40-3-35-23Z'
            trim = 'M-38-13Q2-7 43-13'
          } else if (kind === 0) {
            shape = 'M-33-39L-4-53L32-43L39-33Q56-9 34-1L-25-1Q-42-3-36-24Z'
            trim = 'M-39-15Q2-6 48-16'
          } else if (kind === 135) {
            shape = 'M-37-46Q-13-40 17-50L40-38Q62-39 70-28Q84-11 27-1L-30-1Q-42-4-37-46Z'
            trim = 'M-40-12L17-11Q66-19 74-29'
          } else if (kind === 45) {
            shape = 'M-37-43L5-53L33-37Q50-37 65-30Q85-16 62-5Q54-1 32-1L-31-1Q-43-3-37-43Z'
            trim = 'M-40-11L31-10Q68-10 74-22'
          } else {
            shape = 'M-37-42L22-50L37-35Q49-28 69-31Q86-32 89-18Q92-4 63-1L-35-1Q-46-4-37-42Z'
            trim = 'M-40-11L35-10Q80-10 90-19'
          }
          p('#1b172b', shape, ink, 3.2)
          clip(shape, () => {
            p(base, trim + 'V-63H-45Z')
            if (kind === 180 || kind === 135) {
              const x = kind === 180 ? 0 : -10
              p(red, 'M-33-43Q-6-33 21-44L23-25L17-22L12-26Q-7-15-29-23Z')
              l('#d67a39', 3, 'M-34-34Q-6-23 25-34L44-27')
              l('#781a2b', 4, `M${x}-42v30`)
              l('#ef6844', 1.7, `M${x + 2}-42v29`)
              if (kind === 135) {
                p(highlight, 'M27-46L61-40L66-31L51-33L40-28Z')
                plum(42, -32, 0.37, 23, false)
              }
            } else if (kind === 0) {
              p(red, 'M-33-39L-4-51L33-43L29-29L2-22L-29-29ZM-30-23Q4-33 39-25L43-16Q-4-9-30-19Z')
              p(highlight, 'M-19-22Q6-31 33-24L25-19L19-22L5-18Z')
              l('#e79444', 2.8, 'M-33-34L5-28L35-38')
              plum(5, -32, 0.47, 15, false)
            } else {
              p(red, 'M-33-36L4-43L21-29L37-23L2-29L-31-21M26-30Q69-40 82-24Q73-19 49-18Z')
              p(highlight, 'M39-30Q70-39 79-23L63-24L65-27Z')
              l('#d58740', 3, kind === 90 ? 'M-36-32Q-11-25 9-36L36-23' : 'M-38-32Q-10-24 9-32L30-26L43-30')
              plum(kind === 90 ? 32 : 24, kind === 90 ? -26 : -30, 0.43, 12, false)
            }
            l('#c58142', 3, trim)
            l(
              '#ffe4a4',
              2,
              kind === 0 || kind === 180
                ? 'M6-10Q29-10 43-14'
                : kind === 135
                  ? 'M24-12Q63-20 69-26'
                  : 'M32-10Q68-10 79-18',
            )
            l(lit ? '#ffab53' : ice, 2.4, kind === 0 ? 'M-33-28L-35-21' : 'M-36-35L-37-17')
            if (kind === 90 || kind === 45)
              l('#ffdc8d', 2.6, kind === 90 ? 'M61-30Q83-33 87-20' : 'M45-34Q64-34 70-24')
          })
        })
      }
      function leg(x, y, dir, kind, lit) {
        at(x, y, 0, 1, () => {
          const pants =
            'M-51-213L43-213Q47-157 38-144L44-140Q47-114 37-96Q43-89 37-53L-37-53Q-43-86-37-98Q-45-119-41-140Z'
          p(lit ? '#452b43' : '#352039', pants, ink, 4)
          clip(pants, () => {
            p(
              lit ? '#6c394e' : '#583047',
              'M-36-184Q-9-175 20-187L31-138L15-128L31-116L27-90L16-82L32-69L-14-55L-27-86L-12-77L-26-97L-12-100L-33-120L-24-124Z',
            )
            p(
              lit ? '#924c52' : '#734058',
              back
                ? 'M7-181L41-187L36-134L8-122L34-122L15-106L31-97L6-77L19-101L-9-115L17-137Z'
                : 'M6-175L38-187L36-148L18-140L38-134L29-106L9-99L24-87L2-76L-8-111L0-130L22-142Z',
            )
            l(
              '#271a33',
              3,
              back
                ? 'M-33-105L6-122L-12-121L28-137M-18-86L4-109L-8-104L-28-129'
                : side
                  ? 'M-36-119L-16-105L-23-115L15-98M-17-155L11-136L6-130'
                  : 'M-27-158Q-9-139-22-114M-32-103L-4-90L-12-99L27-109M20-141L38-146',
            )
            l(
              lit ? '#efa061' : ice,
              2.8,
              lit ? 'M37-166L38-141L42-136M37-116L32-97L38-88' : 'M-40-154L-40-125M-39-86L-38-66',
            )
          })
          p(grad(-37, -63, 38, -58, '#c88363', '#f3be7c', '#ffe4a0'), 'M-38-62Q-2-54 38-64L34-34L-34-34Z', ink, 3)
          l('#ffeba7', 4.5, 'M-33-54Q-6-46 33-56')
          at(0, 0.4, 0, 1, () => boot(kind, dir, lit))
        })
      }
      function legs() {
        if (side) {
          leg(32, 569, 1, 90, false)
          leg(-29, 580, 1, 90, true)
        } else if (angle === 45) {
          leg(42, 567, 1, 45, false)
          leg(-43, 580, 1, 45, true)
        } else if (angle === 135) {
          leg(-43, 567, 1, 135, false)
          leg(42, 580, 1, 135, true)
        } else {
          leg(-48, 580, -1, angle, false)
          leg(48, 580, 1, angle, true)
        }
      }
      function coat() {
        if (angle === 45) {
          at(-495, -393, 0, 1, jacket)
          return
        }
        const quarter = angle === 135
        const outline = side
          ? 'M-47 167Q-95 183-69 284Q-73 322-95 385Q-14 415 87 388Q72 344 70 283Q101 181 42 170Z'
          : quarter
            ? 'M-60 167Q-89 192-75 277Q-88 343-111 386Q-9 416 109 377Q87 325 76 277Q94 181 52 166Z'
            : 'M-67 168Q-95 192-78 276Q-93 345-112 379Q-4 422 112 379Q92 332 78 276Q94 185 66 168Z'
        p('#cb633f', 'M-36 136H35L43 187H-40Z', ink, 3)
        p(
          grad(
            -88,
            346,
            97,
            235,
            ...(left
              ? ['#ff7627', '#ea3f24', '#c32129', '#89152e']
              : ['#88132e', '#c51f2b', '#e83b22', '#ff6727']),
          ),
          outline,
          ink,
          4,
        )
        clip(outline, () => {
          flip(left ? -1 : 1, () => {
            p(
              '#8c122fb0',
              'M-96 167L-35 180L-15 259L-34 249L-51 282L-37 273L-60 304L-41 297Q-61 338-43 360L-84 389L-123 382Z',
            )
            p('#8d18306d', 'M-85 175L81 166L61 210L30 219L-23 230L-65 213Z')
            p(
              '#ff7028',
              'M56 189Q95 224 71 275L62 260L65 275L47 255L56 260L40 234L62 246L47 217ZM24 381Q27 344 51 315L50 332L72 308L65 349L87 380Z',
            )
            p('#fe963c', 'M66 213Q80 234 70 254L68 247L62 253L48 230L61 239ZM69 291L109 376L88 355Z')
            l('#901830', 4, 'M-73 298L-35 277L-50 290L-20 284M68 273L39 278L56 283L32 290')
            l('#ffbd5d', 3.6, side ? 'M68 205Q90 219 70 293Q70 327 86 376' : 'M72 212L75 279L99 360')
          })
          const hem = side
            ? 'M-95 365Q-13 397 90 369'
            : quarter
              ? 'M-113 367Q-12 399 111 358'
              : 'M-115 360Q0 402 115 360'
          l('#851531', 11, hem)
          l('#ffca5d', 4, hem)
          l('#ff923e', 2.8, side ? 'M-70 361Q-28 375 6 372' : 'M-83 360Q-23 377 19 371')
          if (!back) {
            const edge = side ? 'M73 192Q77 236 63 277Q60 328 80 400' : 'M0 201Q4 243 0 280Q-4 329 1 403'
            l('#831431', 11, edge)
            l('#ffcc61', 4, edge)
            if (!side) {
              twig(-79, 352, 0.52, 0, true)
              plum(55, 342, 0.55, 20, false)
            } else if (left) plum(55, 344, 0.55, 20, false)
            else twig(20, 357, 0.46, -19, true)
            for (const y of [240, 281, 321]) {
              if (side) {
                const x = y === 240 ? 72 : y === 281 ? 63 : 65
                at(x, y, 0, 1, () => {
                  const loop = 'M0 0C-13-12-14 11 0 0M-13 2L-5 0'
                  l('#742a24', 4, loop)
                  l(gold, 2.1, loop)
                  l(sun, 1, 'M-12 1L-7 0')
                  bead(0, -1, 0.5)
                })
              } else frog(y === 240 ? 2 : y === 281 ? 0 : -2, y, 0.76)
            }
          } else {
            const seam = quarter ? 'M-45 189Q-37 284-48 373' : 'M0 190Q-2 280 0 378'
            l('#9c1b2b9c', 2.1, seam)
            l('#ff7e358c', 1.2, quarter ? 'M-43 189Q-35 284-46 373' : 'M2 193Q0 280 2 378')
            l('#92152e', 4, 'M-82 203Q-21 237 80 203')
            l('#f47936', 1.6, 'M-82 205Q-21 239 80 205')
            p('#f873344a', 'M-46 222Q-12 229 28 219L9 238L9 230L-18 249L-14 233Z')
            l('#87132d', 2.7, 'M-66 228L-43 244L-52 230M49 228L32 246')
            p('#91152e80', 'M-46 374Q-20 352-7 303L-8 345L3 332L-4 372L-20 371L-18 360Z')
            if (quarter) l('#911a31', 3, 'M58 224L41 287L55 348L53 370')
          }
        })
      }
      // 正面拇指靠腿，侧面朝身前，背面由掌缘遮住。
      function hand(reverse) {
        const peach = grad(17, 56, -10, 14, '#c85842', '#f59058', '#ffbf79', '#ffdd99')
        if (side) {
          p(
            peach,
            'M-16-3C-14 13-26 16-18 38Q-16 46-11 44Q-9 51-3 49Q0 56 6 52Q13 57 16 46L19 31L23 33Q30 30 23 21L16 7L16-3Z',
            umber,
            2.9,
          )
          p('#ffda93', 'M-10 5L13 1L16 14L11 20L15 29L6 26L2 31L-5 26L-10 30L-15 22Z')
          l('#ab4838', 2, 'M-11 44L-12 34L-10 30M-3 49L-4 38L-2 33M6 52L6 41L8 35M19 31L13 25L13 20')
          p('#ffe3a1', 'M16 16L20 21L24 29L21 29L15 24Z')
          l('#ffdd91', 2, 'M-9 34L-8 41M0 37L1 45M10 38L10 46')
          l('#fff0b7', 2, 'M-17 21L-15 14M17 12L22 23')
          return
        }
        p(
          peach,
          'M-17-6Q-16 11-21 23L-19 41Q-17 48-12 45L-11 51Q-8 58-3 54Q1 62 7 53Q13 54 16 43L21 30Q23 22 18 12L16-5Z',
          umber,
          3,
        )
        p('#ffdb96', 'M-10 3L13 1L18 22L16 34L12 29L7 32L4 28L-4 31L-12 24Z')
        if (reverse) {
          p('#da734b', 'M-19 13Q-4 26 17 21L16 31L11 27L8 34L3 31L-5 34L-16 28Z')
          l('#b4513c', 2, 'M-11 46L-12 34M-3 53L-2 41L-4 35M7 53L9 40L8 34')
          l('#ffdb8d', 2, 'M-15 30L-16 41M1 38L1 51M12 36L11 46')
        } else {
          l('#ae4939', 2, 'M-11 48L-13 39L-12 33M-3 53L-3 41L-5 35M7 53L9 42L9 35')
          p('#ffb673', 'M-17 5Q-16 13-23 24Q-27 36-20 35Q-16 35-14 30L-9 23L-8 16')
          l(umber, 2.5, 'M-17 5Q-16 13-23 24Q-27 36-20 35Q-16 35-14 30L-9 23')
          p('#ffdda1', 'M-18 22L-14 16L-15 24L-20 32L-23 30Z')
          l('#ffdfa3', 1.8, 'M-9 39L-8 46M1 42L1 48M12 39L11 44')
        }
        l('#ffecad', 2.1, 'M16 10L20 23L18 32')
      }
      function sleeve(x, y, tilt, dir, lit) {
        at(x, y, tilt, 1, () =>
          flip(dir, () => {
            const arm =
              'M-33 26C-29-4 11-12 27 13Q43 38 38 84Q44 93 37 112Q41 139 34 170L-35 172Q-43 130-33 101L-37 82Z'
            const colors = lit
              ? ['#86132e', '#c62728', '#f94d23', '#ff7328']
              : ['#f04825', '#c6222a', '#a2192c', '#81142f']
            p(grad(-43, 89, 45, 69, ...colors), arm, ink, 3.7)
            clip(arm, () => {
              p('#801630ab', 'M-44 35L-29 18L-21 47L-19 40L-9 80L9 86L-23 94L-3 98L-19 114L-9 157L-47 158Z')
              p(
                lit ? '#ff8e33' : '#e94225',
                'M-9 12Q17-6 32 35L23 28L27 43L18 35L9 50L11 30L-6 28L1 23L-12 26ZM13 114L37 97L24 119L32 118L21 148Z',
              )
              l('#941f30', 3, 'M-30 77L-8 88L-24 86M31 80L0 99L24 93L11 105M-24 114L-16 126')
              l(lit ? '#ffd373' : ice, 3.4, 'M4 3Q34 5 36 55M37 72L34 88L38 94M36 111L33 138')
              at(0, 0, 0, 1, () => {
                if (!lit) c.scale(-1, 1)
                twig(-20, side ? 93 : 81, 0.46, -7, true)
              })
            })
            at(2, 182, side ? 3 : 8, 0.96, () => hand(back))
            const cuff = 'M-37 146Q-3 137 38 145Q42 167 37 191Q1 183-38 193Q-42 166-37 146Z'
            p(grad(-36, 191, 35, 140, '#c47755', '#fbc17d', '#ffdf9f', '#ffedaf'), cuff, umber, 3.4)
            l('#fee2a1', 3, 'M-34 149Q-1 142 35 148M-35 189L-19 186')
            p('#c72927', 'M-38 157Q-2 150 38 156L38 174Q-3 167-38 176Z')
            l('#ffca58', 3, 'M-38 166Q-3 159 38 165')
            l(lit ? '#fff6bf' : '#abd4df', 3.6, 'M36 149L36 163M36 176L35 186')
          }),
        )
      }
      function fur() {
        if (angle === 45) {
          at(7, 175, -3, 0.7, () => collar(true))
          return
        }
        const outline = side
          ? 'M-73 151Q-37 136 20 147L63 150Q73 152 73 174L70 171Q71 191 59 200L60 196L46 205L43 202Q-8 210-58 188L-58 192Q-83 180-73 151Z'
          : back
            ? 'M-70 146Q-34 137 65 146Q80 155 69 181L67 177Q60 191 40 194L42 191L11 200L6 197Q-39 199-58 186L-60 189Q-80 177-70 146Z'
            : 'M-67 146Q-40 136-19 154L23 152Q42 136 66 145Q80 154 68 177L65 174Q60 188 38 196L40 193Q25 204 5 205L0 209L-4 205Q-42 201-57 186L-57 190Q-84 170-67 146Z'
        p(grad(-55, 202, 30, 150, '#94768c', '#d4a189', '#ffdc99', '#fff1b5'), outline, '#55293b', 3.1)
        clip(outline, () => {
          p(
            '#ffe4ac',
            back
              ? 'M-66 144Q-39 155 1 158L73 142L68 171L65 169L54 181L54 176L27 189L29 185L3 191L5 188L-21 188L-17 184L-35 182L-33 179L-57 169Z'
              : 'M-64 142Q-36 155 5 157L77 132L64 175L63 172L52 185L53 180L28 193L30 187L8 197L10 193L-15 195L-12 191L-37 185L-33 182L-54 172L-53 168Z',
          )
          l(
            '#bf8782',
            1.9,
            'M-62 165L-55 177L-55 171L-43 181M-36 187L-28 191L-28 188M19 194L26 190L25 193M44 187L51 181M55 180L60 173',
          )
          l('#fffacb', 4, 'M50 155L67 150L70 161L67 160L65 172M-20 167L-1 171L-4 168L5 170')
          l(ice, 3.5, 'M-69 168Q-76 153-65 145')
        })
        if (!back) {
          const x = side ? 64 : 0,
            y = side ? 193 : 203
          plum(x, y, side ? 0.4 : 0.48, 16)
          bead(x, y, 0.47)
        }
      }
      function body() {
        legs()
        if (angle === 45) sleeve(65, 170, -13, 1, true)
        if (angle === 135) sleeve(-58, 171, 14, -1, false)
        coat()
        if (side) sleeve(-15, 172, -3, 1, !left)
        else if (angle === 45) sleeve(-53, 169, 15, -1, false)
        else if (angle === 135) sleeve(55, 168, -15, 1, true)
        else {
          sleeve(-75, 170, 12, -1, false)
          sleeve(75, 170, -12, 1, true)
        }
        fur()
      }
      flip(left ? -1 : 1, () => {
        body()
        if (side) profileHead()
        else if (angle === 45) at(-88, 0, 0, 1, childHead)
        else if (back) backHead(angle === 135)
        else frontHead()
      })
    },
  )
  // 只查透明原画，地面阴影和标尺不能冒充脚底。
  const { width, height } = tile
  const { data } = ctx.getImageData(0, 0, width, height)
  const solid = (x, y) => data[(y * width + x) * 4 + 3] >= 128
  for (let y = 0; y < height; y++) assert(!solid(0, y) && !solid(width - 1, y), `${angle}° 横向截断`)
  for (let x = 0; x < width; x++) assert(!solid(x, 0) && !solid(x, height - 1), `${angle}° 纵向截断`)
  const foot = (x, y) => {
    const col = (W / 2 + x) * scale,
      row = (top + y) * scale
    assert(solid(col, row - 1) && !solid(col, row), `${angle}° 鞋底离线 ${x},${y}`)
  }
  if (Math.abs(angle) === 90) {
    foot(0, 581)
    foot(80 * Math.sign(angle), 570)
  } else if (angle === 45) {
    foot(-43, 581)
    foot(52, 568)
  } else if (angle === 135) {
    foot(-43, 568)
    foot(42, 581)
  } else {
    foot(-48, 581)
    foot(48, 581)
  }
  return tile
}

const paper = '#f7edda',
  teal = '#223849',
  cinnabar = '#ae372a',
  mute = '#706957',
  line = '#beaa8d',
  gilt = '#f1be73'
const posesArt = poses.map(([a]) => figure(a))
function text(g, str, x, y, size, color = teal, align = 'left', serif = false) {
  g.font = `${serif ? 600 : 400} ${size}px "${serif ? 'Noto Serif SC' : 'Microsoft YaHei'}"`
  g.textAlign = align
  g.fillStyle = color
  g.fillText(str, x, y)
}
function rect(g, x, y, w, h, color) {
  g.fillStyle = color
  g.fillRect(x, y, w, h)
}
function ground(g, x, y, w) {
  g.save()
  g.translate(x, y)
  g.scale(w, 10)
  const shade = g.createRadialGradient(0, 0, 0, 0, 0, 1)
  shade.addColorStop(0, '#573b3d55')
  shade.addColorStop(0.6, '#70403528')
  shade.addColorStop(1, '#67383800')
  rect(g, -1, -1, 2, 2, shade)
  g.restore()
}
function drawPose(g, i, x, y, s) {
  g.save()
  g.translate(x, y)
  g.scale(s, s)
  const a = poses[i][0]
  if (Math.abs(a) === 90) {
    ground(g, 53 * Math.sign(a), 569, 81)
    ground(g, -6 * Math.sign(a), 580, 94)
  } else if (a === 45) {
    ground(g, 56, 567, 84)
    ground(g, -28, 580, 88)
  } else if (a === 135) {
    ground(g, -30, 567, 84)
    ground(g, 55, 580, 88)
  } else {
    ground(g, -49, 580, 67)
    ground(g, 49, 580, 67)
  }
  g.drawImage(posesArt[i], -W / 2, -top, W, H)
  g.restore()
}
function angleLabel(i) {
  return `${poses[i][0]}°`
}
function board() {
  const canvas = createCanvas(2100 * scale, 1000 * scale),
    g = canvas.getContext('2d')
  g.scale(scale, scale)
  const wash = g.createLinearGradient(0, 50, 0, 840)
  wash.addColorStop(0, paper)
  wash.addColorStop(0.53, '#fff8e8')
  wash.addColorStop(1, '#f2e4cd')
  rect(g, 0, 0, 2100, 1000, wash)
  rect(g, 64, 31, 33, 72, cinnabar)
  rect(g, 67, 34, 27, 66, paper)
  rect(g, 68, 35, 25, 64, cinnabar)
  for (let i = 0; i < 3; i++) text(g, '回灯渡'[i], 80.5, 54 + 20 * i, 18, paper, 'center', true)
  text(g, '双髻红袄', 118, 89, 60, teal, 'left', true)
  rect(g, 393, 39, 0.8, 54, line)
  text(g, '平安镇   /   女孩 B', 419, 59, 22, teal, 'left', true)
  text(g, '六 向 站 姿 设 定     ·    V2.2   试稿', 419, 90, 15, mute)
  const colors = [
    ['墨发', '#191726'],
    ['暖肤', '#ffdfa2'],
    ['朱袄', '#eb3e21'],
    ['绣金', '#efa845'],
    ['绒领', '#ffe4ae'],
    ['棉裤', '#452b43'],
  ]
  colors.forEach(([name, col], i) => {
    const x = 1412 + 108 * i
    rect(g, x, 33, 86, 21, col)
    text(g, name, x, 76, 15, teal)
    text(g, col.toUpperCase(), x, 96, 12, mute)
  })
  rect(g, 64, 124, 1972, 1.2, teal)
  const baseline = 160
  for (const [label, y] of [
    ['发顶', 4],
    ['眼线', 102],
    ['领缘', 201],
    ['衣摆', 399],
    ['鞋底', 581],
  ]) {
    const h = baseline + y
    rect(g, 70, h, 1966, 0.7, y === 581 ? '#92795a' : '#daceb9')
    rect(g, 65, h - 2, 5, 5, y === 581 ? cinnabar : line)
    text(g, label, 51, h + 4, 12, mute, 'right')
    rect(g, 2035, h - 3, 1, 6, line)
  }
  for (let i = 0; i < 6; i++) {
    const x = 230 + 328 * i
    drawPose(g, i, x, baseline, 1)
    text(g, poses[i][1], x - 10, 794, 24, teal, 'right', true)
    text(g, angleLabel(i), x + 7, 793, 17, cinnabar)
  }
  const details = [
    [0, 278, 149, '对襟', '三道金盘扣'],
    [-60, 72, 136, '髻花', '两朵衬红梅'],
    [48, 109, 105, '侧颜', '眉眼与鼻尖'],
    [104, 372, 104, '垂手', '四指微扣'],
    [0, 110, 137, '发流', '中分收双髻'],
    [-26, 510, 178, '绣鞋', '鞋沿压金线'],
  ]
  rect(g, 0, 826, 2100, 174, '#192c3e')
  rect(g, 0, 826, 2100, 2, gilt)
  details.forEach(([u, v, h, name, note], i) => {
    const x = 67 + i * 328,
      w = (h * 150) / 130
    const blue = g.createLinearGradient(x, 848, x + 150, 978)
    blue.addColorStop(0, '#526779')
    blue.addColorStop(1, '#304358')
    rect(g, x, 848, 150, 130, blue)
    g.drawImage(
      posesArt[i],
      (W / 2 + u - w / 2) * scale,
      (top + v - h / 2) * scale,
      w * scale,
      h * scale,
      x,
      848,
      150,
      130,
    )
    text(g, name, x + 169, 907, 24, gilt, 'left', true)
    text(g, note, x + 169, 940, 16, paper)
  })
  return canvas
}
function phone() {
  const canvas = createCanvas(390 * 4, 844 * 4),
    g = canvas.getContext('2d')
  g.scale(4, 4)
  rect(g, 0, 0, 390, 844, paper)
  text(g, '双髻红袄', 18, 36, 23, teal, 'left', true)
  text(g, '回灯渡   /   女孩 B   ·   六向站姿', 372, 34, 12, mute, 'right')
  rect(g, 18, 50, 354, 0.7, line)
  for (let i = 0; i < 6; i++) {
    const x = 102 + (i % 2) * 186,
      y = 68 + Math.floor(i / 2) * 258
    drawPose(g, i, x, y, 0.363)
    text(g, `${poses[i][1]}   ${angleLabel(i)}`, x, y + 235, 13, teal, 'center')
  }
  return canvas
}
async function render() {
  const out = board().toBuffer('image/png')
  fs.writeFileSync(path.join(__dirname, 'board.png'), out)
  await sharp(phone().toBuffer('image/png')).resize(390).png().toFile(path.join(__dirname, 'phone.png'))
}
render()
