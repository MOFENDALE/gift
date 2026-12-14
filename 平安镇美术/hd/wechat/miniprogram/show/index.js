const { cues, width } = require('./runtime/story')
const height = (width * 16) / 9
const end = 18000

Page({
  data: {
    phase: 'loading',
    count: cues.length,
    clip: '',
    half: false,
    number: 0,
    muted: false,
    silent: false,
  },
  // Developer preview only. No bundled MP4 path, remote endpoint, storage or automatic album access.
  selectClip() {
    if (this.selecting || this.data.clip || !this.pictures) return
    if (!wx.chooseMedia) return wx.showToast({ title: '请使用配乐分镜', icon: 'none' })
    this.pause()
    this.selecting = true
    const options = {
      count: 1,
      mediaType: ['video'],
      sourceType: ['album'],
      sizeType: ['original'],
      success: ({ tempFiles }) => {
        if (!this.selecting) return
        const file = tempFiles && tempFiles[0]
        if (
          !file ||
          !file.tempFilePath ||
          file.width !== 1080 ||
          file.height !== 1920 ||
          !Number.isFinite(file.duration) ||
          Math.abs(file.duration - 18) > 0.1
        ) {
          wx.showToast({ title: '请选择 18 秒的 1080×1920 原片', icon: 'none' })
          return
        }
        this.release()
        this.setData({ clip: file.tempFilePath, half: false, phase: 'ready', silent: false })
        this.paint(0)
      },
      fail: (e) => {
        if (this.selecting && !/cancel/i.test(e.errMsg))
          wx.showToast({ title: '未选入竖片，仍可看分镜', icon: 'none' })
      },
      complete: () => {
        this.selecting = false
      },
    }
    try {
      wx.chooseMedia(options)
    } catch (e) {
      options.fail(e)
      options.complete()
    }
  },
  rate() {
    const half = !this.data.half
    wx.createVideoContext('film', this).playbackRate(half ? 0.5 : 1)
    this.setData({ half })
  },
  closeClip() {
    this.setData({ clip: '', half: false })
  },
  clipError() {
    this.closeClip()
    wx.showToast({ title: '无法播放，已返回分镜', icon: 'none' })
  },
  onReady() {
    this.retry()
  },
  retry() {
    const ticket = (this.ticket = {})
    const fail = () => {
      if (ticket !== this.ticket) return
      this.ticket = null
      clearTimeout(this.timer)
      this.setData({ phase: 'error' })
    }
    this.timer = setTimeout(fail, 8000)
    this.setData({ phase: 'loading' })
    wx.createSelectorQuery()
      .in(this)
      .select('#stage')
      .fields({ node: true })
      .exec(async (rows) => {
        if (ticket !== this.ticket) return
        try {
          const canvas = rows[0].node
          canvas.width = width
          canvas.height = height
          const pictures = await Promise.all(
            Array.from(
              { length: Math.ceil(cues.length / 6) },
              (_, i) =>
                new Promise((resolve, reject) => {
                  const image = canvas.createImage()
                  image.onload = () => resolve(image)
                  image.onerror = reject
                  image.src = `/show/runtime/${i}.jpg`
                }),
            ),
          )
          if (ticket !== this.ticket) return
          this.g = canvas.getContext('2d')
          this.pictures = pictures
          this.paint(0)
          clearTimeout(this.timer)
          this.ticket = null
          this.setData({ phase: 'ready' })
        } catch (e) {
          fail()
        }
      })
  },
  paint(i) {
    this.g.drawImage(
      this.pictures[Math.floor(i / 6)],
      (i % 3) * width,
      Math.floor((i % 6) / 3) * height,
      width,
      height,
      0,
      0,
      width,
      height,
    )
    this.setData({ number: i + 1 })
  },
  toggle() {
    if (this.data.clip || this.selecting) return
    const phase = this.data.phase
    if (phase === 'playing') return this.pause()
    if (phase === 'loading' || phase === 'error') return
    if (phase !== 'paused') {
      this.ms = 0
      this.setData({ silent: false })
    }
    if (!this.data.silent) {
      try {
        if (!this.audio) {
          const audio = (this.audio = wx.createInnerAudioContext())
          audio.onError(() => {
            if (audio === this.audio) this.silence()
          })
          audio.src = '/show/runtime/home.mp3'
        }
        this.audio.volume = this.data.muted ? 0 : 1
        this.audio.play()
      } catch (e) {
        this.silence()
      }
    }
    this.start = Date.now() - this.ms
    this.setData({ phase: 'playing' })
    this.tick()
  },
  tick() {
    if (this.data.phase !== 'playing') return
    const ms = Math.max(0, Date.now() - this.start)
    let i = 0
    while (i + 1 < cues.length && ms >= Math.round((cues[i + 1] * 1000) / 30)) i++
    if (this.data.number !== i + 1) this.paint(i)
    if (ms >= end) {
      this.setData({ phase: 'ended' })
      this.release()
      return
    }
    const next = i + 1 < cues.length ? Math.round((cues[i + 1] * 1000) / 30) : end
    this.timer = setTimeout(() => this.tick(), next - ms)
  },
  sound() {
    this.setData({ muted: !this.data.muted })
    if (this.audio) this.audio.volume = this.data.muted ? 0 : 1
  },
  silence() {
    this.setData({ silent: true })
    this.release()
  },
  release() {
    const audio = this.audio
    this.audio = null
    if (audio) audio.destroy()
  },
  pause() {
    if (this.data.phase !== 'playing') return
    clearTimeout(this.timer)
    this.ms = Math.max(0, Date.now() - this.start)
    this.setData({ phase: 'paused' })
    if (this.audio) this.audio.pause()
  },
  back() {
    wx.navigateBack()
  },
  onHide() {
    if (this.data.clip) wx.createVideoContext('film', this).pause()
    this.pause()
  },
  onUnload() {
    this.selecting = false
    this.ticket = null
    clearTimeout(this.timer)
    this.release()
    this.g = this.pictures = null
  },
})
