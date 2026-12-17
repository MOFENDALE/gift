const el = (s) => document.querySelector(s),
  g = el('canvas').getContext('2d', { alpha: false, willReadFrequently: true }),
  video = el('video'),
  bar = el('input')
const audio = new Audio('music/home.mp3')
audio.muted = true
let mode = 'solo',
  f = 0,
  start = 0,
  speed = 1,
  run = false,
  ready = false
function paint(i) {
  f = Math.max(0, Math.min(+bar.max, i))
  bar.value = f
  el('output').value = ' F' + String(f).padStart(3, '0')
  if (mode === 'around') {
    if (!run) video.currentTime = f / 30
    return
  }
  if (ready) (mode === 'solo' ? study : stage)(g, f, '阿梅')
}
function pause() {
  run = false
  audio.pause()
  video.pause()
  el('#play').textContent = '播放'
}
function go() {
  if (!ready) return
  if (f >= +bar.max) paint(0)
  start = performance.now() - ((f / 30) * 1000) / speed
  run = true
  el('#play').textContent = '暂停'
  if (mode !== 'solo') {
    const m = mode === 'around' ? video : audio
    m.currentTime = f / 30
    m.playbackRate = speed
    m.play().catch(() => {})
  }
}
function tick(t) {
  if (run) {
    const i = Math.floor((mode === 'around' ? video.currentTime : ((t - start) * speed) / 1000) * 30)
    if (i !== f) paint(i)
    if (i >= +bar.max || (mode === 'around' && video.ended)) pause()
  }
  requestAnimationFrame(tick)
}
async function choose(id) {
  pause()
  ready = false
  mode = id
  el('canvas').hidden = id === 'around'
  video.hidden = !el('canvas').hidden
  bar.max = 479
  for (const b of document.querySelectorAll('nav button')) b.setAttribute('aria-pressed', b.id === id)
  if (id === 'around') {
    if (!video.readyState)
      await new Promise((resolve) => {
        video.onloadedmetadata = resolve
        video.load()
      })
    if (mode !== id) return
    bar.max = Math.round(video.duration * 30) - 1
  } else await (id === 'solo' ? actors : scenery)
  if (id === mode) {
    ready = true
    paint(0)
    go()
  }
}
for (const b of document.querySelectorAll('nav button')) b.onclick = () => choose(b.id)
for (const b of document.querySelectorAll('[data-speed]'))
  b.onclick = () => {
    speed = +b.dataset.speed
    if (run) go()
    for (const a of document.querySelectorAll('[data-speed]')) a.setAttribute('aria-pressed', a === b)
  }
el('[data-speed]').click()
el('#play').onclick = () => (run ? pause() : go())
el('#reset').onclick = () => {
  paint(0)
  go()
}
bar.oninput = () => {
  pause()
  paint(+bar.value)
}
el('#prev').onclick = () => {
  pause()
  paint(f - 1)
}
el('#next').onclick = () => {
  pause()
  paint(f + 1)
}
el('#mute').onclick = () => {
  audio.muted = !audio.muted
  el('#mute').textContent = audio.muted ? '开启音乐' : '静音'
  if (mode === 'show' && run) go()
}
choose(location.hash === '#show' ? 'show' : 'solo')
requestAnimationFrame(tick)
