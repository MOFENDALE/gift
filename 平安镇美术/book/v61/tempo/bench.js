// 同一格以 1/60 秒为单位。换到 30 帧时保留奇数刻度，切回仍能看到原来的半格。
;(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const video = document.querySelector('video')
  const cast = {
    red:   ['金绣', 97, 295, '挑步蓄力'],
    black: ['玄雷', 42, 276, '侧身送信'],
    gold:  ['曜阳', 63, 327, '三揖换侧'],
    white: ['霜雪', 166, 367, '俯身行礼'],
    jade:  ['青岚', 141, 329, '落桩转身'],
    pink:  ['桃夭', 80, 205, '喷嚏前后']
  }
  const files = {
    before: id => 'before/' + id + '.webm',
    now: id => '../films/' + id + '/greet.webm',
    native: id => id + '.webm'
  }
  const versions = [...$('sources').children]
  const speeds = [...$('rates').children]
  const scrub = $('scrub')
  const stamp = f => 'F' + String(Math.floor(f)).padStart(3, '0') + (f % 1 ? '.5' : '')
  let lion, clip, source = 'native', tick = 0, rate = 1
  // tick 只跟画面走。goal 是正在寻的刻度，steps 收下尚未送给解码器的连点。
  let shown = null, goal = null, running = false, failed = false
  let request = 0, revision = 0
  const steps = []
  const canObserve = typeof video.requestVideoFrameCallback === 'function'
  const stride = () => source === 'native' ? 1 : 2
  const frame = (t = tick) => Math.floor(t / stride())
  const last = () => clip.n * 2 / stride() - 1
  const target = () => steps.at(-1) ?? goal ?? tick

  function display(t) {
    tick = Math.max(0, Math.min(t, clip.n * 2 - 1))
    const base = stamp(tick / 2), actual = stamp(frame())
    $('frame').textContent = canObserve ? base : '—'
    $('sourceFrame').textContent = canObserve ? actual : '—'
    $('time').textContent = (tick / 60).toFixed(3) + ' / ' + (clip.n / 30).toFixed(1) + ' s'
    $('prev').disabled = frame() === 0
    $('next').disabled = frame() === last()
    scrub.value = tick
    if (canObserve) scrub.setAttribute('aria-valuetext', '基准 ' + base + '，片帧 ' + actual)
    scrub.style.setProperty('--pos', (tick / scrub.max * 100) + '%')
  }

  function intent(play) {
    running = play
    $('play').setAttribute('aria-label', play ? '暂停' : '播放')
    $('glyph').setAttribute('d', play ? 'M4 3h4v14H4zM12 3h4v14h-4z' : 'M5 2 18 10 5 18Z')
  }

  function advance() {
    if (failed || goal !== null || video.seeking || video.readyState < 2) return
    if (steps.length) return position(steps.shift())
    if (running && video.paused && !video.ended) {
      const token = revision
      video.play().catch(error => {
        if (token === revision && error.name !== 'AbortError') intent(false)
      })
    }
  }

  // seeked 和帧回调的先后不固定。只认实际送显的片帧，暂停后的末次回调也算。
  function present(f) {
    if (failed || f > last()) return
    const reached = goal !== null && f === frame(goal)
    if (shown === null && !reached) return
    if (shown !== f || reached) display(reached ? goal : f * stride())
    shown = f
    if (reached) {
      goal = null
      $('stage').classList.remove('pending')
      $('notice').hidden = true
      advance()
    }
  }

  function position(t) {
    goal = t
    if (failed || video.readyState < 1) return
    // 在首尾连点后允许立即反向，不能等到下一格显示才解锁。
    if (frame(t) > 0) $('prev').disabled = false
    if (frame(t) < last()) $('next').disabled = false
    video.playbackRate = rate
    // 同一张 30 帧画面可对应两个刻度。无需重新寻址等一张不会再来的画面。
    if (shown === frame(t) && Math.floor(video.currentTime * 60 / stride()) === shown) {
      return present(shown)
    }
    // 避开 WebM 时间戳取整的帧边界。即使是末帧也不会跨到下一格。
    const seconds = t ? (t + .2) / 60 : 0
    if (video.currentTime !== seconds) video.currentTime = seconds
  }

  function seek(t, play = false) {
    steps.length = 0
    video.pause()
    intent(play)
    position(t)
  }

  function load(version, play, t = target()) {
    const token = ++revision
    video.pause()
    if (request) video.cancelVideoFrameCallback(request)
    steps.length = 0
    shown = null
    goal = t
    source = version
    failed = false
    intent(play)
    for (const b of versions) b.setAttribute('aria-pressed', b.dataset.src === source)
    $('stage').classList.add('pending')
    $('frame').textContent = $('sourceFrame').textContent = $('time').textContent = ''
    scrub.removeAttribute('aria-valuetext')
    $('prev').disabled = $('next').disabled = false
    $('notice').textContent = '载入中…'
    $('notice').hidden = false
    video.muted = true
    video.src = files[source](lion)
    if (canObserve) {
      const observe = (_, info) => {
        if (token !== revision) return
        request = video.requestVideoFrameCallback(observe)
        if (video.currentSrc !== video.src) return
        present(Math.round(info.mediaTime * (60 / stride())))
      }
      request = video.requestVideoFrameCallback(observe)
    }
  }

  video.onloadedmetadata = () => {
    if (goal !== null) position(goal)
  }
  video.oncanplay = video.onseeked = () => {
    if (!canObserve && !video.seeking) present(Math.min(last(), Math.floor(video.currentTime * 60 / stride())))
    advance()
  }
  if (!canObserve) {
    document.querySelector('.hint').textContent = '浏览器不支持核对画面帧号，仅显示播放时间。'
    video.ontimeupdate = video.oncanplay
  }
  video.onended = () => {
    if (!video.ended) return
    intent(false)
    if (shown !== last()) seek(last() * stride())
  }
  video.onerror = () => {
    if (!video.error) return
    failed = true
    intent(false)
    $('stage').classList.add('pending')
    $('notice').textContent = '片源未能载入，点画面重试或切换版本'
    $('notice').hidden = false
  }

  function toggle() {
    if (failed) return load(source, true)
    if (running) {
      intent(false)
      return video.pause()
    }
    if (frame(target()) === last()) return seek(0, true)
    intent(true)
    advance()
  }
  function speed(value) {
    video.defaultPlaybackRate = video.playbackRate = rate = value
    for (const b of speeds) b.setAttribute('aria-pressed', +b.dataset.rate === rate)
  }
  function step(by) {
    const f = frame(target()) + by
    if (f < 0 || f > last()) return
    video.pause()
    intent(false)
    if (goal !== null || video.seeking) steps.push(f * stride())
    else position(f * stride())
  }
  function choose(version) {
    if (version !== source || failed) load(version, running)
  }

  for (const b of versions) b.onclick = () => choose(b.dataset.src)
  for (const b of speeds) b.onclick = () => speed(+b.dataset.rate)
  scrub.oninput = () => {
    const t = +scrub.value
    scrub.value = tick
    seek(t)
  }
  $('stage').onclick = $('play').onclick = toggle
  $('prev').onclick = () => step(-1)
  $('next').onclick = () => step(1)
  $('restart').onclick = () => seek(0, true)
  document.addEventListener('keydown', e => {
    if (e.altKey || e.metaKey || e.ctrlKey) return
    if (e.code === 'Space' && !e.repeat) toggle()
    else if (e.key === 'ArrowLeft') step(-1)
    else if (e.key === 'ArrowRight') step(1)
    else if (/^[123]$/.test(e.key)) choose(versions[+e.key - 1].dataset.src)
    else return
    e.preventDefault()
  })

  function cue(f, name, pair = false) {
    const row = document.createElement('div'), mark = document.createElement('i')
    const label = stamp(f) + (pair ? '→' + stamp(f + 1).slice(1) : '')
    row.className = 'point'
    row.dataset.f = f
    row.innerHTML = '<button class="watch">' + name + '<small>' + label + '</small></button>' +
      '<button class="still" aria-label="定格 ' + stamp(f) + '">定格</button>'
    row.firstElementChild.onclick = () => {
      speed(1)
      seek(2 * (f - 24), true)
    }
    row.lastElementChild.onclick = () => seek(f * 2)
    row.addEventListener('click', () => {
      for (const el of document.querySelectorAll('.point.active,#marks .active')) el.classList.remove('active')
      row.classList.add('active')
      mark.classList.add('active')
    })
    mark.style.left = (2 * f / scrub.max * 100) + '%'
    $('marks').append(mark)
    $('jumps').append(row)
  }

  for (const [id, [name]] of Object.entries(cast)) {
    const link = document.createElement('a')
    link.href = '#' + id
    link.innerHTML = '<img alt="" src="../../v60/art/thumb/' + id + '.webp">' + name
    $('cast').append(link)
  }
  function select() {
    const id = location.hash.slice(1)
    lion = Object.hasOwn(cast, id) ? id : 'red'
    const [name, turn, focus, action] = cast[lion]
    clip = window.Shows61[lion]
    $('name').textContent = name
    $('show').textContent = clip.title
    document.title = name + ' · ' + clip.title + ' · 快动作审片'
    for (const link of $('cast').children) {
      if (link.hash === '#' + lion) link.setAttribute('aria-current', 'page')
      else link.removeAttribute('aria-current')
    }
    scrub.max = 2 * clip.n - 1
    $('jumps').replaceChildren()
    $('marks').replaceChildren()
    cue(turn, '快转', true)
    cue(focus, action)
    cue(clip.catch, '衔取')
    cue(clip.drop, '放信')
    tick = 0
    scrub.value = 0
    scrub.style.setProperty('--pos', '0%')
    speed(1)
    load(source, !matchMedia('(prefers-reduced-motion: reduce)').matches, 0)
  }
  window.addEventListener('hashchange', select)
  select()
})()
