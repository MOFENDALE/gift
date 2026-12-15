// file:// 用本地图像和普通脚本；一张底片、当前页和下一页，不常驻整部电影。
;(() => {
  const screen = $('projection'),
    pen = screen.getContext('2d'),
    timeline = $('timeline'),
    speed = $('pace'),
    lens = $('lens'),
    dir = 'v24/film/'
  const windows = {
    pair: {
      母女牵手: [304, 283, 224, 126],
      阿禾指向: [407, 243, 256, 144],
      回头与躲藏: [210, 111, 416, 234],
      狮子回应: [608, 174, 336, 189],
    },
    door: { 扣门与招来: [406, 160, 336, 189], 抬眼与行礼: [80, 190, 384, 216] },
    lion: { 试爪: [314, 310, 320, 180], 转面: [270, 78, 448, 252] },
    turn: { 眉眼与后脑: [240, 32, 480, 270] },
    test: { 手腕与指尖: [336, 245, 320, 180], 沈阿婆: [0, 156, 256, 144], 白绒与长睫: [612, 207, 320, 180] },
  }
  const source = { pair: 'family', door: 'granny', lion: 'pounce', turn: 'spin' }
  const cache = new Map()
  const link = [
    [0, 0],
    [64, 23],
    [78, 36],
    [88, 46],
    [101, 61],
    [114, 106],
    [144, 113],
    [174, 134],
  ]
  let clip,
    edition,
    at,
    clock,
    run = 0,
    version = 0,
    poster = false
  function read(path) {
    if (!cache.has(path)) {
      const im = new Image()
      im.src = path
      cache.set(
        path,
        im.decode().then(() => im),
      )
    }
    return cache.get(path)
  }
  function halt() {
    cancelAnimationFrame(run)
    run = 0
    $('play').textContent = at === +timeline.max ? '重播' : '播放'
  }
  function fit() {
    const n = $('scale').value,
      card = n === 'card'
    const w = card
      ? Math.round(Math.min(530, (innerWidth * 690) / 750) - (innerWidth * 4) / 750)
      : +n <= 4
        ? screen.width * n
        : +n
    screen.style.width = w ? w + 'px' : ''
    screen.style.height = card ? (w * 191) / 224 + 'px' : ''
    screen.style.objectFit = card ? 'contain' : ''
    screen.style.imageRendering = (w || screen.clientWidth) < screen.width ? 'auto' : 'pixelated'
    screen.style.background = card ? '#1d263a' : ''
  }
  function align(f, toOld) {
    if (clip !== 'pair') return f
    const cues = toOld ? link : link.map(([a, b]) => [b, a])
    for (let i = 1; i < cues.length; i++) {
      const [a, b] = cues[i - 1],
        [c, d] = cues[i]
      if (f <= c) return Math.round(b + ((f - a) * (d - b)) / (c - a))
    }
    return cues.at(-1)[1]
  }
  async function paint(f) {
    const token = ++version
    at = Math.max(+timeline.min, Math.min(+timeline.max, f))
    timeline.value = at
    const test = clip === 'test',
      old = edition === 'old',
      w = old ? 480 : test ? Number(edition) : 960,
      h = (w * 9) / 16
    const n = at,
      idx = old ? films[clip].layers[0][n] : n % 6
    const page = (t) =>
      test
        ? dir + edition + '-' + t + '.webp'
        : dir + clip + '/' + String(Math.floor(t / 6)).padStart(2, '0') + '.webp'
    const bg = old ? `film/${clip}.png` : test ? dir + edition + '.png' : dir + clip + '/base.png'
    const img = old ? `film/${clip}-scene.webp` : page(n),
      ahead = old ? img : page(Math.min(+timeline.max, n + (test ? 1 : 6)))
    for (const key of cache.keys()) if (key !== bg && key !== img && key !== ahead) cache.delete(key)
    const rect = windows[clip][lens.value] || [0, 0, 960, 540],
      [x, y, r, b] = rect.map((t) => Math.round((t * w) / 960))
    try {
      const [base, cel] = await Promise.all([read(bg), read(img)])
      if (version !== token) return
      if (screen.width !== r || screen.height !== b) {
        screen.width = r
        screen.height = b
        fit()
      } else if (!screen.dataset.frame) fit()
      const cols = old ? 10 : 2
      pen.drawImage(base, x, y, r, b, 0, 0, r, b)
      pen.drawImage(
        cel,
        (test ? 0 : (idx % cols) * w) + x,
        (test ? 0 : Math.floor(idx / cols) * h) + y,
        r,
        b,
        0,
        0,
        r,
        b,
      )
      screen.dataset.frame = at
      screen.dataset.ready = clip + ':' + edition
      $('timecode').value = `F${pad(at)}  ${(at / 30).toFixed(2)} s` + (old ? ' · 旧' : '')
      for (const el of $('moments').children) el.classList.toggle('current', +el.dataset.key === at)
      $('warning').textContent = ''
      if (ahead !== img) read(ahead).catch(() => cache.delete(ahead))
    } catch (e) {
      if (token === version) {
        halt()
        $('warning').textContent = '画页没有读到。请保留整个 film 目录，或点下方 MP4 直接播放。'
      }
    }
  }
  function seek(n) {
    halt()
    poster = false
    return paint(n).then(() => {
      if (!run) halt()
    })
  }
  function tick(t) {
    const f = +timeline.min + Math.floor(Math.max(0, t - clock) * 0.03 * +speed.value)
    if (f > +timeline.max) {
      if (!$('repeat').checked) {
        if (at !== +timeline.max) paint(+timeline.max)
        halt()
        return
      }
      clock = t
      paint(+timeline.min)
    } else if (f !== at) paint(f)
    run = requestAnimationFrame(tick)
  }
  async function play(reset) {
    halt()
    stop()
    if (reset || poster || at === +timeline.max) {
      const start = seek(+timeline.min)
      const token = version
      await start
      if (token !== version || run || document.hidden) return
    }
    if ($('warning').textContent) return
    clock = performance.now() - (at - +timeline.min) / (0.03 * +speed.value)
    $('play').textContent = '暂停'
    run = requestAnimationFrame(tick)
  }
  let matchAt
  function change(ed) {
    if (clip !== 'test') {
      const old = ed === 'old'
      if (edition === 'new' && old) {
        matchAt = [at, Math.min(align(at, true), films[clip].layers[0].length - 1)]
        at = matchAt[1]
      } else if (edition === 'old' && !old) at = matchAt && matchAt[1] === at ? matchAt[0] : align(at, false)
      timeline.max = (old ? films[clip].layers[0].length : cuts[clip][1]) - 1
      const marks = old ? films[clip].keys : cuts[clip][2]
      $('moments').replaceChildren()
      buttons(
        'moments',
        marks.map((f) => [f, 'F' + pad(f)]),
        (f) => seek(+f),
      )
    }
    edition = ed
    screen.dataset.ready = ''
    active('takes', ed)
    $('hint').textContent =
      clip === 'test'
        ? '三种原生精度，F096–119 同一构图。阿婆镜像置左；仅比较人物和狮子，不是剧情。'
        : ed === 'old'
          ? '旧片按自身速度播放。切稿按动作定位，旧片没有躲藏与行礼，超出时定位到片尾。'
          : '30 格／秒。选择局部再放大。礼卡按现有 224∶191 区域等比留边，手机选项模拟 CSS 宽度。'
    seek(at)
  }
  function choose(k) {
    halt()
    edition = ''
    clip = k
    active('program', k)
    const test = k === 'test'
    const [name, count, marks] = test ? ['三档同场', 120, [96, 98, 101, 106, 108, 110, 114, 119]] : cuts[k]
    $('feature').textContent = name
    timeline.min = test ? 96 : 0
    timeline.max = count - 1
    at = test ? 114 : 0
    lens.replaceChildren(...['全景', ...Object.keys(windows[k])].map((v) => new Option(v, v)))
    $('takes').replaceChildren()
    buttons(
      'takes',
      test
        ? ['480', '720', '960'].map((n) => [n, n + ' × ' + (n * 9) / 16])
        : [
            ['new', 'V2.4'],
            ['old', '对照 2.3.1'],
          ],
      change,
    )
    $('moments').replaceChildren()
    buttons(
      'moments',
      marks.map((f) => [f, 'F' + pad(f)]),
      (f) => seek(+f),
    )
    $('downloads').replaceChildren()
    for (const [href, label] of test
      ? [
          [`v24/scale.png`, '三档原格'],
          ['v24/phone.png', '手机模拟'],
        ]
      : [
          [dir + k + '.mp4', '原速 MP4 ↗'],
          [dir + k + '-keys.png', '关键格'],
          [`v24/${source[k]}/README.md`, '原画说明'],
          ['#design', '人物与醒狮设定'],
        ]) {
      const a = document.createElement('a')
      a.href = href
      a.textContent = label
      $('downloads').append(a)
    }
    change(test ? '960' : 'new')
  }
  $('play').onclick = () => (run ? halt() : play(false))
  $('restart').onclick = () => play(true)
  $('back').onclick = () => seek(at - 1)
  $('forward').onclick = () => seek(at + 1)
  timeline.oninput = () => seek(+timeline.value)
  lens.onchange = () => seek(at)
  $('scale').onchange = fit
  speed.onchange = () => {
    if (run) clock = performance.now() - (at - +timeline.min) / (0.03 * +speed.value)
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) halt()
  })
  $('player').addEventListener('click', halt)
  window.addEventListener('resize', fit)
  buttons('program', [...Object.keys(cuts).map((k) => [k, cuts[k][0]]), ['test', '三档同场']], choose)
  choose('pair')
  paint(254)
  poster = true
  showAtlas(
    'paintings',
    [
      ['family/board', '林晚娘与阿禾 · 同精度三案与表情'],
      ['granny/board', '沈阿婆 · 三案五面'],
      ['family/poses', '母女各自的步子与眼神'],
      ['granny/expressions', '推门之后 · 眉眼十态'],
      ['gesture/board', '掌心与掌背 · 二十式'],
      ['family/detail', '牵、拉、指、收'],
      ['granny/hands', '从扣住门边到招呼靠近'],
      ['granny/poses', '让出半步 · 身段'],
      ['cub/identity', '原版探球与抬头 · 高精度新稿'],
      ['cub/density', '狮头三档 · 原粒对照'],
      ['cub/eyes', '上帘带动睫根，睫尖跟上'],
      ['cub/states', '偷瞧与惊醒 · 十种神态'],
      ['cub/mouth', '下颌与牙床 · 九种开合'],
      ['spin/blink', '换角度看睫毛'],
      ['spin/board', '后脑、肩胯与八向'],
      ['pounce/contact', '落地、翻爪和压帘'],
      ['granny/revision', '袖口和抬跟 · 逐格返修'],
      ['pounce/revision', '扑空之后 · 转脸复核'],
      ['identity', '原狮与两次重绘'],
      ['scale', '同机位 · 三档原格'],
      ['phone', '手机宽度与像素比'],
      ['silhouette', '暗形与接触'],
    ].map(([file, title]) => ['v24/' + file + '.png', title]),
  )
})()
