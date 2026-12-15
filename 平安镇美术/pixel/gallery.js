const $ = (id) => document.getElementById(id)
const stage = $('screen'),
  ctx = stage.getContext('2d'),
  pad = (f) => String(f).padStart(3, '0')
const names = {
  lion: ['小狮子与绣球', '耳动，眼追，试爪。F146 先着一掌，F151 压肩，F201 偷看一眼。'],
  door: ['外婆开门', 'F022 指尖扣住门棱，F056 让出门口，F091 掌心朝向小狮。'],
  pair: ['娘，快看', 'F036 阿禾刹住，F046 母亲收步，F061 拉手，F106 指向桥头。'],
  turn: ['换脚转身', '看后脑遮住脸颊、四掌交接和尾根。独立转向试验。'],
  face: ['眉眼与叩口', 'F009 合眼，F023 快张，F038 慢张，F052 笑闭。面部单独试验。'],
  wave: ['翻掌招手', 'F081 肘先抬，F085 侧掌，F091 露掌，F102 轻招，F118 放松。'],
  grip: ['母女牵手', 'F048 握紧，F061 手腕抬高，F065 前臂跟上。看拇指与孩子回握的小手。'],
  point: ['阿禾指向', 'F093 握拳，F098 提腕，F102 展指，F106 指到，F115 稍松。'],
}
function buttons(box, entries, action) {
  for (const [key, label] of entries) {
    const b = document.createElement('button')
    b.textContent = label
    b.dataset.key = key
    b.onclick = () => action(key)
    $(box).append(b)
  }
}
function active(box, key) {
  for (const b of $(box).children) b.setAttribute('aria-pressed', String(b.dataset.key === key))
}
function showAtlas(box, items) {
  for (const [src, note] of items) {
    const figure = document.createElement('figure'),
      a = document.createElement('a'),
      img = new Image(),
      caption = document.createElement('figcaption')
    img.loading = 'lazy'
    img.src = a.href = src
    img.alt = caption.textContent = note
    a.append(img)
    figure.append(a, caption)
    $(box).append(figure)
  }
}
showAtlas('local', [
  ['focus.png', '三段剧情与两次试验 · 原稿在左，精修在右'],
  ['face/structure.png', '白绒覆根 · 十五相开合'],
  ['face/states.png', '同光同角 · 三案十态'],
  ['face/compare.gif', '闭眼三案 · 同步回放'],
  ['face/beat.gif', '同拍叩口'],
  ['turn/blink.png', '六个角度 · 压帘与露瞳'],
  ['door/revision.png', '从握门到招呼 · 掌根和袖口'],
  ['pair/revision.png', '一松一紧 · 小手回扣与展指'],
  ['hands/anatomy.png', '手部的厚度与遮挡'],
  ['hands/motion.png', '袖口翻转 · 三档同拍'],
  ['hands/phone.png', '同高三案 · 口袋尺寸'],
  ['hands/density.png', '沈阿婆 · 同姿三档精度'],
])
showAtlas('versions', [
  ['reference/board.png', '原版四帧与演员原格'],
  ['compare/lion.png', '七个动作 · 原片、灰模、上色和新稿'],
  ['compare/angles.png', '正、斜、侧与片尾插画'],
  ['compare/people.png', '三代人 · 从原片到三档新稿'],
])
showAtlas('cast', [
  ['lion/density.png', '同姿三档 · 镜心、绒边、前掌与手机缩览'],
  ['lion/outline.png', '同姿叠影 · 先看外轮廓，再看负形'],
  ['turn/board.png', '八方向和十六姿'],
  ['face/board.png', '十种表情'],
  ['face/eyes.png', '眉眼十二式'],
  ['face/mouth.png', '叩口八式'],
  ['lion/rough.png', '动作垫稿 · 肩胯和支撑线'],
  ['lion/revision.png', '翻掌、远掌与转面返修'],
])
showAtlas('family', [
  ['door/board.png', '沈阿婆 · 三案、转面与表情'],
  ['pair/board.png', '林晚娘与阿禾 · 三案与表情'],
  ['hands/board.png', '掌中二十四式 · 近景原格'],
  ['hands/compare.png', '旧案 · 2.2 与 2.3 的手肘袖'],
  ['door/keys.png', '开门与松指'],
  ['door/cuff.png', '旧案 · 斜袖返修前后'],
  ['door/shift.png', '旧案 · 双支撑、落肘与斜袖过渡'],
  ['pair/turn.png', '远眼收窄与耳坠过位'],
  ['pair/keys.png', '牵手、停步与指向'],
  ['hands/evidence.jpg', '旧片手部实证'],
])
function density(k) {
  active('density', k)
  $('world').src = $('street').href = `lion/${k}-street.png`
  $('native').href = k === 'A' ? 'reference/A217.png' : `lion/${k}.png`
}
buttons(
  'density',
  [
    ['A', 'A · 192'],
    ['B', 'B · 240'],
    ['C', 'C · 320'],
  ],
  density,
)
density('B')
// 对照使用无损片场帧，不受 H.264 定位取整的影响。
function match() {
  const [a, b] = [
    [217, 84],
    [238, 146],
    [260, 201],
    [324, 69],
  ][+$('pose').value]
  $('old').src = $('original').href = `reference/F${a}.png`
  $('modern').src = `film/match${a}.png`
  $('oldLabel').textContent = `V2.1　原片    F${a}`
  $('newLabel').textContent = `V2.3.1　${a === 324 ? '开门' : '绣球'}    F${pad(b)}`
}
$('pose').onchange = match
match()
let key = '',
  art,
  frame = 0,
  run = 0,
  origin = 0,
  prior = false,
  request = 0
function render(f) {
  if (!art) return
  const m = $('mode').value,
    solo = m !== 'scene',
    { parent = key, start = 0, rect = [0, 0, 480, 270] } = films[key]
  frame = Math.max(0, Math.min(+$('scrub').max, f))
  const clock = start + frame,
    [x, y, w, h] = rect
  const n = (prior ? v23[parent] : films[parent].layers)[+solo][clock]
  ctx.clearRect(0, 0, w, h)
  if (!solo) ctx.drawImage(prior && parent === 'pair' ? art[3] : art[0], x, y, w, h, 0, 0, w, h)
  ctx.drawImage(art[prior ? 2 : 1], (n % 10) * 480 + x, Math.floor(n / 10) * 270 + y, w, h, 0, 0, w, h)
  if (m === 'shadow') {
    ctx.globalCompositeOperation = 'source-in'
    ctx.fillStyle = '#090a11'
    ctx.fillRect(0, 0, w, h)
    ctx.globalCompositeOperation = 'source-over'
  }
  stage.style.background = m === 'shadow' ? '#ffedcd' : m === 'actor' ? '#485569' : 'transparent'
  $('scrub').value = frame
  $('counter').value = `F${pad(clock)} / ${pad(start + +$('scrub').max)}  ${(clock / 30).toFixed(2)}s`
  for (const el of $('markers').children) el.classList.toggle('current', +el.dataset.key === clock)
}
function stop() {
  cancelAnimationFrame(run)
  run = 0
  $('go').textContent = frame === +$('scrub').max ? '重播' : '播放'
}
function jump(f) {
  render(f)
  stop()
}
function tick(now) {
  const f = Math.floor((now - origin) * 0.03 * +$('speed').value)
  if (f !== frame) render(f)
  if (f >= +$('scrub').max) return stop()
  run = requestAnimationFrame(tick)
}
function play() {
  if (!art) return
  if (run) return stop()
  if (frame === +$('scrub').max) render(0)
  origin = performance.now() - frame / (0.03 * +$('speed').value)
  $('go').textContent = '暂停'
  run = requestAnimationFrame(tick)
}
function version(old) {
  prior = old
  $('prior').setAttribute('aria-pressed', String(old))
  $('new').setAttribute('aria-pressed', String(!old))
  const parent = films[key].parent || key
  $('solo').href = `film/${old ? 'v23/' : ''}${parent}-actor.webp`
  render(frame)
}
function zoom() {
  const z = +$('zoom').value
  stage.style.width = z ? (z === 390 ? z : (stage.width * z) / 480) + 'px' : ''
}
async function load(k, at = 0) {
  stop()
  const ticket = ++request
  key = k
  frame = at
  art = null
  stage.dataset.ready = ''
  $('go').disabled = true
  $('failure').textContent = ''
  active('reels', k)
  $('title').textContent = names[k][0]
  $('cue').textContent = names[k][1]
  const {
    parent = k,
    start = 0,
    end = films[parent].layers[0].length,
    rect = [0, 0, 480, 270],
    keys,
  } = films[k]
  stage.width = rect[2]
  stage.height = rect[3]
  zoom()
  $('grid').textContent = `${stage.width} × ${stage.height}`
  $('return').hidden = parent === k
  $('return').onclick = () => load(parent, frame + start)
  $('normal').href = `film/${k}.mp4`
  $('slow').href = `film/${k}-half.mp4`
  $('keys').href = `film/${k}-keys.png`
  $('source').href = `${parent}/README.md`
  version(prior)
  $('scrub').max = end - start - 1
  $('markers').replaceChildren()
  buttons(
    'markers',
    [...new Set([...keys, end - 1])].map((f) => [f, 'F' + pad(f)]),
    (f) => jump(f - start),
  )
  try {
    // 只解码当前图层的两版，局部沿用母片，不额外缓存特写图集。
    const suffix = $('mode').value === 'scene' ? 'scene' : 'actor'
    // 旧母女片与换脚片共用桥底，新版只撤去指尖后的雪柱。
    const images = await Promise.all(
      [
        `${parent}.png`,
        `${parent}-${suffix}.webp`,
        `v23/${parent}-${suffix}.webp`,
        ...(parent === 'pair' && suffix === 'scene' ? ['turn.png'] : []),
      ].map(async (file) => {
        const im = new Image()
        im.src = `film/${file}`
        await im.decode()
        return im
      }),
    )
    if (ticket !== request) return
    art = images
    jump(at)
    stage.dataset.ready = k
    $('go').disabled = false
  } catch {
    if (ticket === request) $('failure').textContent = '未能读到图集，请检查 film 文件夹或打开下方原速 MP4。'
  }
}
$('new').onclick = () => version(false)
$('prior').onclick = () => version(true)
buttons(
  'focus',
  [
    ['face:9', '自然闭眼'],
    ['face:52', '开心笑眼'],
    ['lion:151', '接地压帘'],
    ['lion:210', '扑空偷笑'],
    ['turn:81', '转面合眼'],
    ['door:22', '扣门'],
    ['wave:91', '翻掌'],
    ['grip:61', '拉手'],
    ['point:106', '伸指'],
  ],
  (value) => {
    const [k, f] = value.split(':')
    load(k, +f - (films[k].start || 0))
    $('player').scrollIntoView()
  },
)
$('go').onclick = play
$('prev').onclick = () => jump(frame - 1)
$('next').onclick = () => jump(frame + 1)
$('scrub').oninput = (e) => jump(+e.target.value)
$('mode').onchange = () => load(key, frame)
$('zoom').onchange = zoom
$('speed').onchange = () => {
  if (run) origin = performance.now() - frame / (0.03 * +$('speed').value)
}
document.addEventListener('visibilitychange', () => {
  if (document.hidden) stop()
})
buttons(
  'reels',
  Object.entries(names).map(([k, v]) => [k, v[0]]),
  load,
)
// 不在新版首屏同时解码两版旧片。直达历史锚点仍自动就绪。
const archive = new IntersectionObserver(([entry]) => {
  if (entry.isIntersecting) {
    archive.disconnect()
    if (!key) load('lion')
  }
})
archive.observe($('player'))
if (location.hash === '#player') load('lion')
