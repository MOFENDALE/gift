// 独立试映壳：只收共用源与运行位图，避免把白模、检查图或第二份角色图塞进包。
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict')
const locate = require('./miniprogram/winter/source')
const { assets } = require('../film/show')
const root = path.join(__dirname, 'miniprogram')
const files = [...assets, 'actor/motion.js', 'film/show.js', 'people/tug.js', 'sound/home.mp3']
for (const file of files) {
  const source = path.join(__dirname, '..', file),
    dest = path.join(root, locate(file))
  fs.mkdirSync(path.dirname(dest), { recursive: true })
  fs.copyFileSync(source, dest)
  assert(fs.readFileSync(source).equals(fs.readFileSync(dest)))
}
const sizes = [0, 0]
for (const name of fs.readdirSync(root, { recursive: true })) {
  const st = fs.statSync(path.join(root, name))
  if (!st.isFile()) continue
  if (name.split(path.sep).includes('runtime'))
    assert(
      files.some((f) => path.join(root, locate(f)) === path.join(root, name)),
      `有旧缓存，请检查 ${name}`,
    )
  sizes[Number(name.startsWith('winter' + path.sep))] += st.size
}
console.log('主包、winter 源文件字节', sizes)
assert(
  sizes.every((n) => n < 2000000),
  '单包源文件超过保守预算，须重新分配',
)
