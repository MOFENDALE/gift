const fs = require('node:fs')
const path = require('node:path')
const { ART } = require('../miniprogram/pages/bainian/scene')

// 双击 HTML 时，浏览器禁止导出画过本地文件的画布。打包同源图层供离线年画使用。
const images = {}
for (const name of ART) {
  const file = path.join(__dirname, '../miniprogram/assets', name + '.png')
  images[name] = 'data:image/png;base64,' + fs.readFileSync(file).toString('base64')
}
fs.writeFileSync(path.join(__dirname, '../预览图层.js'), 'window.previewImages = ' + JSON.stringify(images, null, 2) + '\n')
