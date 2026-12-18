const fs = require('node:fs'),
  path = require('node:path')
const { createCanvas } = require('@napi-rs/canvas')
const { render } = require('../draw.cjs')
require('../acting/score.js')
for (const [name, yaw] of [
  ['back', 4],
  ['oblique', 3],
]) {
  const g = render({ variant: 'B', yaw }, 1000)
  fs.writeFileSync(path.join(__dirname, name + '.png'), g.toBuffer('image/png'))
}
if (process.argv[2]) {
  for (let i = 0; i < 3; i++) {
    const a = createCanvas(1400, 1400),
      g = a.getContext('2d')
    g.fillStyle = '#fbe7c6'
    g.fillRect(0, 0, 1400, 1400)
    g.fillStyle = 'black'
    g.font = '22px Arial'
    for (let j = 0; j < 20; j++) {
      const f = 29 + 20 * i + j,
        p = LionActs.pose(10, f),
        c = render(p, 280),
        x = (j % 5) * 280,
        y = Math.floor(j / 5) * 345
      g.drawImage(c, x, y)
      g.fillText('' + f, x, y + 22)
      g.drawImage(c, 0, 205, 280, 67, x, y + 276, 280, 67)
    }
    fs.writeFileSync(path.join(process.argv[2], i + '.jpg'), a.toBuffer('image/jpeg', 96))
  }
}
