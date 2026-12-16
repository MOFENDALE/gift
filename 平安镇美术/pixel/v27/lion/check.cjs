const assert = require('node:assert/strict'),
  sharp = require('sharp'),
  path = require('node:path')
const { studio } = require('./studio.cjs'),
  { garden } = require('./garden.cjs'),
  { play } = require('./moves.cjs')
async function check(work) {
  const api = await studio()
  const rows = api.original.filter(Boolean)
  assert.equal(rows.length, 270)
  assert.equal(new Set(rows.map((r) => r.cell)).size, 200)
  const signatures = new Set([1, 3, 373].map((seed) => JSON.stringify(garden(api, seed, [], 640).events)))
  assert.equal(signatures.size, 3)
  // 外部信号不能倒插观赏片 F632 的提球关键帧；开场即追球也要给地滚球留引入时间。
  for (const signals of [
    [[0, '滚动']],
    [
      [510, '滚动'],
      [740, '人'],
    ],
    [
      [60, '滚动'],
      [270, '人'],
      [663, '近球'],
    ],
  ]) {
    const take = garden(api, 55, signals)
    assert.equal(take.frames.length, 960)
    assert.equal(take.frames.filter(([id]) => id !== null).length, 104)
  }
  for (const [key, n] of [
    ['garden', 1080],
    ['bridge', 480],
    ['gate', 210],
  ]) {
    const { frames, events } = key === 'garden' ? garden(api) : play(api)[key]()
    assert.equal(frames.length, n)
    let borrowed = 0,
      margin = 192
    const air = []
    for (const [f, [id, p, feet]] of frames.entries()) {
      if (!feet.some(([, h]) => h === 0)) air.push(f)
      for (const [i, [x, h]] of feet.entries())
        if (f && !h && !frames[f - 1][2][i][1]) assert.equal(x, frames[f - 1][2][i][0], `${key} ${f} 足${i}`)
      assert(p.every(Number.isFinite))
      if (id !== null) borrowed++
      if (work) {
        const im = await sharp(path.join(work, 'lion', key, String(f).padStart(3, '0') + '.png'))
          .raw()
          .toBuffer()
        assert.equal(im.length, 192 * 192 * 4)
        if (id !== null || f % 31 === 0 || f === n - 1) assert(im.equals(api.draw(frames, f)), `${key} ${f}`)
        for (let j = 3; j < im.length; j += 4)
          if (im[j]) {
            const x = (j >> 2) % 192,
              y = Math.floor(j / 768)
            margin = Math.min(margin, x, y, 191 - x, 191 - y)
          }
      }
    }
    if (key === 'garden') {
      assert(api.draw(frames, 0).equals(api.draw(frames, n - 1)))
      assert.deepEqual(frames[0][3], frames.at(-1)[3])
      assert.equal(borrowed, 104)
      for (const t of [700, 803]) assert.equal(frames[t][1][3], 0)
      assert(frames[270][3][0] >= frames[269][3][0] && frames[271][3][0] < frames[270][3][0])
    }
    console.log(key, n, '原图', borrowed, '腾空', air, '边距', work ? margin : '未读盘', events)
  }
}
check(process.argv[2]).catch((e) => {
  console.error(e)
  process.exitCode = 1
})
