const source = require('./source')
const film = require('./runtime/film/show')
const motion = require('./runtime/actor/motion')
const tug = require('./runtime/people/tug')

Page({
  data: {
    ready: false,
    playing: false,
    started: false,
    ended: false,
    muted: false,
    silent: false,
    message: '正在准备灯火…',
  },
  onReady() {
    this.retry()
  },
  retry() {
    const id = (this.version = (this.version || 0) + 1)
    this.setData({ ready: false, error: false, message: '正在准备灯火…' })
    wx.createSelectorQuery()
      .in(this)
      .select('#screen')
      .fields({ node: true })
      .exec(async (rows) => {
        if (id !== this.version) return
        try {
          const canvas = (this.canvas = rows[0].node)
          canvas.width = 800
          canvas.height = 450
          this.g = canvas.getContext('2d')
          const assets = {}
          await Promise.all(
            film.assets.map(
              (name) =>
                new Promise((resolve, reject) => {
                  const image = canvas.createImage()
                  image.onload = () => {
                    assets[name] = image
                    resolve()
                  }
                  image.onerror = reject
                  image.src = source(name)
                }),
            ),
          )
          if (id !== this.version) return
          this.assets = assets
          this.ms = 0
          this.at = -1
          this.paint(0)
          this.setData({ ready: true, message: '12 秒 · 可横屏观看' })
        } catch (e) {
          if (id === this.version) this.setData({ error: true, message: '画面载入失败，请重试' })
        }
      })
  },
  sound() {
    this.setData({ muted: !this.data.muted })
    if (this.audio) this.audio.volume = this.data.muted ? 0 : 0.85
  },
  toggle() {
    if (!this.data.ready) return
    if (this.data.playing) return this.pause()
    if (this.data.ended) this.ms = 0
    const silent = () => {
      if (this.version) this.setData({ muted: true, silent: true, message: '声音不可用，继续无声播放' })
    }
    try {
      if (!this.audio) {
        const a = (this.audio = wx.createInnerAudioContext())
        a.onError(silent)
        a.src = '/winter/runtime/sound/home.mp3'
      }
      this.audio.volume = this.data.muted ? 0 : 0.85
      if (this.data.ended) this.audio.stop()
      this.audio.play()
    } catch (e) {
      silent()
    }
    this.start = Date.now() - this.ms
    this.setData({ started: true, playing: true, ended: false })
    this.tick()
  },
  tick() {
    if (!this.data.playing) return
    this.ms = Math.max(0, Date.now() - this.start)
    this.paint(Math.min(359, Math.floor(this.ms * 0.03)))
    if (this.ms >= 12000) {
      this.setData({ playing: false, ended: true })
      this.id = null
      if (this.audio) this.audio.stop()
    } else this.id = this.canvas.requestAnimationFrame(() => this.tick())
  },
  paint(f) {
    if (this.at === f) return
    film.draw(this.g, this.assets, f, motion, tug, 'C')
    this.at = f
  },
  pause() {
    if (!this.data.playing) return
    if (this.id != null) this.canvas.cancelAnimationFrame(this.id)
    this.id = null
    this.setData({ playing: false })
    if (this.audio) this.audio.pause()
  },
  onHide() {
    this.pause()
  },
  onUnload() {
    this.version = 0
    this.pause()
    if (this.audio) this.audio.destroy()
    this.audio = this.g = this.canvas = this.assets = null
  },
})
