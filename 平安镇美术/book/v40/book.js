const el = (id) => document.getElementById(id)
const options = [
  ['A', '绒球报喜', '红白两层眉绒向上挑，张口就露出一对小牙。沿着旧稿的喜气，再添一点顽皮。'],
  ['B', '岁岁相伴', '额镜小一圈，把白绒铺到腮上。微微张着嘴，像是还想多听一句。'],
  ['C', '描金醒瑞', '火眉、额翼、垂穗，狮被上再压一道金。留给年节的大场面。'],
]
const family = [
  ['B', '经典红金 · 关公狮', '亲人又好奇，贴过来闻闻新带子。三拜后亮出梅花结，愿家人岁岁相伴。'],
  ['black', '霸气黑金 · 张飞狮', '墨绒厚眉，爱在巷口守夜。贴地蓄势，猛一抖鬃，愿归途平安。'],
  ['gold', '皇家黄金 · 刘备狮', '金耳舒展，最爱等同伴。开门先行一记长礼，愿一家人常团圆。'],
  ['white', '圣洁白金 · 马超狮', '霜鬃蓝坠，踏雪不惊人。轻点两步，回首挑灯，愿前程明朗。'],
  ['jade', '翡翠青绿 · 赵云狮', '额边新叶，总先找到春芽。绕桩小跑，再回身献青，愿新岁生机勃勃。'],
  ['pink', '浪漫粉金 · 桃花狮', '鬓簪双花，爱追花瓣。歪头送一枝早梅，愿惦记的人也想起你。'],
]
for (const [id, rows] of [
  ['choices', options],
  ['kin', family],
]) {
  const print = id === 'choices'
  el(id).innerHTML = rows
    .map(
      ([key, title, text]) =>
        `<article><a href="art/${key}${print ? '-print.jpg' : '.png'}"><img loading="lazy" width="368" height="368" src="art/${key}${print ? '-print.jpg' : '.webp'}" alt="${title}，看高清图"></a><h3><a href="art/${key}.png">${print ? key + ' · ' : ''}${title} ↗</a></h3><p>${text}</p></article>`,
    )
    .join('')
}
const pages = {
  朝向: [
    ['正面', { yaw: 0 }],
    ['左前', { yaw: 1 }],
    ['右前', { yaw: -1 }],
    ['侧面', { yaw: 2 }],
    ['背面', { yaw: 4 }],
  ],
  身段: [
    ['站立', {}],
    ['坐下', { sit: 1 }],
    ['趴卧', { lie: 1, blink: 0.32 }],
    ['抬爪', { paw: 1 }],
    ['歪头', { tilt: 13, ear: 0.36 }],
    ['仰望', { nod: -19, lookY: -1, mouth: 0.69 }],
    ['伏低蓄力', { crouch: 1, nod: 9, mouth: 0.23 }],
  ],
  神态: [
    ['开心', { tilt: 4 }],
    ['好奇', { tilt: -10, ear: 0.46, lookX: -0.6, mouth: 0.26 }],
    ['期待', { nod: -9 }],
    ['害羞', { tilt: 6, nod: 16, ear: 0.4, ear2: 0.5 }],
    ['惊喜', { ear: -0.36, nod: -7 }],
    ['困倦', { ear: 0.55, nod: 11 }],
    ['得意', { tilt: 7, nod: -12, mouth: 0.24 }],
    ['亲近', { tilt: -11 }],
  ].map(([mood, p]) => [mood, { mood, ...p }, [382, 358, 746]]),
  细部: [
    ['眼鼓', {}, [475, 390, 240]],
    ['绒睫', {}, [526, 324, 182]],
    ['上下颌', { mouth: 0.88 }, [325, 554, 270]],
    ['耳钱', {}, [627, 281, 363]],
    ['鼻球', {}, [322, 461, 195]],
    ['独角', {}, [335, 136, 245]],
    ['颊绒', {}, [451, 520, 210]],
    ['狮被', {}, [774, 621, 310]],
    ['掌垫', { paw: 1 }, [133, 646, 205]],
    ['尾绒', {}, [883, 466, 270]],
  ],
}
function plate([title, p, [x, y, span] = [500, 480, 1050]], size) {
  const c = document.createElement('canvas')
  c.width = c.height = size
  c.setAttribute('aria-label', title)
  const g = c.getContext('2d')
  g.translate(size / 2, size / 2)
  g.scale(size / span, size / span)
  g.translate(-x, -y)
  drawLion(g, p)
  return c
}
const dialog = document.querySelector('dialog'),
  figure = dialog.querySelector('figure')
function magnify(row) {
  const c = plate(row, 2048)
  figure.replaceChildren(c)
  figure.className = ''
  el('zoom').textContent = '原大'
  dialog.querySelector('strong').textContent = row[0]
  el('save').download = `阿穗-${row[0]}.png`
  dialog.showModal()
  el('save').href = c.toDataURL()
}
el('exit').onclick = () => dialog.close()
dialog.onclose = () => {
  figure.replaceChildren()
  el('save').removeAttribute('href')
}
el('zoom').onclick = () => {
  const raw = figure.classList.toggle('raw')
  el('zoom').textContent = raw ? '适屏' : '原大'
  figure.scrollLeft = (figure.scrollWidth - figure.clientWidth) / 2
  figure.scrollTop = (figure.scrollHeight - figure.clientHeight) / 2
}
function switches(parent, labels, initial, show) {
  for (const label of labels) {
    const b = document.createElement('button')
    b.textContent = label
    b.onclick = () => {
      for (const item of parent.children) item.setAttribute('aria-pressed', item === b)
      show(label)
    }
    parent.append(b)
  }
  parent.children[initial].click()
}
switches(el('tabs'), Object.keys(pages), 0, (key) =>
  el('plates').replaceChildren(
    ...pages[key].map((row) => {
      const button = document.createElement('button')
      button.className = 'plate'
      button.append(plate(row, 552), row[0])
      button.onclick = () => magnify(row)
      return button
    }),
  ),
)
el('colors').innerHTML = ['#DF251E', '#8D0B29', '#57172A', '#FFC14B', '#FFF9E9', '#098B87']
  .map(
    (c, i) =>
      `<span style="background:${c};color:${i === 3 || i === 4 ? '#512721' : 'white'}">${c}</span>`,
  )
  .join('')
switches(el('counts'), [0, 1, 5, 10, 30, 100], 1, (count) => {
  const target = `garden/index.html?count=${count}`,
    frame = document.querySelector('#court iframe')
  if (frame.getAttribute('src') !== target) frame.src = target
  el('yard').href = target
  el('hint').textContent =
    count === 0
      ? '还没有回信。阿穗守着一树新梅。'
      : count === 1
        ? '一条梅花带。试着点开第 001 号。'
        : `共 ${count} 条彩带。点「寻愿笺」，按编号找一封信。`
})
const story = {
  请狮: [
    '往后，一起过年。',
    '那天，回灯渡的石阶上有一团红绒球。我唤了一声「阿穗」，它抬起了小爪子。',
    '小林 · 岁末',
    { paw: 1, tilt: 9, mood: '好奇' },
  ],
  拜年: [
    '阿梅，展信好。',
    '今年没赶上团圆饭，给你留盏灯。回来那天，我去接你。',
    '小林 · 除夕',
    { yaw: 0, crouch: 0.62, nod: 18, lookY: -0.6 },
  ],
  回礼: [
    '托你捎句话。',
    '初三的早班车，记得带上围巾。',
    '阿梅 · 紫色梅纹带',
    { ribbon: 1, headYaw: 0.8, tilt: -5, lookY: 1, mouth: 0.35 },
  ],
  揭晓: [
    '等到元宵夜。',
    '桥头那盏灯亮起来，紫带的梅纹也映在了灯上。那晚，阿穗替我们又拜了一次年。',
    '节日揭晓示意 · 日期与内容待选',
    { ribbon: 1, tilt: 6, nod: -13, lookY: -1, mood: '期待' },
  ],
  收藏: [
    '那年初三。',
    '我们真的去车站接了她。又一年翻开旧册，阿穗胸前的紫带，还是她系的那一条。',
    '小林 · 次年翻阅',
    { ribbon: 1, sit: 1, mood: '亲近', tilt: -7 },
  ],
}
switches(el('leaves'), Object.keys(story), 0, (key) => {
  const [title, text, sign, p] = story[key]
  el('scene').replaceChildren(plate([title, p], 850))
  el('line').textContent = title
  el('message').textContent = text
  el('sign').textContent = sign
})
