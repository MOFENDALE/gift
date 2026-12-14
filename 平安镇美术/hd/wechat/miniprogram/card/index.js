Page({
  data: {
    to: '阿梅',
    from: '小林',
    wish: '桥头那盏灯，年年都为你亮着。愿你一路平安，常回家看看。',
    open: false,
    edit: '',
    knot: null,
    busy: false,
    failed: false,
    noArt: false,
  },
  cover() {
    this.setData({ open: !this.data.open, noArt: false })
  },
  touchArt() {
    if (this.data.open) this.tie()
    else this.cover()
  },
  imageError() {
    this.setData({ noArt: true })
  },
  retryArt() {
    this.setData({ noArt: false })
  },
  write() {
    this.setData({ edit: 'letter' })
  },
  tie() {
    this.setData({ edit: 'knot' })
  },
  cancel() {
    this.setData({ edit: '' })
  },
  remove() {
    this.setData({ edit: '', knot: null, noArt: false })
  },
  save(e) {
    const letter = this.data.edit === 'letter'
    const limits = letter ? { to: 12, from: 12, wish: 40 } : { by: 12, reply: 24 }
    const values = {}
    for (const name of Object.keys(limits)) {
      const value = (e.detail.value[name] || '').trim().replace(/\s+/g, ' ')
      if ((letter && !value) || Array.from(value).length > limits[name]) {
        wx.showToast({ title: !value ? '请填好称呼、署名和祝福' : '字数超出限制', icon: 'none' })
        return
      }
      values[name] = value
    }
    if (letter && (values.to !== this.data.to || values.from !== this.data.from)) values.knot = null
    this.setData(Object.assign({ edit: '', noArt: false }, letter ? values : { knot: values }))
  },
  watch() {
    if (this.data.busy) return
    this.setData({ busy: true, failed: false })
    wx.navigateTo({
      url: '/show/index',
      fail: () => this.setData({ failed: true }),
      complete: () => this.setData({ busy: false }),
    })
  },
})
