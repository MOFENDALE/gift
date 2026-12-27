// Export what the local player actually reads, including references to older editions.
const fs = require('node:fs')
const path = require('node:path')
const book = path.resolve(__dirname, '../..')
const [out, version='v60'] = process.argv.slice(2)
if (!out || !['v60', 'v61'].includes(version)) throw Error('node list.cjs output.json [v60|v61]')
const active = version === 'v61'
global.window = global
require(path.join(book, 'v58/library.js'))
require(path.join(book, 'v54/tracks.js'))
require(path.join(book, 'v60/motion/films.js'))
const exits = {}
if (active) {
  for (const file of ['daily/data.js','daily/listen.js','daily/knead.js','daily/doze.js','daily/scent.js',
      'daily/listen_cuts.js','daily/knead_cuts.js','daily/doze_cuts.js',
      'seams/data.js', 'cuts.js', 'shows.js', 'films.js']) {
    require(path.join(book, 'v61', file))
  }
  // Read the neutral windows without booting a browser or evaluating page code.
  const source = fs.readFileSync(path.join(book, 'v61/player.js'), 'utf8')
  const text = source.match(/const exits\s*=\s*\{([^}]+)\}/)?.[1] ?? ''
  for (const key of ['idle', 'watch', 'quiet']) {
    const ranges = text.match(new RegExp(key+'\\s*:\\s*(\\[\\s*\\[.*?\\]\\s*\\])'))?.[1]
    if (!ranges) throw Error('check neutral windows for ' + key)
    exits[key] = JSON.parse(ranges)
  }
}
const all = {}
for (const id of ['red', 'black', 'gold', 'white', 'jade', 'pink']) {
  const films = all[id] = {}
  const keys = new Set(['greet', ...Object.keys(Library), 'intro', ...Object.keys(global.Daily61?.[id] ?? {})])
  for (const key of keys) {
    const {src, track, n, from, to} = LionFilms.get(id, key)
    if (!src || track.length !== n) throw Error(id + '/' + key)
    films[key] = {src: path.resolve(book, version, src), n, from, to, track}
    if (active && key === 'greet') {
      const {keys, appear, catch:take, drop, open, endLine} = Shows61[id]
      films[key].cues = {keys, appear, take, drop, open, endLine}
    }
    const cut = key.match(/^(exit|watch|quiet|chase|listen|knead|doze)(\d+)$/)
    if (cut) films[key].cut = [cut[1] === 'exit' ? 'idle' : cut[1], Number(cut[2])]
    if (active && ['listen','knead','doze','scent'].includes(key)) films[key].free = [0]
    if (key === 'idle' || key === 'watch' || key === 'quiet') {
      // V60 player.js free(). Include the partial idle reel below at scan time.
      films[key].free = track.flatMap(([, y], f) => {
        const ok = active ? exits[key].some(([first,last]) => first <= f && f <= last)
          : key === 'idle' ? LionBridge.starts[f] < 0
          : key === 'watch' ? (f >= 14 && f < 26) || (f >= 80 && f <= 88) || f >= 171
          : y >= 295 && !(f > 42 && f < 53 || f > 134 && f < 156)
        return ok ? [f] : []
      })
    }
  }
  for (const {cut} of Object.values(films)) if (cut) {
    const [key,f] = cut
    ;(films[key].references ??= []).push(f)
  }
}
fs.writeFileSync(out, JSON.stringify(all))
