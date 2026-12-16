'use strict'
const $ = (id) => document.getElementById(id),
  v = $('movie'),
  seek = $('seek'),
  win = $('window')
const first = {
  0: '过桥',
  38: '先看见',
  57: '停脚',
  70: '牵高',
  77: '母亲俯身',
  101: '快看',
  116: '回头确认',
  139: '歪头',
}
const story = { ...first, 165: '松握', 216: '藏起来', 241: '再探头', 281: '招呼', 319: '拜年', 346: '笑开' }
const clips = {
  bridge: ['完整短片', 360, 960, story, '12 秒 · 阿禾停下，林晚娘才收住脚步。再看阿禾躲起来以后，谁先找谁。'],
  core: ['核心 5 秒', 150, 960, first, '从牵手走来，到小狮子听见动静。原版狮全格 192 → 250，未换脸。'],
  compare: [
    '新旧同看',
    360,
    1440,
    story,
    '左边 V2.7 依剧情对齐，右边 V2.8 原速。比较姿态和注意力，不用左栏判断速度。',
  ],
  old: [
    'V2.7 原速',
    480,
    960,
    { 0: '过桥', 90: '发现', 128: '拉住', 184: '指向', 236: '歪头', 306: '藏身', 375: '招呼', 432: '还礼' },
    '上一版 16 秒原片，未改时序。',
    'bridge',
  ],
  precision: [
    '高清三栏',
    402,
    1536,
    { 0: '呼吸与歪头', 110: '合帘', 135: '探掌', 225: '扑球', 281: '接重', 321: '抬头 · 小步 · 摆尾' },
    '四段连续取样，左 A 原格、中 B 保形、右 C 加针。片内 F 号是 V2.7 常态原谱，时间条为本片帧号。',
  ],
  plain: ['纯色全片', 360, 960, story, '与正片同一批演员。拿掉灯池和环境，看剪影、脚底与前后遮挡。'],
  pair: ['牵手走停', 150, 448, first, '5 秒 · 母女近窗，童腕先沉，再向右上提。'],
  body: [
    '人体动态稿',
    576,
    960,
    Object.fromEntries(
      '自然站 放松站 单脚承重 呼吸 正常走 缓行 起步 减速 停步 低头 转头 转向 回身 抬手 招手 牵手 被拉 俯身'
        .split(' ')
        .map((v, i) => [i * 32, v]),
    ),
    '18 段独立练习，每段 32 帧。金点是按身体分区估算的重心。',
  ],
  walk: [
    '晚娘步态',
    32,
    480,
    { 0: '接跟', 3: '下沉', 8: '过脚', 12: '推起', 16: '换撑' },
    '定机跟拍一个步态周期，建议循环。世界足印见制作说明。',
  ],
  wave: [
    '回身招手',
    150,
    480,
    { 0: '侧立', 5: '眼先动', 32: '接重', 55: '追步', 75: '腕过平', 86: '亮掌', 93: '回勾', 122: '收腕' },
    '5 秒 · 看脚、肩、肘、腕与指尖是否依次接上。',
  ],
  oldwave: [
    '旧版招手',
    150,
    480,
    { 0: '侧立', 32: '接重', 55: '追步', 75: '过平', 86: '展掌', 122: '收腕' },
    'V2.7 招手原片。',
    'wave',
  ],
  gate: [
    '阿婆迎狮',
    210,
    960,
    { 0: '门外有响', 20: '扶门', 64: '门停', 72: '认出来了', 110: '第一招', 137: '第二招', 184: '躬身迎接' },
    '7 秒 · 先看手随门走，再看手放开时身体如何稳住。',
  ],
  oldgate: [
    '旧版应门',
    210,
    960,
    { 0: '扶门前', 64: '门边', 110: '迎狮', 146: '还礼' },
    'V2.7 应门原片。',
    'gate',
  ],
}
let active,
  frame = 0,
  timer
function button(parent, label, click) {
  const b = document.createElement('button')
  b.textContent = label
  b.onclick = click
  $(parent).append(b)
  return b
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
  v.removeAttribute('poster')
  show(f)
  v.currentTime = (frame + 0.25) / 30
}
function refresh() {
  if (!v.paused) {
    show(Math.floor(v.currentTime * 30 + 0.001))
    timer = requestAnimationFrame(refresh)
  }
}
async function play() {
  try {
    await v.play()
  } catch (e) {
    if (e.name !== 'AbortError') $('error').textContent = '播放失败，可点「单开影片」用本地播放器打开。'
  }
}
function toggle() {
  if (v.paused) play()
  else v.pause()
}
function zoom() {
  const k = +$('zoom').value
  win.style.setProperty('--size', clips[active][2] * k + 'px')
  win.classList.toggle('zoom', !!k)
  win.scrollLeft = (win.scrollWidth - win.clientWidth) / 2
  win.scrollTop = (win.scrollHeight - win.clientHeight) / 2
}
function choose(key) {
  const [label, n, , marks, note, old] = clips[key]
  v.pause()
  active = key
  $('error').textContent = ''
  v.removeAttribute('poster')
  if (key === 'bridge') v.poster = 'meeting.png'
  v.src = (old ? '../v27/' : '') + 'film/' + (old || key) + '.mp4'
  v.setAttribute('aria-label', label)
  $('source').href = v.src
  v.playbackRate = +$('rate').value
  seek.max = n - 1
  show(0)
  if (key === 'bridge') $('pos').value = '封面'
  $('notes').textContent = note
  $('marks').replaceChildren()
  for (const [f, title] of Object.entries(marks)) button('marks', title, () => stop(+f))
  for (const b of document.querySelectorAll('[data-key]'))
    b.setAttribute('aria-pressed', b.dataset.key === key)
  $('zoom').value = 0
  zoom()
}
for (const [i, k] of Object.keys(clips).entries())
  button(i < 5 ? 'films' : 'more', clips[k][0], () => {
    choose(k)
    if (i >= 5) $('theater').scrollIntoView({ block: 'nearest' })
  }).dataset.key = k
v.onplay = () => {
  v.removeAttribute('poster')
  $('play').textContent = '暂停'
  cancelAnimationFrame(timer)
  refresh()
}
v.onpause = () => {
  $('play').textContent = '播放'
  cancelAnimationFrame(timer)
}
v.onended = () => show(clips[active][1] - 1)
v.onerror = () => {
  $('error').textContent = '无法打开此片，请确认影片目录完整。'
}
v.onloadedmetadata = () => {
  v.playbackRate = +$('rate').value
  zoom()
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
$('repeat').onchange = () => (v.loop = $('repeat').checked)
$('zoom').onchange = zoom
$('full').onclick = async () => {
  if (document.fullscreenElement) await document.exitFullscreen()
  else if ($('theater').requestFullscreen) await $('theater').requestFullscreen()
  else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen()
  else $('source').click()
}
document.onfullscreenchange = () => {
  $('full').textContent = document.fullscreenElement ? '退出全屏' : '全屏'
  zoom()
}
document.onkeydown = (e) => {
  if (e.target.matches('input,select,button,a') || e.ctrlKey || e.metaKey || e.altKey) return
  if (e.code === 'Space') {
    e.preventDefault()
    toggle()
  } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault()
    stop(frame + (e.key === 'ArrowRight' ? 1 : -1))
  }
}
document.onvisibilitychange = () => {
  if (document.hidden) v.pause()
}
function plates(id, items) {
  for (const [file, title] of items) {
    const a = document.createElement('a'),
      img = new Image(),
      text = document.createElement('span')
    img.src = a.href = file + '.png'
    img.loading = 'lazy'
    img.alt = ''
    text.textContent = title
    a.append(img, text)
    $(id).append(a)
  }
}
plates('people', [
  ['meeting', '桥上遇见你 · 原格'],
  ['weight', '牵引与剪影'],
  ['expressions', '三代人的眼神与表情'],
  ['palm/board', '十五种手势'],
  ['palm/contact', '翻掌、收腕与放手'],
  ['wave/body', '转身与承重'],
  ['kid/body', '阿禾 · 动态稿'],
  ['kid/board', '阿禾 · 着装'],
  ['elder/body', '沈阿婆 · 动态稿'],
  ['elder/board', '沈阿婆 · 迎狮'],
  ['elder/wrist', '门棱与掌心'],
  ['elder/expressions', '认出它以后'],
  ['phone', '手机宽度预览'],
])
plates('lions', [
  ['fine/board', '五姿 · 同源三档'],
  ['fine/face', '眼帘与笑口'],
  ['fine/zoom', '绒束与织纹'],
  ['same', '五姿 · 放回灯下'],
  ['sampling', '原粒与不同采样'],
  ['fine/phone', '390 像素宽度'],
])
choose('bridge')
