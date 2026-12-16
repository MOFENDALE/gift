'use strict'
const el = (id) => document.getElementById(id)
const v = el('movie'),
  canvas = el('layer'),
  ctx = canvas.getContext('2d'),
  range = el('time'),
  mode = el('mode'),
  actor = el('actor')
// 名称、帧数、帧率、原格窗口、演员、动作断点
const clips = {
  bridge: [
    '桥上遇见你',
    480,
    30,
    [0, 0, 960, 540],
    ['grip', 'mom', 'kid', 'bridge'],
    {
      0: '同行',
      90: '发现',
      128: '牵手',
      145: '娘！',
      184: '指狮',
      212: '对视',
      260: '松手',
      306: '藏',
      345: '探头',
      375: '挥手',
      432: '拜年',
    },
  ],
  garden: [
    '醒狮常态',
    1080,
    30,
    [160, 104, 640, 360],
    ['garden'],
    {
      0: '歇息',
      66: '听铃',
      155: '换掌',
      226: '试球',
      337: '伸懒腰',
      447: '追球',
      506: '落掌',
      544: '侧听',
      700: '逗球',
      803: '蹦喜',
      960: '让球',
    },
  ],
  wave: [
    '转身 · 30',
    150,
    30,
    [0, 0, 480, 270],
    ['wave'],
    {
      0: '侧身',
      8: '察觉',
      20: '提跟',
      36: '接重',
      55: '补步',
      74: '翻腕',
      86: '展掌',
      95: '招呼',
      116: '还手',
    },
  ],
  wave24: [
    '转身 · 24',
    120,
    24,
    [0, 0, 480, 270],
    ['wave24'],
    { 0: '侧身', 16: '提跟', 44: '补步', 60: '翻腕', 69: '展掌', 76: '招呼', 93: '还手' },
  ],
  old: [
    'V2.6 · 24',
    96,
    24,
    [0, 0, 480, 270],
    [],
    { 0: '侧身', 26: '转胸', 41: '展掌', 58: '招呼', 76: '还手' },
  ],
  walk: [
    '母女走停',
    195,
    30,
    [40, 116, 512, 288],
    ['grip', 'mom', 'kid'],
    { 0: '牵手', 56: '迈步', 90: '看见', 116: '孩子停', 126: '母亲收步', 145: '呼唤', 184: '指狮' },
  ],
  gate: [
    '开门迎狮',
    210,
    30,
    [0, 0, 960, 540],
    ['elder', 'gate'],
    { 0: '等门', 25: '扣住', 52: '后退', 70: '认出', 110: '招呼', 128: '走近', 175: '回礼' },
  ],
}
const label = {
  mom: '林晚娘',
  kid: '阿禾',
  grip: '合握',
  elder: '沈阿婆',
  bridge: '桥上狮',
  garden: '独玩狮',
  gate: '门前狮',
  wave: '转身 30',
  wave24: '转身 24',
}
const cache = new Map(),
  stats = { peak: 0, late: 0, last: -1, shown: 0 }
let key,
  n,
  fps,
  box,
  layers,
  frame = 0,
  playing = false,
  resume = false,
  start = 0,
  origin = 0,
  request = 0,
  revision = 0
function tabs(id, items, fn) {
  const bar = el(id)
  bar.replaceChildren()
  for (const [name, title] of Object.entries(items)) {
    const b = document.createElement('button')
    b.textContent = title
    b.dataset.key = name
    b.onclick = () => {
      for (const a of bar.children) a.setAttribute('aria-pressed', a === b)
      fn(name, title)
    }
    bar.append(b)
  }
}
function drop() {
  revision++
  cache.clear()
  ctx.clearRect(0, 0, canvas.width, canvas.height)
  stats.last = -1
}
function shard(k, j) {
  const url = `pages/${k}/${j}.webp`
  if (!cache.has(url)) {
    const img = new Image()
    img.src = url
    const page = { img, j, bytes: pages[k].p[j][2], ready: false }
    cache.set(url, page)
    page.wait = img
      .decode()
      .then(() => (page.ready = true))
      .catch(() => {
        if (cache.get(url) === page) el('notice').textContent = '未能读取 ' + url
      })
    stats.peak = Math.max(
      stats.peak,
      [...cache.values()].reduce((a, b) => a + b.bytes, 0),
    )
  }
  return cache.get(url)
}
function render(f) {
  const token = ++revision,
    j = Math.floor(f / 30)
  const wrap = el('loop').checked && (j + 1) * 30 >= n
  for (const [url, p] of cache)
    if (
      !(wrap && p.j === 0) &&
      (p.j < j || p.j > j + 1 || (f >= pages.grip.s.length && url.startsWith('pages/grip/')))
    )
      cache.delete(url)
  // 末页预读首格。合握在后半段为空，不能只从当前可见演员找下一页。
  if (wrap) for (const k of layers) if (!actor.value || k === actor.value) shard(k, 0)
  let stack = layers.filter((k) => (!actor.value || actor.value === k) && pages[k].s[f])
  if (f >= 270 && f < 354 && stack.includes('mom') && stack.includes('kid'))
    stack = ['kid', 'mom', ...stack.filter((k) => k !== 'mom' && k !== 'kid')]
  const tiles = stack.map((k) => {
    const { p, s } = pages[k],
      [w, h] = p[j],
      [i, x, y] = s[f],
      piece = shard(k, j)
    if (p[j + 1] && (j + 1) * 30 < n) shard(k, j + 1)
    return [piece, (i % 6) * w, Math.floor(i / 6) * h, w, h, x - box[0], y - box[1], w, h]
  })
  function paint() {
    if (token !== revision) return
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    for (const [p, ...args] of tiles) if (p.ready) ctx.drawImage(p.img, ...args)
    if (mode.value === 'ink') {
      ctx.globalCompositeOperation = 'source-in'
      ctx.fillStyle = 'black'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      ctx.globalCompositeOperation = 'source-over'
    }
    stats.last = f
    stats.shown++
  }
  const pending = tiles.filter(([p]) => !p.ready)
  if (!pending.length) paint()
  else {
    if (playing) stats.late++
    Promise.all(pending.map(([p]) => p.wait)).then(paint)
  }
}
function display(f, force = false) {
  f = Math.min(n - 1, Math.max(0, f))
  if (frame === f && !force) return
  frame = f
  range.value = f
  el('clock').value = `F${String(f).padStart(3, '0')} / ${n - 1}　${(f / fps).toFixed(2)} / ${n / fps} 秒`
  if (mode.value !== 'film') render(f)
}
function pause() {
  playing = false
  cancelAnimationFrame(request)
  v.pause()
  el('play').textContent = '播放'
}
function tick(now) {
  if (!playing) return
  if (mode.value === 'film') display(Math.floor(v.currentTime * fps + 0.0001))
  else {
    const at = origin + Math.floor((Math.max(0, now - start) * fps * Number(el('speed').value)) / 1000)
    if (at >= n && !el('loop').checked) {
      display(n - 1)
      pause()
      return
    }
    display(at % n)
  }
  request = requestAnimationFrame(tick)
}
function seek(f) {
  pause()
  display(Number(f), true)
  if (mode.value === 'film') v.currentTime = (frame + 0.15) / fps
}
function play() {
  if (playing) return
  if (frame === n - 1) seek(0)
  playing = true
  el('play').textContent = '暂停'
  origin = frame
  start = performance.now()
  if (mode.value === 'film') {
    v.playbackRate = Number(el('speed').value)
    v.play().catch((e) => {
      if (e.name !== 'AbortError') {
        pause()
        el('notice').textContent = '浏览器不能播放，请打开原片。'
      }
    })
  }
  request = requestAnimationFrame(tick)
}
function zoom() {
  const z = Number(el('zoom').value)
  for (const node of [v, canvas]) node.style.width = z ? box[2] * z + 'px' : '100%'
  el('stage').scrollLeft = Math.max(0, (box[2] * z - el('stage').clientWidth) / 2)
}
function waterMode() {
  canvas.className = mode.value === 'live' && !el('ripple').checked ? 'still' : mode.value
}
el('ripple').onchange = waterMode
function switchLayer() {
  const active = playing
  pause()
  drop()
  const film = mode.value === 'film'
  v.hidden = !film
  canvas.hidden = film
  el('water').hidden = mode.value !== 'live'
  waterMode()
  actor.hidden = film || layers.length <= 1
  seek(frame)
  if (active) play()
}
function choose(k) {
  pause()
  drop()
  key = k
  let title, marks
  ;[title, n, fps, box, layers, marks] = clips[k]
  el('water').hidden = true
  mode.querySelector('[value=live]').disabled = k !== 'bridge'
  mode.value = 'film'
  mode.disabled = !layers.length
  actor.replaceChildren(new Option('全部角色', ''), ...layers.map((k) => new Option(label[k], k)))
  v.hidden = false
  actor.hidden = canvas.hidden = true
  canvas.width = box[2]
  canvas.height = box[3]
  ctx.imageSmoothingEnabled = false
  range.max = n - 1
  el('notice').textContent = ''
  el('info').textContent =
    title +
    '　·　' +
    fps +
    ' fps　·　' +
    box[2] +
    ' × ' +
    box[3] +
    ' 原格' +
    (k === 'old' ? '　历史片仅看合景' : '')
  v.poster = k === 'bridge' ? 'world.png' : k === 'garden' ? 'garden.png' : ''
  v.src = k === 'old' ? '../v26/film/wave.mp4' : `film/${k}.mp4`
  el('raw').href = v.src
  tabs('marks', marks, seek)
  zoom()
  display(0, true)
}
el('play').onclick = () => (playing ? pause() : play())
el('again').onclick = () => {
  seek(0)
  play()
}
v.onclick = canvas.onclick = el('play').onclick
v.onerror = () => {
  el('notice').textContent = '未能解码视频，请检查文件或切到透明角色。'
  if (mode.value === 'film') pause()
}
v.onended = () => {
  if (mode.value !== 'film') return
  display(n - 1)
  pause()
}
el('prev').onclick = () => seek(frame - 1)
el('next').onclick = () => seek(frame + 1)
range.oninput = () => seek(range.value)
el('loop').onchange = () => (v.loop = el('loop').checked)
el('speed').onchange = () => {
  if (playing) {
    pause()
    play()
  }
}
mode.onchange = actor.onchange = switchLayer
el('zoom').onchange = zoom
function visibility() {
  if (document.hidden) {
    resume = playing
    pause()
  } else if (resume) {
    resume = false
    play()
  }
}
document.addEventListener('visibilitychange', visibility)
window.addEventListener('pagehide', () => {
  pause()
  drop()
})
window.addEventListener('pageshow', (e) => {
  if (e.persisted) display(frame, true)
})
tabs('clips', Object.fromEntries(Object.entries(clips).map(([k, a]) => [k, a[0]])), choose)
for (const b of document.querySelectorAll('[data-film]'))
  b.onclick = () => {
    el('clips').querySelector(`[data-key="${b.dataset.film}"]`).click()
    play()
    el('stage').scrollIntoView()
  }
el('clips').firstChild.click()
tabs(
  'boards',
  {
    'ratios.png': '三代比例',
    'sizes.png': '狮子五档',
    'world.png': '全家福',
    'mom/board.png': '转面',
    'mom/keys.png': '牵手与松握',
    'wave/board.png': '新旧招手',
    'elder/board.png': '推门',
    'lion/original.png': '原狮动作',
    'details.png': '步态与剪影',
    'sampling.png': '采样对照',
  },
  (src, t) => {
    el('sheet').src = el('original').href = src
    el('sheet').alt = t
    el('sheets').scrollTo(0, 0)
  },
)
el('boards').firstChild.click()
tabs(
  'widths',
  { 360: '360 px', 390: '390 px', 430: '430 px' },
  (w) => (el('phone').querySelector('img').style.width = w + 'px'),
)
el('widths').children[1].click()
for (const [k, { stats: s, s: shots }] of Object.entries(pages)) {
  let row = el('counts').insertRow()
  for (const cell of [label[k], shots.length, s[0], s[2][0] + ' 帧', (s[6] / 1048576).toFixed(2) + ' MiB'])
    row.insertCell().textContent = cell
}
el('bench').textContent = measurement
