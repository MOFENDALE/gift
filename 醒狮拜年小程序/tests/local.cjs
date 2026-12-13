const assert = require('node:assert/strict')
const model = require('../miniprogram/pages/bainian/card')
const scene = require('../miniprogram/pages/bainian/scene')
const { footstep } = require('../miniprogram/pages/bainian/festival')

assert.deepEqual(model.restore({ ribbons: ['mei', 'mei', 'unknown'] }).ribbons, ['mei'])
assert.equal(model.edit(model.restore(), ' ', '有福'), null)
assert.equal(model.edit(model.restore(), '好'.repeat(13), '福'.repeat(41)).blessing.length, 40)
assert.equal(scene.durationFor(0), 26000)
assert.equal(scene.blessingFor(0), 23000)
assert.equal(scene.DURATION, 18000)
assert.equal(scene.BLESSING_AT, 13500)
assert.ok(scene.DRUM_BEATS.includes(scene.SCROLL_AT))
assert.ok(scene.poseAt(11100, true).turn > 0 && scene.poseAt(11360, true).turn < 0)
assert.ok(scene.poseAt(12260, true).headY > scene.poseAt(12620, true).headY + 10)
const keyPoses = [2640, 4870, scene.TAKEOFF_AT, scene.CATCH_AT, scene.FRONT_LAND_AT, 6150]
assert.deepEqual(keyPoses.map(time => scene.poseAt(time, true).stance), [0, 1, 2, 3, 4, 5])
assert.ok(scene.poseAt(4870, true).headY > scene.poseAt(2640, true).headY + 15)
const caught = scene.poseAt(scene.CATCH_AT, true)
assert.equal(caught.rise, 1)
assert.ok(caught.headY < -42 && caught.pawTurn < 0)
assert.ok(caught.jaw > .5)
// 尾根刹住时，尾梢仍向外送。待机首尾及轻拍均沿同一条时间轴取样。
const spine = (t, performing, pat) => scene.spineAt(scene.poseAt(t, performing, pat), t, pat)
assert.deepEqual(spine(0, false), spine(scene.IDLE_PERIOD, false))
const catchTail = spine(scene.CATCH_AT, true).tail
const releaseTail = spine(scene.CATCH_AT + 190, true).tail
assert.ok(releaseTail[0] < catchTail[0] && releaseTail[3] > catchTail[3])
assert.ok(spine(11550, false).hipY < 0 && spine(11550, false).shoulderY > 0)
assert.deepEqual(scene.jointAt(1, 2, 1, 2, 9), { x: 1, y: 2 })
assert.ok(scene.jointAt(0, 0, 0, 15, 9).x > scene.jointAt(0, 0, 0, 30, 9).x)
// 正向、反向和屈曲时，每段投影不能超过各自的骨长。
for (const bone of [6.6, 9.75, 13.5, 16]) {
  for (const bend of [-bone, bone]) {
    for (const span of [.1, 1, 1.8, 2]) {
      const x = span * bone * .6
      const y = span * bone * .8
      const joint = scene.jointAt(0, 0, x, y, bend, bone)
      assert.ok(Math.hypot(joint.x, joint.y) <= bone + 1e-8)
      assert.ok(Math.hypot(x - joint.x, y - joint.y) <= bone + 1e-8)
    }
  }
}
for (const stride of [-8, 8]) {
  for (const near of [true, false]) {
    const start = near ? .5 : 0
    const planted = phase => 2 * phase * stride + footstep(2 * Math.PI * phase, stride, near).x
    assert.ok(Math.abs(planted(start) - planted(start + .49)) < 1e-8)
  }
}
// 歪头或被轻拍时，掌心仍在狮头局部坐标的同一处。
for (const age of [Infinity, 155, 310, 490]) {
  const pose = scene.poseAt(6940, false, age)
  const dx = pose.pawX - pose.headX - 49
  const dy = pose.pawY - pose.headY - 71
  assert.ok(Math.abs(dx * Math.cos(pose.turn) + dy * Math.sin(pose.turn) + 32) < .001)
  assert.ok(Math.abs(dy * Math.cos(pose.turn) - dx * Math.sin(pose.turn) + 26) < .001)
}
const frontFoot = scene.FEET.find(foot => foot.front)
const rearFoot = scene.FEET.find(foot => !foot.front)
assert.notDeepEqual(scene.footAt(300, frontFoot, 0, true), scene.footAt(300, rearFoot, 0, true))
const plantedX = time => scene.poseAt(time, true).x + scene.footAt(time, rearFoot, 0, true).x
assert.ok(Math.abs(plantedX(25) - plantedX(65)) <= 1)
// 采青时后脚锁在原地。前爪收至胸前，逐次回到地面。
for (const foot of scene.FEET.filter(foot => !foot.front)) {
  const planted = scene.poseAt(scene.TAKEOFF_AT, true).x + scene.footAt(scene.TAKEOFF_AT, foot, 0, true).x
  for (let time = scene.TAKEOFF_AT; time <= scene.LAND_AT; time += 10) {
    const pose = scene.poseAt(time, true)
    const step = scene.footAt(time, foot, pose.rise, true)
    assert.ok(Math.abs(pose.x + step.x - planted) < .001)
    assert.equal(pose.y + step.y, 55)
    if (time >= 5370 && time <= 5740) {
      assert.equal(pose.rise, 1)
      assert.ok(scene.footAt(time, frontFoot, pose.rise, true).y < -50)
    }
  }
}
assert.ok(scene.footAt(scene.FRONT_LAND_AT, frontFoot, 0, true).y < -5)
assert.ok(Math.abs(scene.footAt(scene.LAND_AT, frontFoot, 0, true).y) < .001)
assert.equal(scene.poseAt(scene.LAND_AT, true).rise, 0)
assert.equal(scene.poseAt(scene.DURATION, true).stance, 0)
assert.equal(scene.shotAt(0, false), 'parlor')
assert.equal(scene.frontView(0, false), false)
assert.deepEqual(scene.poseAt(0, false), scene.poseAt(scene.IDLE_PERIOD, false))
assert.ok(scene.poseAt(1400, false).gaze)
assert.ok(scene.poseAt(2340, false).pawY >= 60 && scene.poseAt(2340, false).pawY < 80)
assert.equal(scene.poseAt(6940, false).blink, 1)
assert.ok(scene.poseAt(11550, false).headY > 12)
assert.equal(scene.poseAt(0, false, 250).blink, 1)
assert.equal(scene.frontView(scene.CATCH_AT, true), false)
assert.equal(scene.frontView(8100, true), false)
assert.equal(scene.frontView(8650, true), true)
assert.equal(scene.poseAt(scene.BOW_AT, true).blink, 1)
assert.equal(scene.poseAt(scene.BLESSING_AT, true).blink, 0)
const attempt = scene.poseAt(3400, true)
assert.equal(attempt.rise, 0)
assert.ok(attempt.pawY >= 80 && attempt.pawY < 95 && attempt.pawX > 0 && attempt.gaze)
assert.equal(scene.poseAt(3700, true).blink, 1)
assert.equal(scene.poseAt(3700, true).smile, false)
assert.equal(scene.poseAt(scene.BOW_AT, true).smile, true)
assert.equal(scene.poseAt(6940, false).smile, true)
const closing = [0, 35, 70, 105, 140].map(ms => scene.poseAt(0, false, 35 + ms).blink)
assert.ok(closing.every((value, i) => !i || value > closing[i - 1]))
assert.ok(scene.poseAt(0, false, 725).blink > 0)
assert.equal(scene.poseAt(0, false, 900).blink, 0)
assert.ok(scene.poseAt(11550, false).jaw > .65)
assert.ok(scene.poseAt(6940, false).jaw > -.25)
assert.ok(scene.poseAt(0, false, 310).jaw > 0)
assert.ok(scene.poseAt(7730, false).jaw < -.9)
assert.ok(scene.poseAt(8110, false).jaw > 0)
assert.ok(scene.poseAt(scene.CATCH_AT + 135, true).jaw < -.8)
assert.deepEqual([3900, 4270, 4550].map(t => scene.poseAt(t, true).x), [78, 87, 96])
assert.equal(plantedX(3910), plantedX(4250))
assert.ok(scene.poseAt(8100, true).turnProgress > 0)
assert.equal(scene.poseAt(8370, true).turnProgress, 1)
assert.equal(scene.shotAt(800, true), 'canal')
assert.equal(scene.shotAt(2440, true), 'door')
assert.equal(scene.shotAt(9300, true), 'front')
assert.ok(scene.DRUM_BEATS.includes(scene.TAKEOFF_AT))
assert.ok(scene.DRUM_BEATS.includes(scene.LAND_AT))

const fs = require('node:fs')
const path = require('node:path')
const asset = name => fs.readFileSync(path.join(__dirname, '../miniprogram/assets', name))
// 离线生成的单声道 MPEG-1 Layer III 文件，扣除 LAME 记录的编码延迟和尾部填充。
for (const [day, show] of scene.days.entries()) {
  const filename = scene.musicFor(day)
  const music = asset(filename)
  const info = music.indexOf('Info')
  assert.ok(info >= 21)
  assert.equal(music[info - 19] & 12, 8) // 32 kHz
  assert.equal(music.readUInt32BE(info + 12), music.length - (info - 21))
  const padding = music.readUIntBE(info + 141, 3)
  const audibleSamples = music.readUInt32BE(info + 8) * 1152 - (padding >> 12) - (padding & 4095)
  assert.equal(audibleSamples / 32, scene.durationFor(day), show.title)
}
const art = {}
for (const name of scene.ART) {
  const png = asset(name + '.png')
  art[name] = { width: png.readUInt32BE(16), height: png.readUInt32BE(20) }
}
const context = {
  save() {}, restore() {}, translate() {}, rotate() {}, scale() {},
  rect() {}, clip() {}, fillText() {},
  beginPath() {}, closePath() {}, moveTo() {}, lineTo() {}, fill() {}, fillRect() {}, ellipse() {},
  drawImage(image, ...args) {
    assert.ok(image && args.every(Number.isFinite))
    if (args.length === 8) {
      const [x, y, w, h, , , width, height] = args
      if (image === art.people && x === 288) assert.equal(width, w === 68 ? 14 : 16.4)
      if (image === art.parts && y === 255) {
        assert.ok(height <= 28)
        assert.ok(Math.abs(h - height * 1.25) < 1e-8)
      }
      assert.ok(x >= 0 && y >= 0 && x + w <= image.width && y + h <= image.height)
    }
  }
}
const canvas = { getContext: () => context }
scene.prepareCanvas(canvas)
assert.equal(canvas.width, scene.WIDTH * 6)
assert.equal(canvas.height, scene.HEIGHT * 6)
assert.equal(context.imageSmoothingEnabled, false)
for (let t = 0; t < scene.IDLE_PERIOD; t += 1000 / 30) {
  scene.render(context, art, t, {
    playing: false, finished: false, count: 2, ribbonAge: Infinity, patAge: t % 3110
  })
}
assert.equal(scene.days.length, 16)
assert.equal(new Set(scene.days.map(day => day.motto)).size, 16)
assert.equal(scene.today(Date.UTC(2027, 1, 4, 16)), 0)
assert.equal(scene.today(Date.UTC(2027, 1, 20, 15, 59)), 15)
assert.equal(scene.today(Date.UTC(2027, 1, 20, 16)), 1)
assert.equal(model.restore({ blessing: '旧卡祝福' }).blessing, '旧卡祝福')
for (const [day, show] of scene.days.entries()) {
  assert.ok(show.caption && show.title && show.blessing.length <= 40)
  for (let frame = 0; frame < scene.durationFor(day) * 30 / 1000; frame++) {
    scene.render(context, art, frame * 1000 / 30, {
      day, playing: true, finished: false, count: 2, ribbonAge: Infinity, patAge: Infinity
    })
  }
}

// 两个步幅的交界处不能让狮子退回起点。开门特写中，门扇应当遮住门后的归家人。
const drawEve = require('../miniprogram/pages/bainian/eve')
function rushX(seconds) {
  let position
  drawEve(context, art, seconds, {}, motion => { position = motion.x + motion.stride })
  return position
}
assert.deepEqual([9.31, 10.02, 10.91].map(rushX), [114, 94, 74])
assert.ok(Math.abs(rushX(10.019) - rushX(10.021)) < .01)
const doorShot = []
drawEve({ ...context, drawImage: (image, x) => {
  if (image === art.reunion) doorShot.push('person')
  if (image === art.eve && (x === 451 || x === 539)) doorShot.push('door')
} }, art, 11.03, {})
assert.ok(doorShot.includes('person'))
assert.deepEqual(doorShot.slice(-2), ['door', 'door'])
// 饺子送入口时门应保持关闭，只在花灯遮挡下切至开门的下一景。
for (const t of [19300, 19600, 19800, 19860, 19999, 20000, 20200]) {
  const leaves = []
  scene.render({ ...context, drawImage(image, x, y, w, h, left, top, width) {
    if (image === art.eve && (x === 451 || x === 539)) leaves.push(width)
  } }, art, t, { day: 0, playing: true, count: 0 })
  assert.deepEqual(leaves, t < 20000 ? [44, 44] : [4, 4])
}

// 松口后灯座不跟着狮头移动，重播元宵会把谜笺翻回正面。
function lampPosition(time) {
  const stack = []
  let last, position
  scene.render({ ...context,
    save() { stack.push(last) },
    restore() { last = stack.pop() },
    translate(x, y) { last = [x, y] },
    drawImage(image, x, y, w, h, left, top) {
      if (image === art.eve && x === 241 && y === 17 && top === 9) position = last
    }
  }, art, time, { day: 0, playing: true, recipient: '阿梅', count: 0 })
  return position
}
const restingLamp = lampPosition(23620)
assert.ok(restingLamp)
assert.notDeepEqual(lampPosition(22500), restingLamp)
for (let t = 23620; t <= 26000; t += 20) assert.deepEqual(lampPosition(t), restingLamp)
for (const t of [13499, 13500, 15100, 0]) {
  const ink = []
  scene.render({ ...context, fillText: text => ink.push(text) }, art, t, { day: 15, playing: true, count: 0 })
  assert.equal(ink.includes(scene.days[15].answer), t >= scene.blessingFor(15))
}

// 过桥时狮头与后胯分层，拜礼时后腿和尾巴应始终在场。
function layersAt(time, image, finished = false) {
  const frames = []
  scene.render({
    ...context,
    drawImage(bitmap, x, y, w) {
      if (bitmap === image && y % 186 === 0) frames.push(3 * y / 186 + x / w)
    }
  }, art, time, { playing: !finished, finished, count: 3, ribbonAge: Infinity, patAge: Infinity })
  return frames
}
assert.deepEqual(layersAt(100, art.turns), [0, 3])
assert.deepEqual(layersAt(480, art.turns), [13, 14])
assert.deepEqual(layersAt(600, art.turns), [14, 9])
assert.deepEqual(layersAt(850, art.turns), [2])
assert.deepEqual(layersAt(1000, art.turns), [19])
assert.deepEqual(layersAt(1250, art.turns), [20])
const turnFrames = new Set()
for (let time = 7830; time < 8370; time += 10) {
  for (const frame of layersAt(time, art.turns)) turnFrames.add(frame)
}
assert.deepEqual([...turnFrames], [4, 15, 5, 16, 6, 17, 7, 18, 8])
assert.ok(layersAt(scene.CATCH_AT, art.front).includes(2))
for (const t of [7830, 8140, 8660, scene.BOW_AT, scene.BLESSING_AT]) {
  assert.deepEqual(layersAt(t, art.body), [0])
}
// 每条腿两段袖子，近远后爪各一，尾身三节加一束尾绒。
function checkLimbs(time, playing, finished = false) {
  const pieces = []
  scene.render({
    ...context,
    drawImage(image, x, y) {
      if (image === art.parts) pieces.push([x, y])
    }
  }, art, time, { playing, finished, count: 3, ribbonAge: Infinity, patAge: Infinity })
  assert.equal(pieces.filter(([, y]) => y === 255).length, 8)
  assert.deepEqual(pieces.filter(([, y]) => y === 224), [[338, 224], [370, 224]])
  assert.deepEqual(pieces.filter(([, y]) => y === 225 || y === 222), [[442, 225], [442, 225], [465, 225], [410, 222]])
}
for (const t of [0, 6940, 11550]) checkLimbs(t, false)
// 扑空用整身姿势，不应再叠八截旧袖子。先钉脚，再压肩；小步靠近才重新抬爪。
const idle = t => scene.poseAt(t, false)
assert.ok(idle(840).gaze > 0 && idle(840).headX === 0)
assert.ok(idle(2350).pawX < idle(1660).pawX)
assert.ok(idle(2910).jaw < -.9 && idle(2910).lookDown && idle(3240).gaze > 0)
assert.ok(idle(2720).headY > idle(2590).headY)
assert.ok(idle(4680).pounce.hipX < idle(2720).pounce.hipX)
for (let t = 2590; t < 5110; t += 10) assert.deepEqual([idle(t).pawX, idle(t).pawY], [9, 110])
const exposure = require('../miniprogram/pages/bainian/exposure')
assert.deepEqual([12.54, 13.29, 14.04].map(rushX), [74, 92, 110])
assert.ok(Math.abs(rushX(13.289) - rushX(13.291)) < .01)
for (const [key, starts, w, h] of [
  ['supper', exposure.supper, 208, 216], ['offer', exposure.offer, 192, 136],
  ['reunion', exposure.reunion, 304, 232], ['pounce', exposure.pounce.slice(0, -1).map(c => c[0]), 192, 123]
]) {
  assert.ok(Math.max(art[key].width, art[key].height) <= 2048)
  const seen = new Set()
  for (const [i, ms] of starts.entries()) {
    const frames = []
    const time = key === 'reunion' ? 12460 + ms : ms
    scene.render({ ...context, drawImage(image, sx, sy, width, height, ...args) {
      if (image === art[key] && !(key === 'pounce' && width === 132)) {
        assert.equal(width, w)
        assert.equal(height, h)
        frames.push(sy / h * image.width / w + sx / w)
      }
      if (key === 'pounce' && image === art.parts) assert.notEqual(sy, 255)
      context.drawImage(image, sx, sy, width, height, ...args)
    } }, art, time, { day: key === 'pounce' ? 1 : 0, playing: key !== 'pounce', count: 3 })
    assert.deepEqual(frames, [key === 'pounce' ? exposure.pounce[i][1] : i], `${key} @ ${time}ms`)
    seen.add(frames[0])
  }
  assert.ok(seen.size >= 30)
}
for (const t of [100, 850, 3400, scene.CATCH_AT, 7830, 8140, 8660, scene.BOW_AT, 10140, 10510, scene.BLESSING_AT]) checkLimbs(t, true)
checkLimbs(0, false, true)
function scrollWidth(time) {
  let width = 0
  scene.render({
    ...context,
    drawImage(image, x, y, w) {
      if (image === art.scroll && x < 232) width = w
    }
  }, art, time, { playing: true, finished: false, count: 0 })
  return width
}
assert.equal(scrollWidth(scene.BOW_AT), 0)
assert.ok(scrollWidth(13000) > 0 && scrollWidth(13000) < 232)
assert.equal(scrollWidth(scene.BLESSING_AT), 232)
assert.equal(scrollWidth(15450), 232)
assert.equal(scrollWidth(scene.DURATION), 0)

let options
let storage
global.Page = page => { options = page }
global.wx = {
  getStorageSync: () => storage,
  setStorageSync: (key, value) => {
    assert.equal(key, model.STORAGE_KEY)
    storage = structuredClone(value)
  },
  createInnerAudioContext: () => ({ play() {}, stop() {}, destroy() {} })
}
require('../miniprogram/pages/bainian/index')

function page() {
  const instance = { ...options, data: structuredClone(options.data) }
  instance.setData = changes => Object.assign(instance.data, changes)
  instance.onLoad()
  return instance
}

const local = page()
local.chooseDay({ detail: { value: '1' } })
assert.equal(local.data.phase, 'ready')
assert.equal(local.data.guestName, '阿梅')
local.giftRibbon()
assert.equal(local.data.ribbonCount, 0)
local.startShow()
assert.equal(local.data.phase, 'ready')
assert.equal(local.audio, undefined)
local.art = { ...art }
local.context = context
local.prepareShow()
local.startShow()
assert.equal(local.data.phase, 'performing')
assert.equal(local.audio.src, '/assets/' + scene.MUSIC)
local.toggleSound()
assert.equal(local.audio.volume, 0)
local.toggleSound()
assert.ok(local.audio.volume > 0)
local.drawFrame(local.startedAt + scene.BLESSING_AT - 1)
assert.equal(local.data.phase, 'performing')
local.drawFrame(local.startedAt + scene.BLESSING_AT)
assert.equal(local.data.phase, 'blessing')
local.giftRibbon()
assert.equal(local.data.ribbonCount, 0)
local.drawFrame(local.startedAt + scene.DURATION)
assert.equal(local.data.phase, 'greeting')
local.giftRibbon()
local.giftRibbon()
assert.equal(local.data.ribbonCount, 1)
assert.equal(local.data.hasGifted, true)
local.openOwner()
assert.equal(local.data.ribbonNames, '阿梅')
local.editName({ detail: { value: '阿禾' } })
local.editBlessing({ detail: { value: '只给阿梅的私话' } })
local.chooseGuest({ currentTarget: { dataset: { id: 'zhou' } } })
assert.equal(local.data.draftBlessing, scene.days[1].blessing)
local.editBlessing({ detail: { value: '愿你四季平安。' } })
local.chooseGuest({ currentTarget: { dataset: { id: 'mei' } } })
assert.equal(local.data.draftBlessing, '只给阿梅的私话')
local.chooseGuest({ currentTarget: { dataset: { id: 'zhou' } } })
local.openCard()
assert.equal(local.data.guestName, '阿舟')
assert.equal(local.data.hasGifted, false)
assert.equal(local.data.blessing, '愿你四季平安。')
local.startShow()
local.drawFrame(local.startedAt + scene.BLESSING_AT)
assert.equal(local.data.phase, 'blessing')
assert.equal(local.data.blessing, '愿你四季平安。')
assert.equal(local.data.name, '阿禾')
local.drawFrame(local.startedAt + scene.DURATION)
local.startShow()
assert.equal(local.data.phase, 'performing')
local.skipShow()
local.giftRibbon()
assert.equal(local.data.ribbonCount, 2)

const restarted = page()
assert.equal(restarted.data.name, '阿禾')
assert.equal(restarted.data.blessing, '愿你四季平安。')
assert.equal(restarted.data.ribbonCount, 2)
assert.equal(restarted.data.hasGifted, true)
restarted.context = context
const select = day => {
  if (!day) restarted.art = { ...art } // 本段预置图层，异步加载另测。
  restarted.chooseDay({ detail: { value: String(day) } })
}
for (const [day, show] of scene.days.entries()) {
  select(day)
  assert.equal(restarted.data.show.title, show.title)
  assert.equal(restarted.data.blessing, day === 1 ? '愿你四季平安。' : show.blessing)
  assert.equal(restarted.data.ribbonCount, 2)
  restarted.startShow()
  assert.equal(restarted.audio.src, '/assets/' + scene.musicFor(day))
}
select(0)
assert.equal(restarted.data.phase, 'ready')
restarted.openOwner()
restarted.editGuest({ detail: { value: '朝朝' } })
restarted.editBlessing({ detail: { value: '给朝朝的新年祝福' } })
restarted.openCard()
const reopened = page()
assert.equal(reopened.data.day, 0)
assert.equal(reopened.data.seconds, 26)
const lampText = []
reopened.art = art
reopened.context = { ...context, fillText: value => lampText.push(value) }
reopened.prepareShow()
assert.deepEqual(lampText, ['朝朝'])
reopened.startShow()
assert.equal(reopened.audio.src, '/assets/eve.mp3')
reopened.drawFrame(reopened.startedAt + 22999)
assert.equal(reopened.data.phase, 'performing')
reopened.drawFrame(reopened.startedAt + 23000)
assert.equal(reopened.data.phase, 'blessing')
reopened.drawFrame(reopened.startedAt + 25999)
assert.equal(reopened.data.phase, 'blessing')
reopened.drawFrame(reopened.startedAt + 26000)
assert.equal(reopened.data.phase, 'greeting')
assert.ok(lampText.length >= 5 && lampText.every(text => text === '朝朝'))
lampText.length = 0
scene.render(reopened.context, art, 24500, { day: 0, playing: true, count: 0, recipient: '平安喜乐吉祥如意小朋友们' })
assert.deepEqual(lampText, ['平安喜乐吉祥', '如意小朋友们'])
assert.equal(reopened.data.guestName, '朝朝')
assert.equal(reopened.data.blessing, '给朝朝的新年祝福')
assert.equal(reopened.data.ribbonNames, '阿梅、阿舟')
reopened.openOwner()
reopened.chooseGuest({ currentTarget: { dataset: { id: 'mei' } } })
assert.equal(reopened.data.draftBlessing, scene.days[0].blessing)
const ink = []
const painting = { getContext: () => ({
  ...context, rect() {}, clip() {}, measureText: str => ({ width: 46 * Array.from(str).length }),
  fillText: (str, x, y) => ink.push({ str, x, y })
}) }
for (let day = 0; day < 16; day++) {
  for (const time of [0, 150, 3640, 12000, 18700]) {
    scene.render(context, art, time, { cover: true, day, count: 1, patAge: time })
    scene.render(context, art, time, { finished: true, day, count: 1, patAge: time })
  }
  ink.length = 0
  const card = model.edit(model.restore(null, day), '小林', '福'.repeat(18) + '\n' + '年'.repeat(21), 'mei', '阿梅')
  scene.drawPostcard(painting, art, card)
  assert.equal(ink[0].str, scene.days[day].motto)
  const heading = day === 0 ? 3 : 2
  if (day === 0) assert.equal(ink[2].str, '阿梅')
  assert.equal(ink[heading].str, '致 阿梅')
  assert.equal(ink.slice(heading + 1, -2).map(item => item.str).join(''), card.blessing.replace('\n', ''))
  assert.equal(ink.at(-2).str, '小林 敬贺')
  assert.ok(ink.every(item => item.y < painting.height && item.x < painting.width))
}
let shared
wx.canvasToTempFilePath = options => options.success({ tempFilePath: 'local.png' })
wx.showShareImageMenu = options => { shared = options.path }
reopened.openCard()
reopened.art = art
reopened.createSelectorQuery = () => ({ select() { return this }, fields() { return this }, exec(cb) { cb([{ node: painting }]) } })
reopened.sharePainting()
assert.equal(shared, 'local.png')
assert.equal(reopened.data.exporting, false)
delete wx.showShareImageMenu
wx.previewImage = options => { shared = options.urls }
reopened.sharePainting()
assert.deepEqual(shared, ['local.png'])
async function checkCast() {
  const demo = page()
  const pending = []
  demo.canvas = { createImage() {
    const image = { set src(path) { pending.push({ image, path }) } }
    return image
  } }
  demo.art = { ...art }
  demo.context = context
  const choose = value => demo.chooseDay({ detail: { value } })
  choose(1)
  assert.ok(scene.EVE_CAST.every(name => !demo.art[name]))
  choose(0)
  assert.equal(demo.data.sceneReady, false)
  assert.deepEqual(pending.map(item => item.path), scene.EVE_CAST.map(name => `/assets/${name}.png`))
  demo.startShow()
  assert.equal(demo.data.phase, 'ready')
  choose(1)
  for (const item of pending.splice(0)) item.image.onload()
  await demo.castLoading
  assert.ok(demo.data.sceneReady && !demo.art.supper)
  choose(0)
  pending.shift().image.onload()
  pending.shift().image.onerror()
  pending.shift().image.onload()
  await demo.castLoading
  assert.equal(demo.data.sceneReady, false)
  assert.ok(demo.noScene && scene.EVE_CAST.every(name => !demo.art[name]))
  demo.drawFrame(Date.now()) // 封面和直接回礼不依赖三张除夕原画。
  demo.skipShow()
  assert.equal(demo.data.phase, 'greeting')
  choose(1)
  choose(0)
  for (const item of pending.splice(0)) item.image.onload()
  await demo.castLoading
  assert.ok(demo.data.sceneReady && scene.EVE_CAST.every(name => demo.art[name]) && !demo.noScene)
}
checkCast().then(() => {
  console.log('A/B/C 曝光和除夕按需加载、失败回退、16 场共 8880 帧素材裁切、三首配乐时长、除夕花灯称呼与收卡、常驻和采青动作、时序、换场、双亲友独立祝福、重进、挂带去重、年画排版与分享回退通过')
}).catch(error => {
  console.error(error)
  process.exitCode = 1
})
