'use strict'
const $ = (id) => document.getElementById(id)
function options(id, items, choose, first = 0) {
  const bar = $(id)
  bar.replaceChildren()
  items.forEach((label, i) => {
    const b = document.createElement('button')
    b.textContent = label
    b.onclick = () => {
      for (const node of bar.children) node.setAttribute('aria-pressed', String(node === b))
      choose(i)
    }
    bar.append(b)
  })
  if (first >= 0) bar.children[first].click()
}
const v = $('film'),
  time = $('time'),
  clips = [
    ['idle', '晚娘 · 待机', 96, { 24: '眨眼', 31: '偏头', 58: '回望' }],
    ['wave', '转身招手', 96, { 6: '听声', 35: '横腕', 43: '露拇', 49: '展掌', 58: '回勾', 87: '落手' }],
    ['pair', '母女牵手', 120, { 40: '发现', 48: '停步', 69: '牵高', 79: '低看', 96: '指向', 104: '望狮' }],
    ['gate', '阿婆开门', 96, { 16: '触门', 29: '推让', 48: '见狮', 71: '亮掌', 79: '招呼', 95: '弯迎' }],
  ]
let count,
  pos = 0,
  rate = 1
function show(f) {
  pos = Math.min(count - 1, Math.max(0, f))
  time.value = pos
  $('frame').value = `F${String(pos).padStart(3, '0')} / ${count - 1}`
}
function jump(f) {
  v.pause()
  show(f)
  v.currentTime = (pos + 0.25) / 24
}
function toggle() {
  if (v.paused) v.play().catch(() => {})
  else v.pause()
}
v.onclick = toggle
$('go').onclick = toggle
v.onplay = () => {
  $('go').textContent = '暂停'
}
v.onpause = () => {
  $('go').textContent = '播放'
}
v.onended = () => show(count - 1)
function tick() {
  if (!v.paused) show(Math.floor(v.currentTime * 24))
  requestAnimationFrame(tick)
}
tick()
time.oninput = () => jump(+time.value)
$('next').onclick = () => jump(pos + 1)
$('prev').onclick = () => jump(pos - 1)
$('again').onclick = () => {
  jump(0)
  toggle()
}
$('half').onclick = () => {
  v.playbackRate = rate = rate === 1 ? 0.5 : 1
  $('half').setAttribute('aria-pressed', String(rate === 0.5))
}
$('loop').onclick = () => {
  $('loop').setAttribute('aria-pressed', String((v.loop = !v.loop)))
}
document.addEventListener('keydown', (e) => {
  if (
    e.target === time ||
    !['ArrowLeft', 'ArrowRight'].includes(e.key) ||
    $('play').getBoundingClientRect().bottom < 0 ||
    v.getBoundingClientRect().top > innerHeight
  )
    return
  e.preventDefault()
  jump(pos + (e.key === 'ArrowRight' ? 1 : -1))
})
options(
  'clips',
  clips.map((x) => x[1]),
  (i) => {
    v.pause()
    const [name, , n, marks] = clips[i]
    time.max = (count = n) - 1
    show(0)
    v.defaultPlaybackRate = rate
    v.src = $('save').href = `film/${name}.mp4`
    v.playbackRate = rate
    options('marks', Object.values(marks), (j) => jump(+Object.keys(marks)[j]), -1)
  },
  2,
)
$('reveal').onclick = () => {
  const b = $('reveal')
  $('answer').hidden = !$('answer').hidden
  b.textContent = $('answer').hidden ? '看比例' : '隐藏比例'
  b.setAttribute('aria-expanded', String(!$('answer').hidden))
}
for (const [key, label, poses, tags] of [
  [
    'lin',
    '林晚娘　／　三十二岁',
    'front three side back down wave offer bend',
    '自然 右斜 侧身 背面 低看 招手 递手 迎狮',
  ],
  [
    'he',
    '阿禾　／　七岁',
    'stand stop look tug point hide peek wave',
    '站立 停步 抬头 牵手 指向 躲藏 探头 挥手',
  ],
  [
    'shen',
    '沈阿婆　／　七十二岁',
    'stand hold push lean see wave smile bend',
    '站立 扶门 推门 前倾 见狮 招手 微笑 迎接',
  ],
]) {
  $('actors').insertAdjacentHTML(
    'beforeend',
    `<article><h3>${label}</h3><a href="${key}/board.png"><img src="${key}/board.png" alt="${label}八姿"></a><div class="actor">${poses
      .split(' ')
      .map(
        (p, i) =>
          `<a class="raw" href="${key}/${p}.png"><img alt="" src="${key}/${p}.png">${tags.split(' ')[i]}</a>`,
      )
      .join('')}</div></article>`,
  )
}
const sheets = {
  新旧同高: 'compare',
  五官与表情: 'portrait/expressions',
  发髻与转面: 'portrait/board',
  手部: 'palm/board',
  动作取格: 'motion',
  身段与材质: 'craft',
  三档精度: 'density',
  研究板: 'study/board',
  '160 格': 'lin/160',
  '240 格': 'lin/B',
  '320 格': 'lin/320',
  'A 稿': 'lin/A',
  'C 稿': 'lin/C',
}
options('sheets', Object.keys(sheets), (i) => {
  const p = $('plate')
  p.alt = Object.keys(sheets)[i]
  p.src = $('raw').href = Object.values(sheets)[i] + '.png'
  options(
    'zoom',
    ['适宽', '原生', '2×', '4×'],
    (j) => {
      p.style.width = j ? `${p.naturalWidth * 2 ** (j - 1)}px` : '100%'
      p.parentElement.parentElement.scrollTo(0, 0)
    },
    0,
  )
  if (i >= 8)
    p.onload = () => {
      p.onload = null
      $('zoom').children[2].click()
    }
  else p.onload = null
})
for (const [key, name] of Object.entries({
  world: '桥上合影',
  visit: '林晚娘 · 伸掌',
  child: '阿禾 · 就在那里',
  elder: '沈阿婆 · 迎客',
  bridge: '平安桥 · 牵手',
  door: '门前 · 一盏暖灯',
}))
  $('scenes').insertAdjacentHTML(
    'beforeend',
    `<figure><a href="${key}.png"><img src="${key}.png" alt="${name}"></a><figcaption>${name}</figcaption></figure>`,
  )
options(
  'sizes',
  ['360 px', '390 px', '430 px'],
  (i) => (document.querySelector('.phone').style.width = [360, 390, 430][i] + 'px'),
  1,
)
