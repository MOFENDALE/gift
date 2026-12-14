// Node 驱动页面与真实 JPEG；--native 另跑开发者工具随附的模板/样式编译器，不启动 IDE。
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const { execFileSync } = require('node:child_process')
const { createCanvas, Image, loadImage } = require('@napi-rs/canvas')
const { build, show } = require('./build.cjs')
const root = path.join(__dirname, 'miniprogram')
const read = (name) => fs.readFileSync(path.join(root, name))
const context = { window: {}, console }

function compile() {
  const cli = process.env.WECHAT_DEVTOOLS_CLI
  assert(cli, '请设置 WECHAT_DEVTOOLS_CLI 为开发者工具 cli.bat 的路径')
  const bin = path.join(path.dirname(cli), 'resources/app.asar.unpacked/node_modules/wcc-exec')
  const run = (cmd, args) => execFileSync(path.join(bin, cmd), args, { cwd: root, encoding: 'utf8' })
  const code = run('wcc.exe', ['-d', './card/index.wxml', './show/index.wxml'])
  vm.runInNewContext(code, context)
  assert.match(run('wcsc.exe', ['./app.wxss']), /primary/)
  console.log('原生 wcc、wcsc 编译退出 0')
}

function page(name, env) {
  let p
  vm.runInNewContext(read(`${name}/index.js`).toString(), {
    ...env,
    Page(obj) {
      p = obj
    },
  })
  const render = context.$gwx && context.$gwx(`./${name}/index.wxml`)
  p.setData = (data) => {
    Object.assign(p.data, data)
    if (render) p.ui = JSON.stringify(render(p.data))
  }
  p.setData({})
  p.see = (text) => {
    if (render) assert(p.ui.includes(text), `未显示 ${text}`)
  }
  return p
}

function gift() {
  let warning,
    route,
    requests = 0
  const p = page('card', {
    wx: {
      showToast({ title }) {
        warning = title
      },
      navigateTo(args) {
        route = args
        requests++
      },
    },
  })
  const save = (value) => p.save({ detail: { value } })
  p.see('拆开年礼')
  p.imageError()
  p.see('画面未载入')
  p.retryArt()
  assert(!p.data.noArt)
  p.write()
  save({ to: '  ', from: '我', wish: '福' })
  assert(warning && p.data.edit === 'letter')
  save({ to: '亲'.repeat(13), from: '我', wish: '福' })
  assert.equal(warning, '字数超出限制')
  p.cancel()
  assert.equal(p.data.to, '阿梅')
  p.write()
  save({ to: ' 外婆 ', from: '小林', wish: '等你\n  回家。' })
  assert.equal(p.data.wish, '等你 回家。')
  p.touchArt()
  p.see('外婆，新年好')
  p.see('等你 回家。')
  p.touchArt()
  save({ by: '', reply: '' })
  p.see('一位亲友')
  p.tie()
  save({ by: '外婆', reply: '来吃饭' })
  p.see('/runtime/ribbon.png')
  p.write()
  save({ to: '外婆', from: '小林', wish: '福'.repeat(40) })
  assert.equal(p.data.knot.reply, '来吃饭')
  assert.equal(requests, 0)
  p.watch()
  p.watch()
  assert.equal(requests, 1)
  route.fail()
  route.complete()
  p.see('重试载入演出')
  assert(p.data.open && p.data.failed && !p.data.busy)
  p.watch()
  route.complete()
  assert.equal(route.url, '/show/index')
  assert(!p.data.failed && p.data.knot.by === '外婆')
  p.cover()
  p.cover()
  p.see('来吃饭')
  for (const [to, from] of [
    ['阿梅', '小林'],
    ['阿梅', '小满'],
  ]) {
    p.tie()
    save({ by: '小林', reply: '' })
    p.write()
    save({ to, from, wish: '新春快乐' })
    assert.equal(p.data.knot, null)
  }
  p.tie()
  save({})
  p.tie()
  p.remove()
  assert(!p.data.knot)
  console.log('拆礼、称呼与祝福校验、挂/改/取彩带、换人、丢图和分包失败重试通过')
}

async function play(resource) {
  const story = {}
  vm.runInNewContext(resource('show/runtime/story.js').toString(), { module: story })
  const { width, cues } = story.exports
  const height = (width * 16) / 9
  const canvas = createCanvas(width, height),
    expected = createCanvas(width, height)
  let picker,
    notice,
    speed,
    unavailable = true,
    paused = false
  let lost = true,
    action,
    request,
    audio,
    now = 0,
    back = false
  canvas.createImage = () => {
    const img = new Image()
    const src = Object.getOwnPropertyDescriptor(Image.prototype, 'src').set
    Object.defineProperty(img, 'src', {
      set(url) {
        if (lost) return img.onerror()
        src.call(img, resource(url.slice(1)))
      },
    })
    return img
  }
  const p = page('show', {
    Date: { now: () => now },
    require(name) {
      assert.equal(name, './runtime/story')
      return story.exports
    },
    setTimeout(fn, wait) {
      action = { fn, at: now + wait }
      return action
    },
    clearTimeout(id) {
      if (id === action) action = null
    },
    wx: {
      navigateBack() {
        back = true
      },
      chooseMedia(o) {
        if (unavailable) throw Error('album unavailable')
        picker = o
      },
      showToast({ title }) {
        notice = title
      },
      createVideoContext(id, owner) {
        assert.equal(id, 'film')
        assert.equal(owner, p)
        return {
          playbackRate(n) {
            speed = n
          },
          pause() {
            paused = true
          },
        }
      },
      createSelectorQuery() {
        return {
          in() {
            return this
          },
          select(id) {
            assert.equal(id, '#stage')
            return this
          },
          fields() {
            return this
          },
          exec(cb) {
            request = cb([{ node: canvas }])
          },
        }
      },
      createInnerAudioContext() {
        return (audio = {
          onError(fn) {
            this.fail = fn
          },
          play() {
            assert(resource(this.src.slice(1)).length)
            this.running = true
          },
          pause() {
            this.running = false
          },
          destroy() {
            this.running = false
            this.destroyed = true
          },
        })
      },
    },
  })
  p.onReady()
  await request
  assert.equal(p.data.phase, 'error')
  p.see('重新载入')
  lost = false
  p.retry()
  action.fn()
  await request
  assert.equal(p.data.phase, 'error')
  p.retry()
  await request
  assert.equal(p.data.phase, 'ready')
  p.see(cues.length === 3 ? '静态原画' : '竖片抽帧')
  p.toggle()
  p.sound()
  assert.equal(audio.volume, 0)
  p.sound()
  assert.equal(audio.volume, 1)
  const tiles = []
  for (let i = 0; i < cues.length; i++) {
    if (i) {
      assert.equal(action.at - p.start, Math.round((cues[i] * 1000) / 30))
      now = action.at
      action.fn()
    }
    assert.equal(p.data.number, i + 1)
    if (!(i % 6)) tiles.push(await loadImage(resource(`show/runtime/${i / 6}.jpg`)))
    expected.getContext('2d').drawImage(tiles.at(-1), -(i % 3) * width, -(Math.floor(i / 3) % 2) * height)
    assert(canvas.data().equals(expected.data()), `第 ${i + 1} 格不匹配`)
    if (i === 1) {
      now += 155
      p.onHide()
      assert(!action && !audio.running)
      now += 4000
      p.toggle()
      assert(audio.running && p.start === 4000)
    }
  }
  assert.equal(action.at - p.start, 18000)
  now = action.at
  action.fn()
  assert(audio.destroyed && p.data.phase === 'ended')
  p.see('再看一次')
  p.toggle()
  assert.equal(p.data.number, 1)
  audio.fail()
  assert(p.data.silent && audio.destroyed)
  p.see('配乐不可用')
  now += 18000
  action.fn()
  p.toggle()
  assert(!p.data.silent && audio.running)
  assert.equal(picker, undefined)
  p.selectClip()
  assert(notice.includes('仍可看分镜') && !p.selecting)
  unavailable = false
  notice = ''
  p.selectClip()
  assert(!audio.running && !action)
  assert.equal(picker.sourceType.join(), 'album')
  assert.equal(picker.mediaType.join(), 'video')
  assert.equal(picker.sizeType.join(), 'original')
  picker.fail({ errMsg: 'chooseMedia:fail cancel' })
  picker.complete()
  assert(!notice && !p.data.clip)
  const file = { width: 1080, height: 1920, duration: 18, tempFilePath: 'wxfile://tmp/test.mp4' }
  p.selectClip()
  picker.success({ tempFiles: [{ ...file, width: 1920 }] })
  picker.complete()
  assert(notice.includes('18 秒') && !p.data.clip)
  p.selectClip()
  picker.success({ tempFiles: [file] })
  picker.complete()
  assert.equal(p.data.clip, file.tempFilePath)
  p.see('本机竖片')
  assert(audio.destroyed)
  p.toggle()
  assert.equal(p.data.phase, 'ready')
  p.rate()
  assert.equal(speed, 0.5)
  p.rate()
  assert.equal(speed, 1)
  p.onHide()
  assert(paused)
  p.clipError()
  assert(!p.data.clip && notice.includes('返回分镜'))
  p.see('从相册选竖片试映')
  p.toggle()
  assert(audio.running)
  p.selectClip()
  p.back()
  p.onUnload()
  picker.success({ tempFiles: [file] })
  assert(!p.data.clip)
  assert(back && !p.pictures && audio.destroyed && !action)
  p.retry()
  p.onUnload()
  await request
  assert(!p.pictures && !action)
  console.log(
    `${cues.length} 幅逐像素、丢图/超时恢复、进退后台、18 秒结束/重播、音频降级与重试、选片取消/规格校验/倍速/降级/退出通过`,
  )
}

async function main() {
  await build()
  if (process.argv.includes('--native')) compile()
  for (const file of ['card.jpg', 'letter.jpg', 'ribbon.png'])
    assert((await loadImage(read('runtime/' + file))).width)
  gift()
  await play(read)
  if (process.argv.includes('--fixture')) {
    const dir = fs.mkdtempSync(path.join(__dirname, '.check-')),
      file = path.join(dir, 'test.mp4')
    try {
      execFileSync(process.env.FFMPEG || 'ffmpeg', [
        '-v',
        'error',
        '-f',
        'lavfi',
        '-i',
        'testsrc2=size=1080x1920:rate=30:duration=18',
        '-threads',
        '2',
        '-c:v',
        'libx264',
        '-preset',
        'ultrafast',
        '-crf',
        '28',
        file,
      ])
      console.log('另测合成测试图，不写入分包')
      const files = await show(file)
      await play((name) => files[name])
    } finally {
      if (fs.existsSync(file)) fs.unlinkSync(file)
      fs.rmdirSync(dir)
    }
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
