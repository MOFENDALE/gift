const meta = require('../frames')
const { w, h, clips } = meta

Page({
  data: { count: 0, choices: ['原装', '一件', '两件', '三件'], hint: '请稍候' },

  onReady() {
    this.createSelectorQuery().select('#stage').fields({node:true, size:true}).exec(rows => {
      if (this.disposed) return
      const view = rows[0]
      if (!view || !view.node) return this.failed()
      const c = this.canvas = view.node
      this.view = view
      c.width = w * 2
      c.height = h * 2
      this.ctx = c.getContext('2d')
      this.ctx.scale(2, 2)
      this.images = {}
      const load = key => new Promise((ok, fail) => {
        const image = c.createImage()
        image.onload = () => { if (!this.disposed) this.images[key] = image; ok() }
        image.onerror = fail
        image.src = '/assets/' + key + '.png'
      })
      Promise.all([...Object.keys(clips),'bands'].map(load)).then(() => {
        if (this.disposed) return
        this.dir = 1
        this.ready = true
        this.start('idle')
        this.schedule()
      }).catch(() => { if (!this.disposed) this.failed() })
    })
  },
  failed() { this.setData({hint:'图集未就绪，请检查基础库和资源'}) },
  onShow() {
    this.visible = true
    if (this.ready) this.start('idle')
    this.schedule()
  },
  onHide() {
    this.visible = false
    if (this.raf != null) this.canvas.cancelAnimationFrame(this.raf)
    this.raf = null
  },
  onUnload() {
    this.onHide()
    this.disposed = true
    this.images = this.canvas = this.ctx = this.view = null
  },
  start(key) {
    this.key = key
    this.since = Date.now()
    this.index = -1
    this.setData({hint:key === 'idle' ? '轻点金绣，看看它的回应' :
      key === 'tap' ? '听见你啦' : this.dir < 0 ? '向左看' : '向右看'})
  },
  schedule() {
    if (!this.visible || !this.ready || this.raf != null) return
    this.raf = this.canvas.requestAnimationFrame(() => {
      this.raf = null
      if (!this.visible) return
      const clip = clips[this.key]
      const t = Math.max(0, (Date.now() - this.since) * .03)
      if (this.key !== 'idle' && t >= clip.n) this.start('idle')
      else {
        let i = 0
        while (i+1 < clip.frames.length && clip.frames[i+1].t <= t % clip.n) i++
        if (i !== this.index) this.draw(i)
      }
      this.schedule()
    })
  },
  turn(e) {
    if (!this.ready) return
    this.dir = +e.currentTarget.dataset.dir
    this.start(this.dir > 0 && clips.right ? 'right' : 'turn')
  },
  dress(e) {
    this.setData({count:+e.currentTarget.dataset.count})
    if (this.ready && this.index >= 0) this.draw(this.index)
  },
  touch(e) {
    if (this.key !== 'idle' || this.index < 0) return
    const pt = e.touches[0]
    let x = Math.floor(pt.x / this.view.width * (w/8))
    const y = Math.floor(pt.y / this.view.height * (h/8))
    if (this.dir < 0) x = w/8 - 1 - x
    if (x >= 0 && x < w/8 && y >= 0 && y < h/8 &&
        clips.idle.frames[this.index].mask[y*w/8 + x] === '1') this.start('tap')
  },
  draw(i) {
    const c = this.ctx, clip = clips[this.key]
    this.index = i
    c.clearRect(0,0,w,h)
    c.save()
    if (this.dir !== clip.dir) { c.translate(w,0); c.scale(-1,1) }
    c.drawImage(this.images[this.key], i%4*w, Math.floor(i/4)*h, w,h, 0,0,w,h)
    clip.frames[i].pins.forEach(([x,y,a,s,alpha],j) => {
      if (j >= this.data.count || alpha <= 0) return
      c.save()
      c.translate(x,y)
      c.rotate(a * Math.PI/180)
      const edge = Math.min(1,alpha*2)
      c.scale(s*(.12+.88*alpha),s)
      c.globalAlpha = edge*edge*(3-2*edge)
      c.drawImage(this.images.bands,j*160,0,160,224,-80,-40,160,224)
      c.restore()
    })
    c.restore()
  }
})
