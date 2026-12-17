'use strict'
const $ = (id) => document.getElementById(id)
const video = document.querySelector('video')
const shots = [...$('shots').children],
  views = [...$('views').querySelectorAll('button')]
const takes = [
  {
    key: 'walk',
    n: 180,
    labels: ['A · 走停再招手', 'B · 走停看狮'],
    marks: { 16: '落脚', 64: '听见', 82: '减步', 100: '站定', 145: '相看' },
    text: '旧片到站后接招手，狮子在画外。新版让阿禾停在街边，看狮子抬眼。留意走路时手和下摆有没有粘在一起。',
  },
  {
    key: 'wave',
    n: 90,
    labels: ['A · 原版', 'B · 轻摆一次', 'C · 收指'],
    marks: { 6: '看见', 25: '起手', 41: '亮掌', 50: '招呼', 69: '放下' },
    text: 'A 取自原片第一镜 F090–179。三栏都向画外招呼。可以先只看另一只手和衣摆，再回看她的眼睛。',
  },
  {
    key: 'touch',
    n: 180,
    labels: ['A · 上步探身', 'B · 站定微探', 'C · 静候'],
    marks: { 50: '伸手', 89: '等候', 90: '初触', 119: '抚摸', 146: '末触', 157: '收手' },
    text: '三栏都在 F090 碰到白毛。B、C 的狮子动作相同。看看阿禾是在等它，还是在跟着它起伏。',
  },
]
let index = 2,
  view = 2,
  frame = 0,
  loopId
const fmt = (f) => 'F' + String(f).padStart(3, '0')
function show(f) {
  frame = Math.min(takes[index].n - 1, Math.max(0, f))
  $('stamp').value = fmt(frame)
  $('seek').value = frame
}
function seek(f) {
  video.pause()
  show(f)
  if (video.readyState) video.currentTime = (frame + 0.15) / 30
}
function play() {
  if (frame === takes[index].n - 1) seek(0)
  video.play().catch((e) => {
    if (e.name !== 'AbortError') $('error').textContent = '无法播放。请检查本地 MP4 文件和浏览器解码支持。'
  })
}
function tick() {
  if (video.paused) return
  show(Math.floor(video.currentTime * 30 + 0.001))
  loopId = requestAnimationFrame(tick)
}
function layout() {
  if (!video.videoWidth) return
  const { labels } = takes[index],
    count = view ? labels.length : 1
  const box = $('window'),
    w = video.videoWidth / count,
    scale = +$('zoom').value
  const room = Math.max(168, innerHeight * (document.fullscreenElement ? 0.65 : 0.54) - 30)
  // 单看和并看共用同一帧。整格裁栏，避免单看混进相邻栏的边缘。
  const width = scale ? w * scale : Math.floor(Math.min(box.clientWidth, (room * w) / video.videoHeight))
  $('frame').style.width = width + 'px'
  video.style.width = width * count + 'px'
  video.style.transform = `translateX(${-Math.max(view - 1, 0) * width}px)`
  box.scrollLeft = (box.scrollWidth - box.clientWidth) / 2
  box.scrollTop = (box.scrollHeight - box.clientHeight) / 2
}
function select(v) {
  const { labels } = takes[index]
  view = v > labels.length ? 2 : v
  views.forEach((b, k) => {
    b.hidden = k > labels.length
    b.setAttribute('aria-pressed', k === view)
  })
  $('labels').replaceChildren(
    ...(view ? [labels[view - 1]] : labels).map((text) => {
      const span = document.createElement('span')
      span.textContent = text
      return span
    }),
  )
  video.setAttribute('aria-label', shots[index].textContent + ' · ' + views[view].textContent)
  layout()
}
function openShot(i, keep = false) {
  const resume = keep && !video.paused
  video.pause()
  video.style.visibility = 'hidden'
  index = i
  const { key, n, marks, text } = takes[i]
  $('seek').max = n - 1
  show(keep ? frame : 0)
  $('duration').textContent = n / 30 + ' 秒'
  $('error').textContent = ''
  $('caption').textContent = text
  shots.forEach((b, k) => b.setAttribute('aria-pressed', i === k))
  $('marks').replaceChildren(
    ...Object.entries(marks).map(([f, s]) => {
      const b = document.createElement('button')
      b.textContent = fmt(f) + ' ' + s
      b.onclick = () => seek(+f)
      return b
    }),
  )
  select(view)
  video.onloadedmetadata = () => {
    const started = !video.paused
    seek(frame)
    video.playbackRate = +$('rate').value
    layout()
    if (resume || started) play()
  }
  video.src = 'film/' + key + $('scene').value + '.mp4'
}
shots.forEach((b, i) => (b.onclick = () => openShot(i)))
views.forEach((b, v) => (b.onclick = () => select(v)))
$('scene').onchange = () => openShot(index, true)
$('loop').onchange = () => (video.loop = $('loop').checked)
video.onseeked = () => {
  video.style.visibility = 'visible'
}
document.onvisibilitychange = () => {
  if (document.hidden) video.pause()
}
video.onplay = () => {
  $('play').textContent = '暂停'
  cancelAnimationFrame(loopId)
  loopId = requestAnimationFrame(tick)
}
video.onpause = () => {
  if (video.paused) {
    cancelAnimationFrame(loopId)
    $('play').textContent = '播放'
  }
}
video.onended = () => {
  show(takes[index].n - 1)
}
video.onerror = () => {
  $('error').textContent = '未能读取影片。请用 Chrome 或 Edge 打开完整画册目录。'
}
video.onclick = $('play').onclick = () => (video.paused ? play() : video.pause())
$('restart').onclick = () => {
  seek(0)
  play()
}
$('seek').oninput = (e) => seek(+e.target.value)
$('back').onclick = () => seek(frame - 1)
$('next').onclick = () => seek(frame + 1)
$('rate').onchange = (e) => {
  video.defaultPlaybackRate = video.playbackRate = +e.target.value
}
window.onresize = $('zoom').onchange = layout
$('full').onclick = () =>
  document.fullscreenElement
    ? document.exitFullscreen()
    : $('stage').requestFullscreen
      ? $('stage').requestFullscreen()
      : video.webkitEnterFullscreen?.()
document.onfullscreenchange = () => {
  $('full').textContent = document.fullscreenElement ? '退出全屏' : '全屏'
  layout()
}
document.onkeydown = (e) => {
  if (e.target.matches('input,select') || e.ctrlKey || e.metaKey || e.altKey) return
  if (e.code === 'Space' && e.target.matches('button,a')) return
  const id = { Space: 'play', ArrowLeft: 'back', ArrowRight: 'next' }[e.code]
  if (id) {
    e.preventDefault()
    $(id).click()
  }
}
openShot(2)
