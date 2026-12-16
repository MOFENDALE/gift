'use strict'
const $ = (id) => document.getElementById(id),
  v = $('movie'),
  seek = $('seek'),
  win = $('window')
const bridge = {0:'上桥',40:'发现',55:'停步',68:'牵高',100:'对望',145:'快看',190:'歪头'}
const touch = {0:'绣球',47:'碰鞋',71:'依偎',98:'松手',165:'蹲下',180:'等一等',189:'贴颊',205:'让腕',220:'笑开',234:'再蹭',252:'离掌',283:'烟花'}
const wave = {0:'侧立',32:'接重',55:'追步',75:'过平',80:'侧掌',86:'亮掌',93:'回勾',122:'收腕'}
const versions = {touch:'touchA',touchA:'touch',bridge:'bridgeA',bridgeA:'bridge'}
const clips = {
  touch:['第一次摸醒狮',300,960,touch,'10 秒 · 阿禾把手停在半空。先看小狮子怎么靠过来，再看她的手肘。'],
  bridge:['桥上遇见你',210,960,bridge,'7 秒 · 故事从这里开始。阿禾先刹住脚，母亲俯身，等她说完再一起望向小狮子。'],
  compare:['人物新旧',210,1600,bridge,'左 V2.8 按事件对齐，右 V2.9 原速。看动作的先后和停留；旧版节奏请看原片。'],
  duet:['醒狮 A / B',510,1512,{0:'看球',100:'探掌',190:'歪头',227:'拨球',310:'小步',399:'贴颊',430:'闭眼',461:'放手'},'17 秒 · 左 A 原格，右 B 细格。两镜连续同拍、同场地裁窗。'],
  turn:['八向转身',240,960,{0:'待机',31:'横走',76:'斜近',106:'过侧',132:'斜远',168:'回望',202:'低头',221:'侧让'},'8 秒 · 看脚尖与胸口的方向，再看转背时耳朵、发饰与脸颊。'],
  hands:['掌颊近看',117,520,{0:'屈膝',25:'停掌',34:'初触',50:'让腕',65:'笑开',79:'再贴',96:'最后一触',97:'分开'},'取自全片 F365–481。白毛从指尖前露出，第二次蹭到掌根。'],
  body:['人体动态线',510,960,{...bridge,281:'缩肩',307:'松握',347:'站定',380:'屈膝',415:'退腕',470:'起身'},'17 秒 · 去掉灯光与衣纹，看母女两条动作线和支撑脚。'],
  wave:['晚娘招手',150,480,wave,'注意左手拇指与掌心方向、袖口内沿，以及落腕前指端如何放松。'],
  gate:['阿婆迎狮',210,960,{0:'听见',24:'扣住门',64:'门停',72:'认出',110:'抬手',128:'招近',184:'还礼'},'7 秒 · 眼睛先认出小狮子，手收一次，等它走近。'],
  touchA:['摸狮 · A',300,960,touch,'与正片同一时序，原版醒狮。'],
  bridgeA:['过桥 · A',210,960,bridge,'与正片同一时序，原版醒狮。'],
  oldwave:['旧版招手',150,480,wave,'V2.8 原片。','wave'],
  old:['旧版过桥',360,960,{0:'过桥',57:'停步',77:'俯身',101:'指向',116:'再回头',139:'回应',242:'探头',280:'招呼'},'V2.8 原速，12 秒。','bridge'],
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
    const current = Math.floor(v.currentTime * 30 + 0.001)
    if (current !== frame) show(current)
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
let resume, continuous = false
$('swap').onclick = () => choose(versions[active], true)
function choose(key, swap = false) {
  if (!swap) continuous = false
  resume = swap ? {frame: v.hasAttribute('poster') ? 220 : frame, playing: !v.paused} : null
  $('swap').hidden = !(key in versions)
  $('swap').textContent = key.endsWith('A') ? '切到 B 细格' : '切到 A 原狮'
  const [label, n, , marks, note, old] = clips[key]
  v.pause()
  active = key
  $('error').textContent = ''
  v.removeAttribute('poster')
  if (!swap && key === 'touch') v.poster = 'cover.png'
  v.src = (old ? '../v28/' : '') + 'film/' + (old || key) + '.mp4'
  v.setAttribute('aria-label', label)
  $('source').href = v.src
  v.playbackRate = +$('rate').value
  seek.max = n - 1
  show(resume?.frame ?? 0)
  if (!swap && key === 'touch') $('pos').value = '封面'
  $('notes').textContent = note
  $('marks').replaceChildren()
  for (const [f, title] of Object.entries(marks)) button('marks', title, () => stop(+f))
  for (const b of document.querySelectorAll('[data-key]'))
    b.setAttribute('aria-pressed', b.dataset.key === key)
  if (!swap) $('zoom').value = 0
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
$('both').onclick = () => {
  $('repeat').checked = v.loop = false
  choose(active.endsWith('A') ? 'bridgeA' : 'bridge')
  continuous = true
  play()
}
v.onended = () => {
  show(clips[active][1] - 1)
  if (continuous) {
    choose(active === 'bridgeA' ? 'touchA' : 'touch')
    play()
  }
}
v.onerror = () => {
  $('error').textContent = '无法打开此片，请确认影片目录完整。'
}
v.onloadedmetadata = () => {
  if (resume) {
    stop(resume.frame)
    if (resume.playing) play()
    resume = null
  }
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
$('repeat').onchange = () => {
  continuous = false
  v.loop = $('repeat').checked
}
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
  ['cover','第一次摸醒狮 · F430'], ['bend','俯身 · 旧片、体块、着装与实景'], ['point','快看 · F145'],
  ['contact','从停掌到离开 · 六组连续帧'], ['expressions','母女的视线与笑容'], ['palm/board','十二式手稿 · 两种表现'],
  ['palm/contact','翻掌 · 64 帧新旧对照'], ['mom/board','林晚娘 · 八向与动态线'], ['mom/keys','牵手、松开与相望'], ['mom/turn','转身与脚印'],
  ['kid/board','阿禾 · 八向与过渡'], ['kid/body','刹步与半蹲'], ['kid/keys','从胆怯到鼓起勇气'], ['kid/expressions','视线与触掌'],
  ['elder','沈阿婆 · 认出来了'], ['night','烟花升起时'], ['small','390 宽 · 关键画面'], ['phone','手机宽度 · 画册排版'],
])
plates('lions', [['fine/board','同源姿态'], ['fine/detail','冠绒、金线与青结'], ['sampling','A、B 与视频回读']])
choose('touch')
