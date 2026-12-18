const fs = require('node:fs'),
  path = require('node:path'),
  { compileFunction } = require('node:vm'),
  { createCanvas, Path2D } = require('@napi-rs/canvas')
const scripts = ['body/draw.js', 'rear/draw.js', 'lion.js'].map((f) => path.join(__dirname, f))
const draw = compileFunction(
  scripts.map((f) => fs.readFileSync(f, 'utf8')).join('\n;\n') + '\nreturn drawLion',
  ['Path2D'],
)(Path2D)
const render = (p, size) => {
  const a = createCanvas(size, size)
  const g = a.getContext('2d')
  g.scale(size / 1000, size / 1000)
  draw(g, p)
  return a
}
if (require.main === module) {
  const out = process.argv[2]
  if (!out) throw Error('请指定中间图目录')
  fs.mkdirSync(out, { recursive: true })
  for (const variant of ['A', 'B', 'C', 'black', 'gold', 'white', 'jade', 'pink'])
    fs.writeFileSync(
      path.join(out, variant + '.png'),
      render({ variant, yaw: 1 }, +process.argv[3] || 2200).toBuffer('image/png'),
    )
}
module.exports = { render, draw }
