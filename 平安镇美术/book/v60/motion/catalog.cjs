// From the repository root: node 平安镇美术/book/v60/motion/catalog.cjs
// Optional lion IDs restrict a partial release test to those directories.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const root = path.resolve(__dirname, '..')
const ids = ['red', 'black', 'gold', 'white', 'jade', 'pink']
const page = vm.createContext({ window: {} })
for (const file of ['../v58/library.js', 'motion/films.js']) {
  vm.runInContext(fs.readFileSync(path.resolve(root, file), 'utf8'), page, { filename: file })
}
const { Library, LionFilms } = page.window
const names = Object.keys(Library)
assert.equal(names.length, 46)
assert.equal(Object.values(Library).reduce((n, clip) => n + clip.n, 0), 4761)
const selected = process.argv.length > 2 ? process.argv.slice(2) : ids
const titles = new Set()
for (const id of selected) {
  assert(ids.includes(id))
  const files = new Set()
  let rows = 0
  for (const key of [...names, 'greet', 'intro']) {
    const label = id + '/' + key
    assert(LionFilms.has(id, key), label)
    const clip = LionFilms.get(id, key)
    assert.equal(clip.n, key === 'intro' ? 90 : key === 'greet' ? 600 : Library[key].n, label)
    assert.equal(clip.track.length, clip.n, label)
    assert(clip.from && clip.to && clip.title, label)
    if (key === 'greet') titles.add(clip.title)
    if (key === 'intro') {
      const idle = LionFilms.get(id, 'idle')
      assert.deepEqual(clip.track, idle.track.slice(0, 90), label)
      assert.equal(clip.poster, idle.poster, label)
    }
    if (['greet', 'idle', 'intro'].includes(key)) assert(clip.poster, label)
    for (const relative of [clip.src, clip.poster].filter(Boolean)) {
      const absolute = path.resolve(root, relative)
      const size = fs.statSync(absolute).size
      assert(size > 0 && size < 90 * 1024 ** 2, label)
      if (id === 'red') {
        assert(!absolute.startsWith(root), label)
      } else {
        assert.equal(path.dirname(absolute), path.join(root, 'films', id), label)
      }
      files.add(absolute)
    }
    clip.track.forEach((frame, i) => {
      const where = label + ' F' + i
      assert(frame.length === 5 && frame.slice(0, 4).every(Number.isFinite), where)
      assert.equal(frame[4].length, 3, where)
      for (const mark of frame[4]) {
        assert(mark.length === 5 && mark.every(Number.isFinite), where)
        const [x, y, , scale, visible] = mark
        assert(scale >= 0 && visible >= 0 && visible <= 1, where)
        if (visible > 0.5) assert(scale > 0 && x >= 0 && x < 1280 && y >= 0 && y < 720, where)
      }
    })
    if (key !== 'intro') rows += clip.n
  }
  assert.equal(rows, 5361)
  assert.equal(files.size, 50)
  if (id !== 'red') assert.equal(fs.readdirSync(path.join(root, 'films', id)).length, files.size)
  assert.equal(LionFilms.has(id, 'missing'), false)
  assert.throws(() => LionFilms.get(id, 'missing'))
  console.log(id, rows, 'poses, 3 slots, 90-frame intro,', files.size, 'assets')
}
assert.equal(titles.size, selected.length)
assert.equal(LionFilms.has('missing', 'idle'), false)
assert.equal(LionFilms.has('constructor', 'intro'), false)
assert.throws(() => LionFilms.get('missing', 'idle'))
