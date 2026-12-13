const cardModel = require('./card')
const scene = require('./scene')

Page({
  data: {
    titles: scene.days.map(show => show.title),
    day: 1,
    show: scene.days[1],
    draftGuest: '',
    mode: 'receive',
    phase: 'ready',
    sceneReady: false,
    muted: false,
    notice: '',
    name: '',
    blessing: '',
    draftName: '',
    draftBlessing: '',
    ribbonCount: 0,
    ribbonNames: '',
    hasGifted: false,
    guestId: cardModel.FRIENDS[0].id,
    guestName: cardModel.FRIENDS[0].name,
    friends: cardModel.FRIENDS
  },

  onLoad() {
    let saved
    try {
      saved = wx.getStorageSync(cardModel.STORAGE_KEY)
    } catch (error) {
      this.setData({ notice: '暂时读不到本地记录。' })
    }
    this.card = cardModel.restore(saved, saved && Number.isInteger(saved.day) ? saved.day : scene.today())
    this.idleSince = Date.now()
    this.updateCard({ guestId: this.card.guestId })
  },

  onShow() {
    this.visible = true
    this.scheduleFrame()
  },

  onReady() {
    this.createSelectorQuery().select('#stage').fields({ node: true, size: true }).exec(rows => {
      if (this.disposed) return
      const view = rows && rows[0]
      if (!view || !view.node || !view.width || !view.height) {
        this.sceneUnavailable()
        return
      }
      const canvas = view.node
      this.canvas = canvas
      this.context = scene.prepareCanvas(canvas)

      this.loadImages(scene.ART.filter(name => !scene.EVE_CAST.includes(name))).then(images => {
        if (this.disposed) return
        this.art = images
        this.prepareShow()
        this.scheduleFrame()
      }).catch(() => this.sceneUnavailable())
    })
  },

  loadImages(names) {
    return Promise.all(names.map(name => new Promise((resolve, reject) => {
      const bitmap = this.canvas.createImage()
      bitmap.onload = () => resolve([name, bitmap])
      bitmap.onerror = reject
      bitmap.src = '/assets/' + name + '.png'
    }))).then(Object.fromEntries)
  },

  prepareShow() {
    // 除夕三张整身原画解码约 25 MiB。切走后释放引用；晚到的结果不能覆盖别场。
    this.noScene = false
    if (this.card.day !== 0) {
      for (const name of scene.EVE_CAST) delete this.art[name]
    } else if (!this.art.supper) {
      this.setData({ sceneReady: false })
      if (!this.castLoading) {
        this.castLoading = this.loadImages(scene.EVE_CAST).then(images => {
          if (this.disposed || this.card.day !== 0) return
          Object.assign(this.art, images)
          this.setData({ sceneReady: true })
        }).catch(() => {
          if (this.card.day === 0) this.sceneUnavailable()
        }).finally(() => { this.castLoading = null })
      }
      return
    }
    this.setData({ sceneReady: true })
    this.drawFrame(Date.now())
  },

  onHide() {
    this.visible = false
    this.cancelFrame()
    if (this.startedAt) this.finishShow()
  },

  onUnload() {
    this.disposed = true
    this.visible = false
    this.cancelFrame()
    if (this.audio) this.audio.destroy()
  },

  sceneUnavailable() {
    if (this.disposed) return
    this.noScene = true
    this.setData({ notice: '演出素材未能加载，可以直接看祝福。' })
    if (this.startedAt) this.finishShow()
  },

  scheduleFrame() {
    if (!this.visible || !this.canvas || !this.art || this.frameId != null) return
    this.frameId = this.canvas.requestAnimationFrame(() => {
      this.frameId = null
      if (!this.visible) return
      const now = Date.now()
      if (now - (this.lastFrameAt || 0) >= 31) this.drawFrame(now)
      this.scheduleFrame()
    })
  },

  cancelFrame() {
    if (this.canvas && this.frameId != null) this.canvas.cancelAnimationFrame(this.frameId)
    this.frameId = null
  },

  drawFrame(now) {
    if (!this.art) return
    if (this.startedAt) {
      const elapsed = now - this.startedAt
      if (elapsed >= scene.durationFor(this.card.day)) this.finishShow()
      else if (elapsed >= scene.blessingFor(this.card.day) && this.data.phase === 'performing') {
        this.setData({ phase: 'blessing' })
      }
    }
    this.lastFrameAt = now
    scene.render(this.context, this.art, now - (this.startedAt || this.idleSince), {
      day: this.card.day,
      recipient: this.data.guestName,
      cover: this.data.mode === 'receive' && !this.startedAt && !this.hasPerformed,
      playing: Boolean(this.startedAt),
      finished: this.data.mode === 'receive' && this.data.phase === 'greeting' && this.hasPerformed,
      count: this.card.ribbons.length,
      ribbonAge: this.ribbonAt ? now - this.ribbonAt : Infinity,
      patAge: this.patAt ? now - this.patAt : Infinity
    })
  },

  updateCard(extra) {
    const guestId = extra && extra.guestId || this.data.guestId
    const guest = cardModel.FRIENDS.find(friend => friend.id === guestId) || cardModel.FRIENDS[0]
    this.setData({
      ...(extra || {}),
      day: this.card.day,
      show: scene.days[this.card.day],
      seconds: scene.durationFor(this.card.day) / 1000,
      name: this.card.name,
      blessing: this.card.blessing,
      ribbonCount: this.card.ribbons.length,
      ribbonNames: cardModel.FRIENDS.filter(friend => this.card.ribbons.includes(friend.id)).map(friend => this.card.signed[friend.id]).join('、'),
      hasGifted: this.card.ribbons.includes(guest.id),
      guestId: guest.id,
      guestName: this.card.guests[guest.id]
    })
  },

  chooseDay(event) {
    const day = Number(event.detail.value)
    if (!Number.isInteger(day) || !scene.days[day] || day === this.card.day || this.data.mode !== 'receive') return
    if (this.startedAt) this.finishShow()
    this.hasPerformed = false
    this.idleSince = Date.now()
    this.card = cardModel.restore(this.card, day)
    this.updateCard({ phase: 'ready', notice: '' })
    if (this.art) this.prepareShow()
  },

  saveCard(next) {
    try {
      wx.setStorageSync(cardModel.STORAGE_KEY, next)
      this.card = next
      return true
    } catch (error) {
      this.setData({ notice: '本地保存失败，请再试一次。' })
      return false
    }
  },

  startShow() {
    if (this.data.mode !== 'receive' || this.startedAt) return
    if (this.noScene) {
      this.finishShow()
      return
    }
    if (!this.data.sceneReady) return
    this.patAt = null
    this.startedAt = Date.now()
    this.hasPerformed = true
    this.setData({ phase: 'performing', notice: '' })
    try {
      if (!this.audio) {
        this.audio = wx.createInnerAudioContext()
      }
      const src = '/assets/' + scene.musicFor(this.card.day)
      if (this.audio.src !== src) this.audio.src = src
      this.audio.volume = this.data.muted ? 0 : .75
      this.audio.play()
    } catch (error) {
      // 演出按本地时间推进，音频不可用时仍可接狮。
    }
    this.drawFrame(Date.now())
  },

  finishShow() {
    this.startedAt = null
    this.idleSince = Date.now()
    if (this.audio) this.audio.stop()
    this.setData({ phase: 'greeting' })
  },

  skipShow() {
    if (this.data.mode !== 'receive') return
    this.hasPerformed = false
    this.finishShow()
  },

  patLion() {
    if (!this.startedAt) this.patAt = Date.now()
  },

  toggleSound() {
    const muted = !this.data.muted
    if (this.audio) this.audio.volume = muted ? 0 : .75
    this.setData({ muted })
  },

  giftRibbon() {
    if (this.data.mode !== 'receive' || this.data.phase !== 'greeting') return
    const next = cardModel.giveRibbon(this.card, this.data.guestId)
    if (next === this.card || !this.saveCard(next)) return
    this.ribbonAt = Date.now()
    this.patAt = this.ribbonAt
    this.updateCard({ notice: '' })
  },

  openOwner() {
    this.drafts = {}
    if (this.startedAt) this.finishShow()
    this.hasPerformed = false
    this.updateCard({
      mode: 'owner', phase: 'ready',
      draftGuest: this.data.guestName,
      draftName: this.card.name, draftBlessing: this.card.blessing, notice: ''
    })
    if (this.art) this.drawFrame(Date.now())
  },

  editGuest(event) {
    this.setData({ draftGuest: event.detail.value })
  },

  editName(event) {
    this.setData({ draftName: event.detail.value })
  },

  editBlessing(event) {
    this.setData({ draftBlessing: event.detail.value })
  },

  chooseGuest(event) {
    const guestId = event.currentTarget.dataset.id
    if (guestId === this.data.guestId || !cardModel.FRIENDS.some(friend => friend.id === guestId)) return
    const next = cardModel.restore(this.card, this.card.day, guestId)
    this.drafts[this.data.guestId] = { guest: this.data.draftGuest, blessing: this.data.draftBlessing }
    const draft = this.drafts[guestId]
    this.updateCard({ guestId, draftGuest: draft ? draft.guest : next.guests[guestId], draftBlessing: draft ? draft.blessing : next.blessing })
  },

  sharePainting() {
    if (!this.art || this.data.exporting || this.startedAt) return
    this.setData({ exporting: true, notice: '' })
    const done = () => this.setData({ exporting: false })
    const fail = () => {
      done()
      this.setData({ notice: '年画生成失败，请重试。' })
    }
    const card = this.card
    this.createSelectorQuery().select('#painting').fields({ node: true }).exec(rows => {
      if (this.disposed) return
      try {
        const canvas = rows[0].node
        scene.drawPostcard(canvas, this.art, card)
        wx.canvasToTempFilePath({
          canvas, width: canvas.width, height: canvas.height,
          destWidth: canvas.width, destHeight: canvas.height, fileType: 'png',
          success: ({ tempFilePath }) => {
            if (this.disposed) return
            done()
            const preview = () => wx.previewImage({ urls: [tempFilePath], fail })
            if (!wx.showShareImageMenu) return preview()
            wx.showShareImageMenu({
              path: tempFilePath,
              fail: error => { if (!/cancel/.test(error.errMsg)) preview() }
            })
          },
          fail
        }, this)
      } catch (error) {
        fail()
      }
    })
  },

  openCard() {
    const next = cardModel.edit(this.card, this.data.draftName, this.data.draftBlessing, this.data.guestId, this.data.draftGuest)
    if (!next) {
      this.setData({ notice: '请填好朋友名字、落款和拜年祝福。' })
      return
    }
    if (!this.saveCard(next)) return
    this.idleSince = Date.now()
    this.hasPerformed = false
    this.updateCard({ mode: 'receive', phase: 'ready', notice: '' })
    if (this.art) this.drawFrame(Date.now())
  }
})
