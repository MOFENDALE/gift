// 沿用 314e6c7 的 V3.1 瞳孔、须根与下颌补绘；仅处理当前进程中的画层副本。
const { createCanvas } = require('@napi-rs/canvas')
const { round } = Math
// 斜脸远眶比近眶窄。各瞳都从眶心向左、下移，不挤在鼻梁两边。
function look(api, gaze) {
  const c = createCanvas(132, 48),
    g = c.getContext('2d')
  g.imageSmoothingEnabled = false
  g.translate(-15, -36)
  const down = Math.max(0, -gaze),
    dy = round(-gaze * 3)
  for (const [x, y, w, h, dx, edge] of [
    [
      30,
      50,
      13,
      20,
      29 - round(3 * down),
      [
        [28, 56],
        [31, 52],
        [35, 51],
        [40, 52],
        [44, 57],
        [44, 65],
        [40, 69],
        [34, 69],
        [30, 67],
        [28, 64],
      ],
    ],
    [
      82,
      55,
      18,
      21,
      84 - round(2 * down),
      [
        [81, 60],
        [85, 55],
        [92, 52],
        [98, 54],
        [102, 58],
        [103, 64],
        [101, 69],
        [98, 73],
        [92, 75],
        [86, 73],
        [81, 69],
      ],
    ],
  ]) {
    g.save()
    api.scene.polygon(g, edge, '#f1e4d3')
    g.clip()
    g.drawImage(api.art.gaze, x - 15, y - 36, w, h, dx, y + dy, w, h)
    g.restore()
  }
  return c
}
// 转面各档采用各自的眼眶中心；远瞳沿视角变宽，避免过渡中忽然看回鼻梁。
function front(api) {
  const a = api.art.turns,
    c = createCanvas(a.width, a.height),
    g = c.getContext('2d')
  g.imageSmoothingEnabled = false
  g.drawImage(a, 0, 0)
  const eyes = [
    [38, 95],
    [40, 97],
    [43, 100],
    [46, 102],
    [49, 105],
    [51, 108],
    [53, 111],
    [54, 113],
  ]
  eyes.forEach(([far, near], i) => {
    const part = api.scene.FACE_TURNS[i + 1]
    g.save()
    g.translate((part % 3) * 168, Math.floor(part / 3) * 186)
    for (const [sx, x] of [
      [33, far],
      [87, near],
    ]) {
      const side = x === far && i < 4
      g.save()
      g.translate(x, side ? -4 : 0)
      if (side) g.scale(0.85, 1)
      api.scene.polygon(
        g,
        [
          [-11, 59],
          [-7, 55],
          [-2, 53],
          [5, 54],
          [10, 60],
          [11, 68],
          [7, 73],
          [0, 75],
          [-6, 74],
          [-11, 69],
        ],
        '#f4eadd',
      )
      g.clip()
      g.drawImage(api.art.gaze, sx, 67, 19, 21, x === far ? -11 : -8, 54, 19, 21)
      g.restore()
    }
    g.restore()
  })
  api.art.turns = c
}
function setup(api) {
  const { scene } = api
  front(api)
  // 收颌时须根转角和颌绒错开；只补内侧的短绒底色，不挪动原来的须尖。
  const beard = api.art.details.getContext('2d')
  beard.save()
  beard.globalCompositeOperation = 'destination-over'
  scene.polygon(
    beard,
    [
      [44, 123],
      [51, 118],
      [70, 117],
      [80, 121],
      [76, 129],
      [55, 131],
    ],
    '#d3a09a',
  )
  beard.restore()
  // 合口时下齿收进唇内，留下舌尖暖光；只在原下颌图层内处理。
  const jaw = api.art.parts.getContext('2d'),
    teeth = jaw.getImageData(205, 285, 44, 15)
  const head = scene.drawHead
  scene.drawHead = (ctx, art, p) => {
    jaw.putImageData(teeth, 205, 285)
    jaw.save()
    jaw.globalAlpha = Math.min(1, Math.max(0, (-p.jaw - 0.48) / 0.33))
    scene.polygon(
      jaw,
      [
        [206, 286],
        [212, 290],
        [232, 291],
        [243, 292],
        [248, 289],
        [244, 296],
        [235, 299],
        [224, 299],
        [215, 298],
        [210, 295],
      ],
      '#742932',
    )
    scene.polygon(
      jaw,
      [
        [212, 291],
        [220, 288],
        [231, 290],
        [242, 292],
        [237, 297],
        [224, 298],
        [216, 296],
      ],
      '#c54747',
    )
    scene.polygon(
      jaw,
      [
        [217, 293],
        [221, 291],
        [234, 292],
        [238, 294],
        [234, 296],
        [224, 296],
      ],
      '#f18572',
    )
    jaw.restore()
    // O 画笔按近、远顺序读取两次 ear，让后一个耳根晚两格。
    let ear = 0
    head(
      ctx,
      { ...art, gaze: look(api, p.focus) },
      {
        ...p,
        gaze: 0.25,
        get ear() {
          return ear++ ? p.otherEar : p.ear
        },
      },
    )
  }
}
module.exports = setup
