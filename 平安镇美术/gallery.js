;(() => {
  const $ = (id) => document.getElementById(id)
  const film = module.exports,
    canvas = $('screen'),
    ctx = canvas.getContext('2d'),
    music = $('music'),
    images = {}
  const places = [
    ['烟雨江南', '燕剪汀', '三汊水把街分开。撑伞的人在石阶上让了半步，船从卖汤圆的窗下穿过。'],
    ['山水古城', '九折溪', '先听见山寺的钟，才看见溪上的红桥。归家路要转好几次弯。'],
    ['盛世灯城', '千灯衢', '走过城门，灯棚一架接一架。前排的小孩踮起脚，等戏台上的锣响。'],
    ['岭南狮乡', '榕鼓埕', '沿水道寻鼓声，老榕树下是会馆。龙舟靠了岸，练狮的院子还没散。'],
    ['神兽之乡', '听岁潭', '两座桥接一棵老树。夜里，潭中几点萤光和埠头的河灯混在一起。'],
    ['山水与灯火', '回灯渡', '古寺隐在山口，菱灯照见西桥头。白天有茶船，入夜有人等你回家。'],
  ]
  function choose(id, value, callback) {
    const buttons = [...$(id).querySelectorAll('button')]
    function set(item) {
      buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.view === item)))
      callback(item, buttons.find((b) => b.dataset.view === item).textContent)
    }
    buttons.forEach((b) => (b.onclick = () => set(b.dataset.view)))
    set(value)
  }
  function panel(src, label, caption) {
    return `<figure><a class="image" href="${src}"><img loading="lazy" src="${src}" alt="${label}"></a><figcaption>${caption}</figcaption></figure>`
  }
  choose('views', 'night', (key, name) => {
    $('towns').innerHTML = places
      .map(([kind, title, text], i) => {
        const code = 'ABCDEF'[i]
        return panel(
          `views/${code}-${key}.png`,
          title + ' · ' + name,
          `<h3><b>${code}　${kind}</b>${title}</h3><p>${text}</p>`,
        )
      })
      .join('')
  })
  const days = [
    ['spring-mist', '檐下还在滴水，头一拨燕子从桥上掠过。'],
    ['summer-day', '卖热食的铺子照旧开门，树荫底下多了一把团扇。'],
    ['fall-night', '一篓柿子，一盏河灯。桂香一路飘到码头。'],
    ['F-street', '糖葫芦比平时多插了两串，今晚有狮子过桥。'],
    ['winter-dawn', '山边亮了，石阶上的雪还没有化。'],
    ['winter-day', '孩子认出了小狮子，老人还在削竹。'],
    ['winter-dusk', '檐下的灯亮了。'],
    ['F-street', '夜里，留一盏灯给最后一条船。'],
  ]
  choose('weather', '0', (key, name) => {
    const [path, caption] = days[key]
    $('seasonLink').href = $('season').src = `views/${path}.png`
    $('season').alt = '回灯渡 · ' + name
    $('selected').textContent = caption
  })
  $('fish').innerHTML = [
    ['dawn', '清早，橘猫趴在檐边，伸爪去够竹鱼的红线', '早　谁又来够这根红线了？'],
    ['day', '午后，竹匠弯好尾叉，桌上的茶碗压住鱼线', '午　茶先别动，替我压一压。'],
    ['dusk', '傍晚，竹鱼重新挂起，女孩搬来一张小凳', '晚　爷爷，坐这儿看！'],
  ]
    .map(([phase, alt, caption]) => panel(`views/fish-${phase}.png`, alt, caption))
    .join('')
  $('studies').innerHTML = [
    ['space/town.png', '01　桥西是家，桥东是会馆'],
    ['space/plan-guide.jpg', '02　水道、桥、灯楼与归家路线'],
    ['space/floor-guide.jpg', '03　从院门到空椅'],
    ['space/open.png', '04　开门后的灯光与遮挡'],
    ['people/tug-key.png', '05　娘，快看！'],
    ['rig/load.png', '06　前掌停住，肩再沉下去'],
  ]
    .map(([f, label]) => panel(f, label, label))
    .join('')
  const zoom = $('zoom')
  let group = [],
    index = 0
  function inspect(step) {
    index = (index + step + group.length) % group.length
    const a = group[index]
    $('full').src = a.href
    $('full').alt = $('info').textContent = a.querySelector('img').alt
    $('forward').hidden = $('back').hidden = group.length < 2
  }
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a.image')
    if (!a || e.ctrlKey || e.metaKey || !zoom.showModal) return
    e.preventDefault()
    pause()
    group = [...(a.closest('.towns,.proof') || a.parentElement).querySelectorAll('a.image')]
    index = group.indexOf(a)
    inspect(0)
    zoom.showModal()
  })
  $('back').onclick = () => inspect(-1)
  $('forward').onclick = () => inspect(1)
  $('close').onclick = () => zoom.close()
  zoom.onclick = (e) => {
    if (e.target === zoom) zoom.close()
  }
  zoom.onkeydown = (e) => {
    if (e.key === 'ArrowRight') inspect(1)
    if (e.key === 'ArrowLeft') inspect(-1)
  }

  let requested = false,
    loaded = false,
    playing = false,
    mode = 'C',
    rate = 1,
    raf = 0,
    frame = 0,
    epoch = 0,
    silent = false
  const stamp = (n) => n.toString().padStart(3, '0')
  function paint(n) {
    frame = Math.max(0, Math.min(359, n))
    if (loaded) film.draw(ctx, images, frame, motion, tug, mode)
    $('clock').value = String(frame)
    $('stamp').textContent = `${(frame / 30).toFixed(2)} s　F${stamp(frame)}`
  }
  function pause() {
    cancelAnimationFrame(raf)
    requested = false
    playing = false
    music.pause()
    $('play').textContent = frame === 359 ? '重看' : frame ? '继续' : '播放'
  }
  function seek(f) {
    pause()
    paint(f)
    $('play').textContent = frame === 359 ? '重看' : frame ? '继续' : '播放'
  }
  function step() {
    if (!playing) return
    const seconds = silent ? ((performance.now() - epoch) * rate) / 1000 : music.currentTime
    const n = Math.floor(seconds * 30)
    if (seconds >= 12 || (!silent && music.ended)) {
      seek(359)
      return
    }
    if (n !== frame) paint(n)
    raf = requestAnimationFrame(step)
  }
  function noSound() {
    silent = true
    epoch = performance.now() - ((frame / 30) * 1000) / rate
    $('status').textContent = '配乐没有载入，已切到无声试映。'
    $('mute').disabled = true
  }
  function play() {
    if (!loaded) {
      requested = true
      return
    }
    if (frame === 359) paint(0)
    epoch = performance.now() - ((frame / 30) * 1000) / rate
    playing = true
    $('play').textContent = '暂停'
    if (!silent) {
      music.currentTime = frame / 30
      music.playbackRate = rate
      music.play().catch((e) => {
        if (e.name !== 'AbortError' && playing) noSound()
      })
    }
    cancelAnimationFrame(raf)
    raf = requestAnimationFrame(step)
  }
  music.onerror = noSound
  if (music.error) noSound()
  $('play').onclick = canvas.onclick = () => (playing ? pause() : play())
  $('watch').onclick = $('again').onclick = () => {
    seek(0)
    play()
  }
  $('clock').oninput = (e) => seek(Number(e.target.value))
  $('previous').onclick = () => seek(frame - 1)
  $('next').onclick = () => seek(frame + 1)
  $('mute').onclick = () => {
    music.muted = !music.muted
    $('mute').setAttribute('aria-pressed', String(music.muted))
    $('mute').textContent = music.muted ? '开声音' : '静音'
  }
  $('speed').onclick = () => {
    rate = rate === 1 ? 0.5 : 1
    epoch = performance.now() - ((frame / 30) * 1000) / rate
    music.playbackRate = rate
    $('speed').setAttribute('aria-pressed', String(rate !== 1))
    $('speed').textContent = rate === 1 ? '半速' : '恢复原速'
  }
  choose('modes', 'C', (key) => {
    mode = key
    paint(frame)
    $('modeNote').textContent = {
      A: '平面合成对照：同一批角色，在固定远景前表演。不是旧版影片。',
      B: '分层对照：近檐、灯串、水波和暖光分开运动，门口用平面揭示。',
      C: '三维辅助：观察双扇门的转轴，台阶的投影和狮脸迎光的一侧。',
    }[key]
  })
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause()
  })
  Promise.all(
    film.assets.map(
      (file) =>
        new Promise((resolve, reject) => {
          const image = new Image()
          image.onload = () => {
            images[file] = image
            resolve()
          }
          image.onerror = () => reject(file)
          image.src = file
        }),
    ),
  )
    .then(() => {
      loaded = true
      paint(frame)
      $('play').disabled = false
      if (!silent) $('status').textContent = ''
      if (requested && !document.hidden) play()
    })
    .catch((file) => {
      $('status').textContent = `未能读取 ${file}，请保留完整美术目录并重新打开。`
    })
})()
