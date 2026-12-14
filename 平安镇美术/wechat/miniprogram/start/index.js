Page({
  enter() {
    if (this.data.busy) return
    this.setData({ busy: true })
    wx.navigateTo({
      url: '/winter/index',
      fail: () => wx.showToast({ title: '未能载入试片，请重试', icon: 'none' }),
      complete: () => this.setData({ busy: false }),
    })
  },
})
