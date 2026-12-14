'use strict'
const $ = (selector) => document.querySelector(selector)
const card = { to: '阿梅', from: '小林', wish: '桥头那盏灯，年年都为你亮着。愿你一路平安，常回家看看。' }
const dialog = $('dialog')
const form = $('form')
let knot = null

function display() {
  $('#gift').classList.toggle('long', card.to.length > 4)
  for (const el of document.querySelectorAll('[data-field]')) el.textContent = card[el.dataset.field]
  $('#sent').hidden = !knot
  $('#sent').textContent = knot ? `彩带已挂上 · ${knot.by || '一位亲友'}：${knot.reply || '新春快乐！'}` : ''
  $('#reply span').textContent = knot ? '查看彩带' : '免费挂彩带'
  $('#ribbon').toggleAttribute('hidden', !knot)
  $('#notice').textContent = ''
}

function openCard(open) {
  $('#gift').classList.toggle('opened', open)
  for (const el of document.querySelectorAll('#card,#openArt,#intro,#brand,#open,#concept')) el.hidden = open
  for (const el of document.querySelectorAll('#stage,#message,#backCover,#actions')) el.hidden = !open
  if (open && video.preload === 'none') video.preload = 'metadata'
  display()
  $('h1').focus({ preventScroll: true })
  scrollTo(0, 0)
}
$('#open').onclick = $('#openArt').onclick = () => openCard(true)
$('#backCover').onclick = () => openCard(false)

function edit(tying) {
  $('#formTitle').textContent = tying ? (knot ? '你的平安结' : '给醒狮系个平安结') : '写一封新春贺信'
  $('#writing').disabled = $('#writing').hidden = tying
  $('#tying').disabled = $('#tying').hidden = !tying
  $('#untie').hidden = !tying || !knot
  $('#hint').textContent = tying
    ? '免费回礼，仅本页可见，刷新即清空。'
    : knot
      ? '更换双方称呼将取下旧彩带。'
      : '仅作本地预览，不会发送给亲友。'
  $('#confirm').textContent = tying ? (knot ? '更新回祝' : '挂上彩带') : '保存修改'
  for (const field of form.querySelectorAll('input, textarea')) {
    field.value = card[field.name] ?? knot?.[field.name] ?? ''
    field.setCustomValidity('')
  }
  dialog.showModal()
  form.querySelector('input:enabled').focus()
}
$('#edit').onclick = () => edit(false)
$('#reply').onclick = $('#tieArt').onclick = () => edit(true)
$('#cancel').onclick = () => dialog.close()
$('#untie').onclick = () => {
  knot = null
  dialog.close()
  display()
}
form.oninput = (event) => event.target.setCustomValidity('')
form.onsubmit = (event) => {
  event.preventDefault()
  const values = {}
  for (const [name, value] of new FormData(form)) {
    values[name] = value.trim().replace(/\s+/g, ' ')
    if (form.elements[name].required && !values[name]) {
      form.elements[name].setCustomValidity('请填写内容，不能全是空格。')
      form.reportValidity()
      return
    }
  }
  if ('to' in values) {
    if (values.to !== card.to || values.from !== card.from) {
      knot = null
      watched = false
      labelWatch()
    }
    Object.assign(card, values)
  } else {
    knot = values
  }
  dialog.close()
  display()
  scrollTo(0, 0)
}

const video = $('video')
const frames = [
  ['A', '50%', '船过回灯渡，桥上亮起一排灯。'],
  ['C', '0%', '包子刚出笼，小猫也闻着香了。'],
  ['vertical', '50% 88%', '“快看，醒狮来给咱们拜年了！”'],
]
let frame = 0
let watched = false
let stalled
function labelWatch() {
  const film = Number.isFinite(video.duration) ? `演出 · ${Math.round(video.duration)} 秒` : '醒狮拜年'
  $('#watch span').textContent = (watched ? '重看' : '看') + (video.error ? '演出 · 静态分镜' : film)
}
function showFrame(n) {
  frame = n
  const [art, focus, caption] = frames[n]
  const still = $('.still img')
  still.src = `../art/${art}.png`
  still.style.objectPosition = focus
  still.alt = caption
  $('#number').textContent = `静态分镜  ${n + 1} / ${frames.length}`
  $('#caption').textContent = caption
  $('#prev').disabled = n === 0
  $('#next').textContent = n === frames.length - 1 ? '回看祝福' : '下一幅'
}
function endShow() {
  clearTimeout(stalled)
  video.pause()
  watched = true
  $('#theatre').hidden = true
  $('#gift').hidden = false
  labelWatch()
  openCard(true)
}
function showBoards() {
  if ($('#theatre').hidden || video.hidden) return
  clearTimeout(stalled)
  video.pause()
  video.hidden = true
  $('#boards').hidden = false
  $('#skip').textContent = '回看祝福'
  showFrame(0)
}
function waitForFilm() {
  clearTimeout(stalled)
  stalled = setTimeout(showBoards, 7000)
}
video.onloadedmetadata = labelWatch
video.onerror = () => {
  labelWatch()
  showBoards()
}
video.onended = endShow
video.onwaiting = waitForFilm
video.onplaying = video.onpause = () => clearTimeout(stalled)
$('#skip').onclick = endShow
$('#prev').onclick = () => showFrame(frame - 1)
$('#next').onclick = () => (frame === frames.length - 1 ? endShow() : showFrame(frame + 1))
$('#watch').onclick = () => {
  $('#gift').hidden = true
  $('#theatre').hidden = false
  $('#theatre h2').focus({ preventScroll: true })
  scrollTo(0, 0)
  $('#skip').textContent = '跳过演出'
  $('#boards').hidden = true
  video.hidden = false
  if (video.error) return showBoards()
  video.currentTime = 0
  waitForFilm()
  video.play().catch((error) => {
    if (error.name !== 'AbortError') showBoards()
  })
}

// file:// images may taint a canvas. Use the local data copy, not relaxed browser security.
function keepsake(art) {
  const canvas = document.createElement('canvas')
  canvas.width = 720
  canvas.height = 1280
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#fff1d4'
  ctx.fillRect(0, 0, 720, 1280)
  ctx.drawImage(art, 0, 0, 720, 900)
  ctx.strokeStyle = '#d5a05b'
  ctx.lineWidth = 2
  ctx.strokeRect(12, 12, 696, 1256)
  ctx.fillStyle = '#852923'
  const serif = getComputedStyle($('h1')).fontFamily
  ctx.font = `bold 46px ${serif}`
  ctx.fillText(`${card.to}，新年好`, 50, 986, 620)
  ctx.fillStyle = '#3e2722'
  ctx.font = `30px ${serif}`
  let line = '',
    y = 1056
  for (const char of card.wish) {
    if (ctx.measureText(line + char).width > 620) {
      ctx.fillText(line, 50, y)
      y += 47
      line = ''
    }
    line += char
  }
  ctx.fillText(line, 50, y)
  ctx.font = `bold 29px ${serif}`
  ctx.fillStyle = '#8c2e25'
  ctx.textAlign = 'right'
  ctx.fillText(`${card.from} 敬贺`, 670, 1219, 370)
  ctx.textAlign = 'left'
  ctx.font = `24px ${serif}`
  ctx.fillText('平安镇 · 万家灯火', 50, 1219, 226)
  return canvas
}
$('#save').onclick = async () => {
  const button = $('#save')
  button.disabled = true
  try {
    const art = new Image()
    art.src = printArt
    await art.decode()
    const blob = await new Promise((resolve) => keepsake(art).toBlob(resolve))
    const link = document.createElement('a')
    link.download = '平安镇·万家灯火.png'
    link.href = URL.createObjectURL(blob)
    link.click()
    setTimeout(() => URL.revokeObjectURL(link.href), 30000)
    $('#notice').textContent = '已生成纪念年画，请查看浏览器下载。'
  } catch {
    $('#notice').textContent = '纪念画未能生成，可先截屏留念。'
  } finally {
    button.disabled = false
  }
}
for (const img of [$('#card'), $('.still img')]) {
  img.onerror = () => {
    if (typeof printArt === 'undefined' || img.src === printArt) return
    img.src = printArt
    if (img !== $('#card')) $('#caption').textContent = '这幅原画未能加载，暂用贺卡封面。'
  }
  if (img.hasAttribute('src') && img.complete && !img.naturalWidth) img.onerror()
}
display()
