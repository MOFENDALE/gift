'use strict'
const $ = (id) => document.getElementById(id),
  v = document.querySelector('video'),
  seek = $('seek'),
  win = $('window')
const audition = {
  0: '等候',
  21: '听到铃响',
  35: '转向',
  60: '认出',
  74: '起肘',
  86: '翻掌',
  97: '招呼',
  122: '落手',
  146: '回稳',
}
const clips = {
  play: [
    '阿禾第一次遇见醒狮',
    510,
    960,
    {
      ...audition,
      174: '起步',
      235: '停步',
      257: '绣球',
      340: '走近',
      382: '试探',
      399: '初触',
      415: '让腕',
      430: '蹭手',
      462: '分开',
      509: '收势',
    },
    '17 秒 · 回灯渡。试试关掉铃声，看能不能读出阿禾什么时候从想摸变成敢摸。',
  ],
  tests: ['三种画法 · 盲评', 165, 576, audition, '每栏 5.5 秒，同景同拍。选壹、贰、叁可单看，或切到纯底看肩肘与手掌。'],
  plain: ['三栏 · 纯底', 165, 240, audition, '同一组动作的透明原稿合纯底。编号与同景版一致，切换保留时间。'],
  mother: [
    '晚娘招呼阿禾',
    150,
    960,
    { 0: '站定', 14: '看孩子', 30: '转身', 43: '换重', 65: '抬臂', 79: '亮掌', 90: '招近', 126: '收手', 148: '笑' },
    '5 秒 · 注意晚娘看向女儿时的颈线、半步换重和招手时的袖口。',
  ],
  delta: [
    '旧新同拍',
    510,
    1120,
    { 57: '收步', 100: '低头', 251: '头部', 342: '近腕', 345: '旧反跳', 415: '屈肘', 478: '起身', 509: '收势' },
    '左为 V2.9 原角色层，右为技术修复。各自同一世界窗口，不跟随头或手移动。',
  ],
  fixed: [
    '修复后 · 合景',
    510,
    960,
    { 0: '过桥', 210: '摸狮', 251: '晚娘', 342: '阿禾', 399: '贴颊', 461: '末触', 509: '收势' },
    '只修旧演出的人物动作，不换新造型。帧号从过桥起连续计数。',
  ],
}
const options = ['all', 'one', 'two', 'three'],
  names = ['并排', '壹', '贰', '叁'],
  tech = ['', '逐帧原画', '程序骨骼', '关键姿势']
let active,
  frame = 0,
  timer,
  pane = 0,
  blind = true
function button(id, label, fn) {
  const b = document.createElement('button')
  b.textContent = label
  b.onclick = fn
  $(id).append(b)
  return b
}
function trial(key) {
  return key === 'tests' || key === 'plain'
}
function show(f) {
  const n = clips[active][1]
  frame = Math.min(n - 1, Math.max(0, f))
  seek.value = frame
  $('pos').value = 'F' + String(frame).padStart(3, '0')
  $('clock').value = (frame / 30).toFixed(2) + ' / ' + (n / 30).toFixed(2) + 's'
}
function stop(f) {
  v.pause()
  show(f)
  v.currentTime = (frame + 0.25) / 30
}
function refresh() {
  if (v.paused) return
  show(Math.floor(v.currentTime * 30 + 0.001))
  timer = requestAnimationFrame(refresh)
}
async function play() {
  try {
    await v.play()
  } catch (e) {
    if (e.name !== 'AbortError') $('error').textContent = '无法自动播放，可用「单开影片」。'
  }
}
function toggle() {
  if (v.paused) play()
  else v.pause()
}
function layout() {
  const tests = trial(active),
    single = tests && pane !== 0,
    k = +$('zoom').value,
    w = clips[active][2],
    n = tests && !single ? 3 : 1
  const ratio = active === 'plain' ? 240 / 256 : active === 'delta' ? 1120 / 396 : 16 / 9
  win.classList.toggle('zoom', !!k)
  $('screen').style.width =
    (k ? w * n * k : Math.min(win.clientWidth, parseFloat(getComputedStyle(win).maxHeight) * ratio * n)) + 'px'
  v.style.width = single ? '300%' : '100%'
  v.style.transform = single ? `translateX(-${((pane - 1) * 100) / 3}%)` : 'none'
  win.scrollLeft = Math.max(
    0,
    (win.scrollWidth - win.clientWidth) *
      (single && active === 'tests'
        ? 0.08
        : active === 'play'
          ? frame < 190
            ? 0.33
            : frame < 312
              ? 0.44
              : 0.59
          : active === 'mother'
            ? 0.41
            : 0.5),
  )
  win.scrollTop = (win.scrollHeight - win.clientHeight) * 0.62
  $('pick').hidden = !tests
  options.forEach((id, j) => {
    $(id).textContent = names[j] + (!blind && j ? ' · ' + tech[j] : '')
    $(id).setAttribute('aria-pressed', j === pane)
  })
  $('reveal').textContent = blind ? '揭晓画法' : '隐藏画法'
}
function choose(key) {
  const keep = trial(key) && trial(active),
    t = keep ? frame : 0,
    run = keep && !v.paused
  if (!keep) {
    pane = 0
    $('zoom').value = 0
  }
  v.pause()
  active = key
  const [label, n, , marks, note] = clips[key]
  $('error').textContent = ''
  $('title').textContent = key === 'play' ? label : '阿禾试镜　/　' + label
  $('mute').hidden = !['tests', 'play'].includes(key)
  v.setAttribute('aria-label', label)
  seek.max = n - 1
  show(t)
  $('notes').textContent = note
  $('marks').replaceChildren()
  for (const [f, s] of Object.entries(marks)) button('marks', s, () => stop(+f))
  for (const b of document.querySelectorAll('[data-key]')) b.setAttribute('aria-pressed', b.dataset.key === key)
  v.onloadedmetadata = () => {
    if (t && !v.currentTime) v.currentTime = (t + 0.25) / 30
    v.playbackRate = +$('rate').value
    layout()
    if (run) play()
  }
  v.src = 'film/' + key + '.mp4'
  $('source').href = v.src
  layout()
}
for (const [key, [label]] of Object.entries(clips))
  button('films', key === 'play' ? '完整表演' : label, () => choose(key)).dataset.key = key
options.forEach(
  (id, j) =>
    ($(id).onclick = () => {
      pane = j
      layout()
    }),
)
$('reveal').onclick = () => {
  blind = !blind
  layout()
}
v.onplay = () => {
  $('play').textContent = '暂停'
  cancelAnimationFrame(timer)
  refresh()
}
v.onpause = () => {
  $('play').textContent = '播放'
  cancelAnimationFrame(timer)
  show(Math.floor(v.currentTime * 30 + 0.001))
}
v.onended = () => show(clips[active][1] - 1)
v.onerror = () => {
  $('error').textContent = '未能解码，请确认影片目录完整或单开影片。'
}
v.onclick = $('play').onclick = toggle
$('restart').onclick = () => {
  v.currentTime = 0
  play()
}
$('back').onclick = () => stop(frame - 1)
$('forward').onclick = () => stop(frame + 1)
seek.oninput = () => stop(+seek.value)
$('rate').onchange = () => (v.defaultPlaybackRate = v.playbackRate = +$('rate').value)
$('loop').onchange = () => (v.loop = $('loop').checked)
$('mute').onclick = () => {
  v.muted = !v.muted
  $('mute').textContent = v.muted ? '打开声音' : '静音'
}
$('zoom').onchange = window.onresize = layout
$('full').onclick = () =>
  document.fullscreenElement
    ? document.exitFullscreen()
    : $('theater').requestFullscreen
      ? $('theater').requestFullscreen()
      : v.webkitEnterFullscreen
        ? v.webkitEnterFullscreen()
        : $('source').click()
document.onfullscreenchange = () => {
  $('full').textContent = document.fullscreenElement ? '退出全屏' : '全屏'
  layout()
}
document.onkeydown = (e) => {
  if (e.target.matches('input,select,button,a,summary') || e.ctrlKey || e.metaKey || e.altKey) return
  if (e.code === 'Space') {
    e.preventDefault()
    toggle()
  } else if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') {
    e.preventDefault()
    stop(frame + (e.code === 'ArrowLeft' ? -1 : 1))
  }
}
function plates(id, list) {
  for (const [file, label] of list) {
    const a = document.createElement('a'),
      img = new Image(),
      span = document.createElement('span')
    img.src = a.href = file + '.png'
    img.alt = ''
    img.loading = 'lazy'
    span.textContent = label
    a.append(img, span)
    $(id).append(a)
  }
}
plates('plates', [
  ['fitting', '三套造型 · 回灯渡'],
  ['model/board', '三面与七姿'],
  ['hand/board', '童手与袖口'],
  ['model/expressions', '八种表情'],
  ['sequence', '跑停与蹭手'],
  ['audit', '旧新原格'],
  ['adult/board', '晚娘 · 头颈稳定性'],
  ['adult/greet', '晚娘 · 招呼'],
  ['hand/motion', '翻掌与让腕'],
  ['repair/board', '阿禾 · 收势返修'],
  ['print', '手势与剪影'],
])
plates('routes', [
  ['rig/board', '程序骨骼'],
  ['keys/board', '整姿与补间'],
  ['cels/board', '逐帧原画'],
  ['keys/detail', '关键姿势 · 袖口'],
  ['rig/atlas', '程序骨骼 · 原格'],
  ['keys/atlas', '关键姿势 · 原格'],
  ['cels/atlas', '逐帧 · 原格'],
])
choose('play')
