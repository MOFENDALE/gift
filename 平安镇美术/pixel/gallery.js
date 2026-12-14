const $ = (id) => document.getElementById(id)
const stage = $('screen'),
  ctx = stage.getContext('2d'),
  pad = (f) => String(f).padStart(3, '0')
const names = {
  lion: ['小狮子与绣球', '耳动，眼追，试爪。F146 先着一掌，F151 压肩，F201 偷看一眼。'],
  door: ['外婆开门', 'F022 指尖扣住门棱，F056 让出门口，F091 掌心朝向小狮。'],
  pair: ['娘，快看', 'F036 阿禾刹住，F046 母亲收步，F061 拉手，F106 指向桥头。'],
  turn: ['换脚转身', '看后脑遮住脸颊、四掌交接和尾根。独立转向试验。'],
  face: ['眉眼与叩口', 'F009 合眼，F023 快张，F038 慢张，F052 弯眼。面部单独试验。'],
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
  ['hands/board.png', '掌中十六式 · 三档像素簇'],
  ['hands/compare.png', '手、肘、袖近景对照'],
  ['door/keys.png', '开门与松指'],
  ['door/cuff.png', '斜袖返修前后'],
  ['door/shift.png', '双支撑、落肘与斜袖过渡'],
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
  $('newLabel').textContent = `V2.3　${a === 324 ? '开门' : '绣球'}    F${pad(b)}`
}
$('pose').onchange = match
match()
let key = '',
  art,
  frame = 0,
  run = 0,
  origin = 0
function render(f) {
  if (!art) return
  const m = $('mode').value,
    solo = m !== 'scene',
    film = films[key]
  frame = Math.max(0, Math.min(+$('scrub').max, f))
  const n = film.layers[+solo][frame]
  ctx.clearRect(0, 0, 480, 270)
  if (!solo) ctx.drawImage(art[0], 0, 0)
  ctx.drawImage(art[solo ? 2 : 1], (n % 10) * 480, Math.floor(n / 10) * 270, 480, 270, 0, 0, 480, 270)
  if (m === 'shadow') {
    ctx.globalCompositeOperation = 'source-in'
    ctx.fillStyle = '#090a11'
    ctx.fillRect(0, 0, 480, 270)
    ctx.globalCompositeOperation = 'source-over'
  }
  stage.style.background = m === 'shadow' ? '#ffedcd' : m === 'actor' ? '#485569' : 'transparent'
  $('scrub').value = frame
  $('counter').value = `F${pad(frame)} / ${$('scrub').max}  ${(frame / 30).toFixed(2)}s`
  for (const el of $('markers').children) el.classList.toggle('current', +el.dataset.key === frame)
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
async function load(k) {
  stop()
  key = k
  art = null
  stage.dataset.ready = ''
  $('go').disabled = true
  $('failure').textContent = ''
  active('reels', k)
  $('title').textContent = names[k][0]
  $('cue').textContent = names[k][1]
  const file = `film/${k}`
  $('normal').href = file + '.mp4'
  $('slow').href = file + '-half.mp4'
  $('keys').href = file + '-keys.png'
  $('solo').href = file + '-actor.webp'
  $('source').href = `${k}/README.md`
  $('scrub').max = films[k].layers[0].length - 1
  $('markers').replaceChildren()
  buttons(
    'markers',
    [...new Set([...films[k].keys, +$('scrub').max])].map((f) => [f, 'F' + pad(f)]),
    jump,
  )
  try {
    const images = await Promise.all(
      ['.png', '-scene.webp', '-actor.webp'].map(async (ext) => {
        const im = new Image()
        im.src = file + ext
        await im.decode()
        return im
      }),
    )
    if (key !== k) return
    art = images
    jump(0)
    stage.dataset.ready = k
    $('go').disabled = false
  } catch {
    if (key === k) $('failure').textContent = '未能读到图集，请检查 film 文件夹或打开下方原速 MP4。'
  }
}
$('go').onclick = play
$('prev').onclick = () => jump(frame - 1)
$('next').onclick = () => jump(frame + 1)
$('scrub').oninput = (e) => jump(+e.target.value)
$('mode').onchange = () => render(frame)
$('zoom').onchange = (e) => (stage.style.width = +e.target.value ? e.target.value + 'px' : '')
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
load('lion')
