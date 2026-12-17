'use strict'
const cardModel = module.exports
// 避开本机 Chrome 在 F402 首次大面积灯晕合成时的停顿，迁移前在目标机重测。
const $ = (s) => document.querySelector(s),
  ctx = $('canvas').getContext('2d', { alpha: false, willReadFrequently: true }),
  form = $('form').elements
const sound = new Audio('music/home.mp3'),
  key = 'pingan.eve.2027.v34'
const ribbons = { 如意红: '#e32545', 平安青: '#009d99', 迎春紫: '#a35fd8' }
const wishes = [
  catalog.days[0].blessing,
  '有空回来坐坐，碗筷给你留着。新年顺意，岁岁都好。',
  '路再远，家里的灯都亮着。愿你在外有好景，回家有热饭。',
  '愿新岁有闲听雨，有伴看花，身边总有人懂你的欢喜。',
]
let records = [],
  volatile = false,
  item,
  raf,
  frame = 0,
  paused = false,
  base,
  serial = 0
function refresh() {
  if (volatile) return
  try {
    const rows = JSON.parse(localStorage.getItem(key) || '[]')
    records = rows
      .filter((r) => r && typeof r.id === 'string' && r.card)
      .map((r) => ({
        id: r.id,
        color: Object.hasOwn(ribbons, r.color) ? r.color : null,
        card: cardModel.restore(r.card, 0, 'mei'),
      }))
  } catch {
    volatile = true
  }
}
refresh()
function save() {
  refresh()
  const previous = records.find((r) => r.id === item.id)
  if (previous?.card.ribbons.length) {
    item = previous
    return false
  }
  records = [item, ...records.filter((r) => r.id !== item.id)]
  if (!volatile)
    try {
      localStorage.setItem(key, JSON.stringify(records))
    } catch {
      volatile = true
    }
  return true
}
function action(text, fn, primary = false, container = $('#actions')) {
  const b = document.createElement('button')
  b.textContent = text
  b.onclick = fn
  if (primary) b.className = 'gold'
  container.append(b)
  return b
}
function reset(role) {
  cancelAnimationFrame(raf)
  sound.pause()
  serial++
  $('article').classList.remove('playing')
  $('header').hidden = false
  $('#show').hidden = true
  $('#heading').hidden = false
  $('#paper').hidden = true
  $('#dock').hidden = false
  $('#actions').replaceChildren()
  $('#role').textContent = role
  $('#note').textContent = ''
  $('#line').textContent = ''
  $('#season').textContent = '丙午岁末　·　除夕'
}
function home() {
  reset('送礼人')
  $('h1').textContent = '给你留一盏灯'
  $('#line').textContent = '今夜，托醒狮捎一句惦念。'
  keepsake(ctx, null, '', false)
  $('#note').textContent = '红金醒狮　·　回灯渡的送福使者'
  action(
    '选它，写一封拜年笺',
    () => {
      item = { card: cardModel.restore(null, 0) }
      write()
    },
    true,
  )
}
function write() {
  const c = item.card
  form.sender.value = c.name
  form.recipient.value = c.guests.mei
  form.wish.value = c.blessing
  $('#error').textContent = ''
  $('#writing').showModal()
  form.recipient.select()
}
$('#suggest').onclick = () => {
  form.wish.value = wishes[(wishes.indexOf(form.wish.value) + 1) % wishes.length]
}
$('form').onsubmit = (e) => {
  e.preventDefault()
  const c = cardModel.edit(
    item.card,
    form.sender.value,
    form.wish.value.replace(/\s+/gu, ' '),
    'mei',
    form.recipient.value,
  )
  if (!c) {
    $('#error').textContent = '请写下称呼、署名和祝福。'
    return
  }
  item = { card: c }
  $('#writing').close()
  letter('preview')
}
function envelope() {
  reset('收礼人')
  const c = item.card
  $('#season').textContent = '除夕　·　一封拜年笺'
  $('h1').textContent = '致 ' + c.guests.mei
  $('#line').textContent = c.name + ' 托醒狮给你留了一盏灯。'
  keepsake(ctx, ribbons[item.color], c.guests.mei, false)
  $('#note').textContent = '回灯渡　／　给你留一盏灯　·　16 秒'
  action('拆开看舞狮', () => begin('receive'), true)
  action('直接读信', () => letter('receive'))
}
function letter(mode, tied = false) {
  const c = item.card,
    preview = mode === 'preview',
    receive = mode === 'receive',
    given = c.ribbons.includes('mei')
  reset(preview ? '送礼预览' : receive ? '收礼人' : '送礼人回访')
  $('#heading').hidden = true
  $('#paper').hidden = false
  $('#paper strong').textContent = c.guests.mei + '，'
  $('#paper p').textContent = c.blessing
  $('#paper aside').textContent = c.name + ' · 除夕'
  const paint = (age) => keepsake(ctx, ribbons[item.color], c.guests.mei, true, age)
  if (tied) {
    const t = performance.now()
    const grow = (now) => {
      let a = (now - t) * 0.03
      paint(a)
      if (a < 42) raf = requestAnimationFrame(grow)
    }
    raf = requestAnimationFrame(grow)
  } else paint(100)
  const detail = given ? `${c.signed.mei} 赠的${item.color}彩带` : ''
  if (preview) {
    $('#note').textContent = '本机模拟送出 · 确认后保存这封信'
    action('修改', write)
    action('试看', () => begin(mode))
    action(
      '确认送出',
      () => {
        item.id = crypto.randomUUID()
        save()
        reset('送礼人')
        $('h1').textContent = '醒狮出发了'
        $('#line').textContent = '带着你的信，去找' + c.guests.mei + '。'
        keepsake(ctx, null, c.guests.mei, false)
        $('#note').textContent = volatile
          ? '浏览器存储不可用，仅本页有效'
          : '已收入本机年册 · 未实际发送微信'
        action('以收礼人身份打开', envelope, true)
      },
      true,
    )
  } else if (receive) {
    $('#note').textContent = given
      ? `彩带挂好了，醒狮会把这份心意带给${c.name}。`
      : '愿这一盏灯，照亮你回家的路。'
    action('再看一遍', () => begin(mode))
    if (!given) action('免费挂彩带', () => $('#ribbons').showModal(), true)
    action('送礼人回访', () => letter('return'), given)
  } else {
    $('#note').textContent = given
      ? '醒狮带回了' + detail + '。'
      : '已在本机送出，等 ' + c.guests.mei + ' 挂彩带。'
    action('回看礼物', () => begin(mode), true)
    action('收礼人视角', envelope)
    action('再送', home)
  }
  if (volatile) $('#note').textContent += '（仅本页有效）'
}
for (const [name, color] of Object.entries(ribbons))
  action(
    name + '　·　挂在狮身上',
    () => {
      $('#ribbons').close()
      if (item.card.ribbons.length) return
      item.card = cardModel.giveRibbon(item.card, 'mei')
      item.color = name
      const added = save()
      letter('receive', added)
      if (!added) $('#note').textContent = '这份礼物已挂过' + item.color + '彩带，原有回礼已保留。'
    },
    false,
    $('#colors'),
  ).style.setProperty('--color', color)
$('#book').onclick = () => {
  refresh()
  const list = $('#list')
  list.replaceChildren()
  if (!records.length) list.textContent = '还没有送出的礼物。'
  for (const row of records)
    action(
      `${row.card.name} → ${row.card.guests.mei}　${row.color || '等待回礼'} · ${Array.from(row.card.blessing).slice(0, 9).join('')}…`,
      () => {
        $('#history').close()
        item = row
        letter('return')
      },
      false,
      list,
    )
  $('#history').showModal()
}
$('#again').onclick = () => {
  $('#history').close()
  home()
}
for (const b of document.querySelectorAll('.close')) b.onclick = () => b.closest('dialog').close()
function begin(mode) {
  reset('')
  $('#quiet').textContent = sound.muted ? '开声音' : '静音'
  $('article').classList.add('playing')
  $('header').hidden = true
  $('#paper').hidden = $('#heading').hidden = $('#dock').hidden = true
  $('#show').hidden = false
  const id = serial
  frame = -1
  paused = false
  $('#hold').textContent = '暂停'
  base = performance.now()
  sound.currentTime = 0
  sound.play().catch(() => {
    $('#quiet').textContent = '尝试有声'
  })
  function tick() {
    if (paused || serial !== id) return
    const n = Math.floor((performance.now() - base) * 0.03)
    if (n >= 480) {
      letter(mode)
      return
    }
    if (frame !== n) {
      frame = n
      stage(ctx, n, item.card.guests.mei, ribbons[item.color])
      $('progress').value = n
      $('#caption').textContent =
        n < 85
          ? '万家灯火，还差一盏。'
          : n < 196
            ? '捎上桂糕铺的一点炉火。'
            : n < 360
              ? ''
              : n < 405
                ? '这一盏，留给远方的你。'
                : item.card.guests.mei + '，除夕平安。'
    }
    raf = requestAnimationFrame(tick)
  }
  $('#hold').onclick = () => {
    paused = !paused
    $('#hold').textContent = paused ? '继续' : '暂停'
    if (paused) {
      sound.pause()
      cancelAnimationFrame(raf)
    } else {
      base = performance.now() - frame / 0.03
      sound.currentTime = frame / 30
      sound.play().catch(() => {})
      tick()
    }
  }
  $('#quiet').onclick = () => {
    if (sound.paused && !paused) {
      sound.currentTime = frame / 30
      sound.play().catch(() => {})
      sound.muted = false
    } else sound.muted = !sound.muted
    $('#quiet').textContent = sound.muted ? '开声音' : '静音'
  }
  $('#skip').onclick = () => letter(mode)
  tick()
}
document.addEventListener('visibilitychange', () => {
  if (document.hidden && !$('#show').hidden && !paused) $('#hold').click()
})
$('#book').disabled = true
scenery
  .then(() => {
    stage(ctx, 0, '福')
    $('#book').disabled = false
    if (records.length) {
      item = records[0]
      letter('return')
    } else home()
  })
  .catch(() => {
    $('#note').textContent = '灯景未能载入，请检查本地画册资源并刷新。'
  })
