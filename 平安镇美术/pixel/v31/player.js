'use strict'
const $ = (id) => document.getElementById(id)
const video = document.querySelector('video')
const reels = {
  plain: '素底',
  night: '回灯渡',
  before: '左旧 · 右新',
  routes: '两种走法',
  body: '两路体块',
  close: '手心特写',
  lion: '四足结构',
  nuzzle: '四足结构',
}
const extras = [['routes', 'body'], ['lion'], ['close', 'nuzzle']]
const marks = [
  { 14: '落脚', 66: '发现', 76: '转头', 87: '接重', 104: '起肘', 124: '亮掌', 145: '笑开' },
  { 28: '换步', 94: '收步', 112: '探掌', 134: '伏低', 154: '抬头', 172: '仰望' },
  { 55: '试探', 61: '缩手', 89: '等候', 90: '初触', 102: '让腕', 120: '上蹭', 146: '末触', 165: '笑开' },
]
const notes = [
  '阿禾在路上看见熟人。留意鞋跟离地、末步停稳，以及目光和胸口谁先转过来。',
  '醒狮收住脚步，把两只前掌先后送出去。伏下以后，它又看见了什么？',
  '先看谁在等，再看谁跨出了最后半步。手指碰到白须后，试着只看阿禾的肩膀。',
]
const old = [
  '旧版取跑停再接招手，左栏第 66 帧换段。',
  '旧版没有单独伏低的同剧情，左栏仅参照步态。',
  '两版都在本镜第 90 帧初触。',
]
let mode = 'plain',
  frame = 0,
  first = 0,
  loopId
const fmt = (f) => 'F' + String(f).padStart(3, '0')
function show(f) {
  frame = Math.min(179, Math.max(0, f))
  $('stamp').value = fmt(frame)
  $('seek').value = frame
}
function seek(f) {
  video.pause()
  show(f)
  if (video.readyState) video.currentTime = (first + frame + 0.15) / 30
}
function play() {
  if (frame === 179) seek(0)
  video.play().catch((e) => {
    if (e.name !== 'AbortError') $('error').textContent = '无法播放。请检查本地 MP4 文件和浏览器解码支持。'
  })
}
function tick() {
  if (video.paused) return
  const n = Math.floor(video.currentTime * 30 + 0.001) - first
  if (n >= 179) {
    seek(179)
    if ($('loop').checked) play()
    return
  }
  show(n)
  loopId = requestAnimationFrame(tick)
}
function layout() {
  const scale = +$('zoom').value,
    box = $('window')
  box.classList.toggle('zoom', !!scale)
  video.style.width = scale ? video.videoWidth * scale + 'px' : '100%'
  box.scrollLeft = (box.scrollWidth - box.clientWidth) / 2
  box.scrollTop = (box.scrollHeight - box.clientHeight) / 2
}
function button(text, act) {
  const b = document.createElement('button')
  b.textContent = text
  b.onclick = act
  return b
}
const shots = [...$('shots').children]
function openShot(i, key, keep = false) {
  const resume = keep && !video.paused
  video.pause()
  video.style.visibility = 'hidden'
  mode = key
  first = ['plain', 'night', 'before'].includes(mode) ? i * 180 : 0
  show(keep ? frame : 0)
  $('error').textContent = ''
  shots.forEach((b, k) => b.setAttribute('aria-pressed', k === i))
  $('modes').replaceChildren(
    ...['plain', 'night', 'before', ...extras[i]].map((name) => {
      const b = button(reels[name], () => openShot(i, name, true))
      b.dataset.mode = name
      b.setAttribute('aria-pressed', name === mode)
      return b
    }),
  )
  $('marks').replaceChildren(...Object.entries(marks[i]).map(([f, s]) => button(fmt(f) + ' ' + s, () => seek(+f))))
  const rough = ['lion', 'nuzzle'].includes(key)
  $('caption').textContent =
    key === 'before'
      ? '左侧 V3.0，右侧 V3.1。' + old[i]
      : rough
        ? '只看狮子的支点与重心。金色为接地，灰蓝色为离地。下方帧号对应成片动作。'
        : ['routes', 'body'].includes(key)
          ? '左：儿童实拍分姿。右：三维步行数据辅助，收步和招手另画。两栏同尺度、同一时间轴。'
          : notes[i]
  video.setAttribute('aria-label', shots[i].textContent + ' · ' + reels[key])
  video.onloadedmetadata = () => {
    const started = !video.paused
    seek(frame)
    video.playbackRate = +$('rate').value
    layout()
    if (resume || started) play()
  }
  video.src = rough ? `lion/${key}-preview.mp4` : `film/${key}.mp4`
}
shots.forEach(
  (b, i) =>
    (b.onclick = () =>
      openShot(i, extras[i].includes(mode) ? mode : ['night', 'before'].includes(mode) ? mode : 'plain')),
)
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
  show(179)
  if ($('loop').checked) play()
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
  if (e.target.matches('input,select,button,a') || e.ctrlKey || e.metaKey || e.altKey) return
  const id = { Space: 'play', ArrowLeft: 'back', ArrowRight: 'next' }[e.code]
  if (id) {
    e.preventDefault()
    $(id).click()
  }
}
openShot(2, 'plain')
