const { execFileSync } = require('node:child_process')
const path = require('node:path')
const { durationFor, musicFor, MUSIC, SCROLL_AT, DURATION, DRUM_BEATS, CATCH_AT, TAKEOFF_AT, LAND_AT, FRONT_LAND_AT, BOW_AT, BLESSING_AT } = require('../miniprogram/pages/bainian/scene')

const rate = 32000
let samples = new Float64Array(Math.round(DURATION / 1000 * rate))
let seed = 3567

function noise() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
  return seed / 2147483648 - 1
}

function strike(ms, length, volume, sound) {
  const start = Math.round(ms / 1000 * rate)
  const end = Math.min(samples.length, start + Math.round(length * rate))
  for (let i = start; i < end; i++) {
    const t = (i - start) / rate
    samples[i] += volume * Math.min(1, t / .003) * sound(t)
  }
}

function tone(cycles) {
  return Math.sin(2 * Math.PI * cycles)
}

function drum(t) {
  const body = tone(112 * t - 40 * t * t) * .7
  const skin = tone(201 * t - 19 * t * t) * .18
  return (body + skin + noise() * .17 * Math.exp(-t / .021)) * Math.exp(-t / .079)
}

function gong(t) {
  return (.33 * tone(384 * t) + .20 * tone(624 * t) + .13 * tone(1081 * t) +
    noise() * .11 * Math.exp(-t / .031)) * Math.exp(-t / .31)
}

let lastNoise = 0
function cymbal(t) {
  const nextNoise = noise()
  const hiss = nextNoise - lastNoise
  lastNoise = nextNoise
  return Math.exp(-t / .12) * (.23 * hiss + .16 * tone(1619 * t) + .09 * tone(2629 * t))
}

DRUM_BEATS.forEach((beat, i) => {
  const heavy = beat === TAKEOFF_AT || beat === LAND_AT || beat === CATCH_AT || beat === SCROLL_AT || i === 0
  const roll = beat > 4660 && beat < TAKEOFF_AT
  const volume = roll ? .21 + (beat - 4660) / 1300 : .38 + (i % 3) * .05
  strike(beat, .43, heavy ? .78 : beat >= BLESSING_AT ? .24 : volume, drum)
})
strike(CATCH_AT, 1.05, .96, gong)
strike(CATCH_AT + 14, .45, .42, cymbal)
strike(7770, .42, .25, cymbal)
strike(BOW_AT, .42, .35, cymbal)
strike(SCROLL_AT, .98, .62, gong)
strike(SCROLL_AT + 12, .46, .42, cymbal)
strike(BLESSING_AT, .55, .28, cymbal)

function step(t) {
  return (tone(164 * t) * .45 + noise() * .28) * Math.exp(-t / .032)
}

// 两个退步、前爪回地和正面站定都保留脚下的轻响。
for (const ms of [265, 540, 815, 1090, 1365, 1640, 4270, 4650, FRONT_LAND_AT, 8700, 9010, 10300, 10700]) {
  strike(ms, .13, .31, step)
}

// 门口的掌声由远及近，最后一声让给祝福。
for (let i = 0; i < 26; i++) {
  const ms = LAND_AT + 120 + i * 48 + noise() * 37
  strike(ms, .09, .085 + noise() * .025, t => noise() * Math.exp(-t / .017))
}
// D 宫五声。每格一个八分音符，0 为休止，负数延续前音。
const scale = [0, 294, 330, 370, 440, 494, 587, 659, 740, 880]
function reed(hz, t) {
  const slide = .0019 * (1 - Math.exp(-t / .024))
  const vibrato = .043 * tone(t * 5.8) * Math.min(1, t / .16)
  const phase = hz * (t - slide) + vibrato
  return (.68 * tone(phase) + .25 * tone(2 * phase) + .16 * tone(3 * phase) +
    .08 * tone(4 * phase) + .055 * tone(5 * phase) + .032 * noise()) * (1 - Math.exp(-t / .012))
}

function pluck(hz, t) {
  const phase = hz * t
  return (.59 * tone(phase) + .26 * tone(phase * 1.003) + .32 * tone(2.001 * phase) * Math.exp(-t / .09) +
    .23 * tone(3.006 * phase) * Math.exp(-t / .055)) * Math.exp(-t / .17)
}

function phrase(start, notes, volume) {
  notes.forEach((note, i) => {
    if (note <= 0) return
    let beats = 1
    while (notes[i + beats] < 0) beats++
    const duration = .2 * beats - .012
    const at = start + 200 * i
    const hz = scale[note]
    strike(at, duration, volume, t => reed(hz, t) * Math.min(1, (duration - t) / .046))
    strike(at + 7, .52, .7 * volume, t => pluck(hz / 2, t))
  })
}

// 上桥先听到弹拨，木门前用两句短吹管应答。留出滚鼓和咬青的重音。
phrase(400, [4, 5, 6, -1, 5, 4, 2, 3], .21)
phrase(2000, [4, -1, 6, 5, 4, 3, 2, -1, 3, 4, 1, -1], .22)
phrase(5100, [4, 5, 8, -1, 7, 6, 5, 4], .23)
phrase(6700, [3, 4, 6, -1, 5, 4, 2, 3, 4, 5, 6, 8, 7, 5, 6, -1], .22)
phrase(9900, [6, 4, 5, 3, 4, -1, 6, 7, 8, -1, 0, 0, 0, 9, -1, 8, 7, 6], .23)
// 低弦落在正拍，短拨和木梆在后半拍接话。展卷后让旋律退到弦乐和铃音。
for (const [start, bass] of [[0, [1, 4, 1, 4, 2]], [2000, [1, 4, 1, 2, 4, 1]],
  [5100, [4, 1, 4, 2, 1, 4, 2, 1, 4, 1, 4, 1]], [9900, [1, 2, 4, 1, 4, 0, 0, 4, 1]]]) {
  bass.forEach((note, i) => {
    if (!note) return
    const at = start + 400 * i
    strike(at, .58, .24, t => pluck(scale[note] / 2, t))
    strike(at + 200, .32, .14, t => pluck(scale[note + 3], t))
    strike(at + 200, .085, .1, t => (tone(905 * t) + .35 * noise()) * Math.exp(-t / .018))
  })
}
for (const [i, note] of [6, 8, 9, 0, 8, 7, 6, 4, 5, 0, 3, 4, 6, 0, 5, 4, 2, 3, 1].entries()) {
  if (!note) continue
  const at = BLESSING_AT + i * 200
  strike(at, .85, .24, t => pluck(scale[note], t))
  if (i % 4 === 0 || i === 18) {
    strike(at, .89, .12, t => (tone(scale[note] * 2 * t) + .32 * tone(scale[note] * 4.02 * t)) * Math.exp(-t / .29))
    strike(at, .8, .21, t => pluck(scale[note] / 2, t))
  }
}

function encode(filename, bitrate) {
  // 编码只在离线制谱时执行。压缩音轨给小程序图集留出空间。
  const pcm = Buffer.alloc(samples.length * 2)
  for (let i = 0; i < samples.length; i++) {
    const echo = i >= 3520 ? .105 * samples[i - 3520] : 0
    const fade = Math.min(1, (samples.length - i) / (.16 * rate))
    pcm.writeInt16LE(Math.round(31000 * fade * Math.tanh(1.4 * (samples[i] + echo))), 2 * i)
  }
  execFileSync(process.env.FFMPEG || 'ffmpeg', [
    '-hide_banner', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', String(rate), '-ac', '1', '-i', 'pipe:0',
    '-c:a', 'libmp3lame', '-b:a', bitrate, path.join(__dirname, '../miniprogram/assets', filename)
  ], { input: pcm })
}

encode(MUSIC, '112k')

// 团圆、备灯、雨水等较静的场次，给拨弦和软槌留出空间。
samples.fill(0)
strike(8, .42, .46, drum)
for (const [bar, root] of [1, 4, 2, 3, 4, 1, 2, 4, 1].entries()) {
  const start = bar * 2000
  for (const [beat, note] of [root, root + 4, root + 2, root + 3].entries()) {
    const at = start + beat * 500
    strike(at, .95, beat ? .21 : .36, t => pluck(scale[note] / 2, t))
    strike(at + 240, .38, .10, t => pluck(scale[note], t))
  }
  if (bar % 2 === 1) strike(start + 500, .38, .18, drum)
}
phrase(500, [1, -1, 3, 4, -1, 6, -1, -1, 5, 4, 3, -1, 2, -1, -1], .16)
phrase(4350, [2, 3, 4, -1, 5, 6, 5, -1, 4, -1, 3, 4, 1, -1, -1], .15)
phrase(8100, [4, -1, 6, 7, 8, -1, 7, 6, -1, 5, 4, -1, 3, 2, 1, -1], .16)
for (const ms of [10600, 11050, 11520, 12100, SCROLL_AT]) strike(ms, .39, .27, drum)
strike(SCROLL_AT, 1.2, .44, gong)
for (const [i, n] of [6, 8, 7, 6, 5, 3, 4, 2, 1].entries()) {
  const at = BLESSING_AT + i * 435
  strike(at, 1.1, .32, t => pluck(scale[n], t))
  strike(at + 7, .75, .08, t => tone(scale[n] * 2 * t) * Math.exp(-t / .21))
}
encode('lantern.mp3', '56k')

// 除夕。留下三个空拍，给瓷碗、叩门声和落灯的铃音。
samples = new Float64Array(durationFor(0) / 1000 * rate)
for (const [bar, root] of [1, 4, 3, 2, 1, 4, 2, 1, 3, 4, 5, 4, 1].entries()) {
  for (const [i, note] of [root, root + 2, root + 4, root + 2].entries()) {
    const at = bar * 2000 + i * 500
    if ([6000, 8000, 11000, 24000].includes(at)) continue
    strike(at, .95, i ? .18 : .3, t => pluck(scale[note] / 2, t))
    if (bar >= 4 && bar < 11) strike(at + 250, .46, .1, t => pluck(scale[note], t))
  }
}
phrase(400, [1, 3, 4, -1, 6, -1, 5, 4, 3, -1, 2, -1], .14)
phrase(3100, [3, 4, 6, -1, 5, 4, 3, -1, 2, 3, 1, -1, -1], .16)
phrase(6620, [2, 3, 4, -1, 3, -1], .12)
phrase(8720, [4, 5, 6, 4, 5, 6, 7, -1, 8, -1], .17)
phrase(11600, [6, -1, 8, 7, 6, -1, 5, 4, 3, 4, 6, -1, 8, -1, -1], .18)
phrase(14800, [9, -1, 8, 7, 6, -1, 4, 5, 6, -1, -1], .2)
phrase(17200, [4, 5, 6, -1, 5, 4, 2, 3, 4, -1, 1, -1], .15)
phrase(20000, [4, 5, 6, -1, 8, -1, 7, 6, 4, -1, 5, 6, -1, -1], .19)
for (const ms of [350, 1260, 2010]) {
  strike(ms, .85, .38, t => (tone(74 * t) + noise() * .64) * Math.exp(-t / .135))
  for (let i = 1; i <= 12; i++) strike(ms + i * 38 + 12 * noise(), .09, .09, t => noise() * Math.exp(-t / .023))
}
for (const [ms, hz] of [[6260, 1400], [6340, 1930], [20020, 880], [22230, 1174], [23660, 1480], [23730, 1760]]) {
  strike(ms, 1.25, .13, t => (tone(hz * t) + .38 * tone(hz * 2.37 * t)) * Math.exp(-t / .25))
}
for (const ms of [7140, 7890, 8140, 11040]) {
  strike(ms, .21, .55, t => (tone(245 * t) + .45 * noise()) * Math.exp(-t / .039))
}
strike(11120, .76, .08, t => tone(325 * t - 96 * t * t + .08 * tone(12 * t)) * Math.sin(t * Math.PI / .76))
for (const ms of [9650, 10020, 10450, 10910, 12600, 12970, 13280, 13570, 13840, 14080, 14320, 14620, 21290, 22680, 23760]) {
  strike(ms, .17, .37, step)
}
for (const ms of [9400, 10020, 10910, 12100, 13000, 14000, 14500, 14750, 15000, 16000, 18000, 19000, 20000, 21290, 22680]) {
  strike(ms, .46, ms === 15000 ? .6 : .34, drum)
}
strike(15000, 1.25, .39, gong)
for (const [i, note] of [8, 6, 4, 5, 3, 2, 1].entries()) {
  strike(23000 + i * 375, 1.12, .28, t => pluck(scale[note], t))
}
encode(musicFor(0), '56k')
