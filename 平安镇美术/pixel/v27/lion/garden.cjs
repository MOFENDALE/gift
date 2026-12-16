// 院子里没有按钮。外界目标改变才抢走注意力；同一意图有冷却，事件结束让回松弛态。
const { play, ready, low, up, cock, search } = require('./moves.cjs')
const screening = [
  [66, '铃'],
  [226, '近球'],
  [337, '风'],
  [447, '滚动'],
  [700, '人'],
  [803, '招手'],
]
function garden(api, seed = 27, signals = screening, n = 960) {
  const stage = play(api)
  const { point, prop, ear, blink, breath, wag, paw, travel, originalPlay, events } = stage
  const random = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 2 ** 32
  const cool = new Map(),
    done = new Set()
  let now = 0,
    last = '',
    base = 0
  const spans = { 歇息: 63, 侧听: 89, 舒展: 101, 探球: 107, 追球: 182, 亲近: 93, 蹦喜: 102, 换掌: 71 }
  const acts = {
    歇息(t) {
      breath(t, 58)
      if (random() > 0.42) ear(t + 39, 0.5)
      else blink(t + 34)
    },
    侧听(t) {
      ear(t)
      point(t + 7, 0, 1, 0, 0, 0, 0, 0, 0.08, 0.04, 0, 0, 0.85)
      point(t + 16, -2, -3, 6, -1, -1, 0, 0, -0.13, 0.1, 0.14, 0, 0.9)
      point(t + 28, ...cock)
      point(t + 40, ...cock)
      wag(t + 20)
      blink(t + 41)
      point(t + 57, -4, 4, 6, -2, 2, 1, 1, 0.12, 0, -0.13, 0, 0)
      point(t + 73, ...ready)
      breath(t + 58, 30, 0.63)
    },
    换掌(t) {
      point(t + 9, 2, 4, -2, 2, 2, 1, 1, -0.12, 0, -0.17, 0, -0.5)
      paw(0, t + 10, 15, base - 55, 11)
      point(t + 27, -5, 8, -5, -3, 5, 0, 1, 0.22, -0.08, -0.19, 0, -0.6)
      paw(0, t + 39, 16, base - 44, 8, -9)
      wag(t + 21)
      point(t + 59, 0, 3, 1, 0, 2, 0, 0, 0.04, 0.08, -0.1, 0, 0)
    },
    舒展(t) {
      // 猫伸背：近掌先伸，另一掌移近，髋仍高，先收远掌再收近掌。
      paw(0, t + 5, 19, base - 64, 12)
      paw(1, t + 23, 15, base - 34, 8)
      paw(1, t + 57, 16, base - 20, 7, -8)
      paw(0, t + 70, 18, base - 44, 12, -11)
      point(t + 11, 2, 3, 3, 1, 3, 1, 1, 0.21, 0.03, 0.09, 0, -0.6)
      point(t + 26, ...search)
      point(t + 44, -9, 19, -12, -6, 15, 0, -2, -0.47, -0.12, -0.47, -6, -1)
      point(t + 53, -9, 19, -11, -6, 15, 0, -2, -0.28, -0.14, -0.42, -6, -1)
      point(t + 63, -7, 11, -5, -4, 10, 0, 0, 0.12, 0.08, -0.06, 0, -1)
      point(t + 76, -3, 3, 1, -2, 2, 1, 4, 0.22, 0, 0.18, 0, 0)
      point(t + 90, ...ready)
      ear(t + 79)
      wag(t + 47, 0.63)
    },
    探球(t) {
      point(t + 15, ...low)
      blink(t + 10)
      point(t + 23, ...low)
      point(t + 40, -3, 4, 4, -1, 1, 1, 0, 0.14, 0.16, -0.06, 0, -1)
      point(t + 52, ...search)
      point(t + 71, ...low)
      point(t + 91, ...ready)
      ear(t + 74)
      wag(t + 39)
      paw(0, t + 26, 25, base - 72, 21, 17)
      paw(0, t + 59, 22, base - 44, 11, -9)
      prop(t + 13, base - 105, -14)
      prop(t + 44, base - 94, -14)
      prop(t + 50, base - 98, -14)
      prop(t + 85, base - 147, -14)
    },
    追球(t) {
      // F180…324 沿用原谱，两处换形改用同稿分层。球滚远，从圩岸下方折返；全程不挪角色锚轴。
      originalPlay(t)
      base = -65
      prop(t - 8, -132, -11)
      prop(t + 8, -98, -11)
      prop(t + 34, -83, -12)
      prop(t + 51, -139, -13)
      prop(t + 63, -174, -11)
      prop(t + 105, -243, 3)
      prop(t + 173, -326, 6) // 滚到画外，回抛者不入镜。
      point(t + 152, ...up)
      point(t + 164, -2, -1, 4, 0, 0, 0, 0, -0.13, 0.05, 0.12, 0, 0.4)
      blink(t + 154)
      ear(t + 162, 0.6)
      paw(1, t + 146, 11, base - 20, 6)
      paw(2, t + 153, 13, base + 43, 7, -9)
      paw(3, t + 166, 10, base + 17, 4, -7)
    },
    亲近(t) {
      ear(t)
      point(t + 11, ...up)
      point(t + 20, -3, -3, 8, -1, -2, 0, 0, -0.16, 0.15, -0.37, 0, 1)
      point(t + 26, ...up)
      travel(t + 23, 32, base - 15)
      base -= 15
      wag(t + 21)
      point(t + 48, -2, -2, 7, -2, 0, 1, 0, 0.06, 0.04, 0.3, 0, 0.8)
      point(t + 59, ...up)
      blink(t + 54, true)
      point(t + 70, -1, -4, 8, 0, -2, 0, 0, 0.1, 0.1, -0.35, 0, 0.9)
      point(t + 77, ...up)
    },
    蹦喜(t) {
      ear(t)
      wag(t + 6)
      point(t + 10, ...up)
      point(t + 22, 1, 13, -6, 2, 10, 3, 8, 0.45, -0.18, -0.47, 2, 0)
      point(t + 31, -4, -8, 10, -3, -7, 0, -5, -0.28, 0.21, 0.34, 0, 1)
      point(t + 39, -6, 10, -7, -4, 7, 0, 0, -0.4, 0.08, -0.1, 1, 0)
      point(t + 44, -6, 15, -10, -4, 12, 0, 5, -0.12, -0.16, -0.6, -6, 0)
      point(t + 51, -4, 4, 0, -2, 3, 1, 4, 0.27, 0.14, 0.15, 0, 0.6)
      point(t + 61, ...up)
      point(t + 70, 1, -2, 6, 0, -1, 1, 0, 0.05, 0, -0.36, 0, 0.6)
      point(t + 78, ...up)
      wag(t + 53)
      blink(t + 74, true)
      ;[0, 1, 2, 3].forEach((i) =>
        paw(
          i,
          t + [24, 25, 29, 28][i],
          [15, 16, 14, 14][i],
          base + [-44, -20, 43, 17][i],
          [21, 19, 14, 13][i],
          i < 2 ? 9 : -12,
        ),
      )
    },
  }
  prop(0, -143, -14)
  const trigger = { 铃: '侧听', 近球: '探球', 风: '舒展', 滚动: '追球', 人: '亲近', 招手: '蹦喜' }
  function choose() {
    const i = signals.findIndex(([at], i) => !done.has(i) && at <= now + 14)
    if (i >= 0) {
      done.add(i)
      const [at, target] = signals[i],
        key = trigger[target]
      if (key !== last && now >= (cool.get(key) ?? 0) && (key !== '追球' || (base === 0 && !cool.has(key))))
        return [key, target, Math.max(at, now, key === '追球' ? 9 : 0)]
    }
    const next = signals.find(([at], i) => !done.has(i) && at > now)?.[0] ?? n
    let pool = ['歇息', '换掌', '侧听', '舒展'].filter(
      (k) => k !== last && now >= (cool.get(k) ?? 0) && now + spans[k] <= next + 12,
    )
    if (last === '侧听' && pool.includes('换掌')) pool = ['换掌']
    if (last === '追球' || last === '蹦喜' || !now) pool = ['歇息']
    if (!pool.length) return ['歇息', '休息', now]
    return [pool[Math.floor(random() * pool.length)], '自发', now]
  }
  while (now < n) {
    let [key, target, t] = choose()
    const remaining = n - t
    if (remaining <= spans[key] + 1) {
      events.push([now, '恢复'])
      breath(now, n - now - 1)
      break
    }
    if (t - now > 7) breath(now, t - now, 0.2)
    if (!now && t > 0) events.push([0, '准备'])
    if (t > now) point(t, ...ready)
    events.push([t, key + '·' + target])
    acts[key](t)
    now = t + spans[key]
    point(now, ...ready)
    cool.set(key, now + 75)
    last = key
  }
  // 观赏版把滚回的球让到身前。后腿先退，三个交替短步归原位；外部信号编排可以不回环。
  if (signals === screening && n === 960 && base === -80 && events.at(-1)[1] === '恢复') {
    events.push([960, '让球归位'])
    point(960, ...ready)
    // 球滚出画后，画外人把绣球悬起逗它，垂下引它靠近，再一提才起跳。收回后从地面滚入。
    prop(632, -340, 6)
    prop(680, -340, -152)
    prop(711, -242, -142)
    prop(736, -209, -105)
    prop(767, -223, -128)
    prop(798, -206, -96)
    prop(826, -209, -124)
    prop(836, -230, -149)
    prop(866, -333, -158)
    prop(895, -340, -158)
    prop(952, -326, 6)
    prop(979, -219, -5)
    prop(1009, -176, -12)
    prop(1048, -143, -14)
    prop(1079, -143, -14)
    ear(961, 0.6)
    point(971, ...low)
    point(981, -2, -3, 4, 0, -2, 1, 0, 0.27, 0.12, 0.21, 0, -1)
    travel(975, 29, -53, [3, 0, 2, 1])
    point(997, ...low)
    wag(985, 0.65)
    travel(1007, 28, -24, [2, 1, 3, 0])
    point(1014, -3, 1, 2, 1, 1, 0, 1, -0.14, -0.05, -0.2, 0, -1)
    point(1033, ...low)
    travel(1038, 27, 0, [3, 0, 2, 1])
    blink(1043)
    point(1055, 1, 3, -2, 1, 0, 0, 1, 0.17, 0.05, -0.27, 0, -0.8)
    point(1071, ...ready)
    n = 1080
  }
  return stage.finish(n)
}
module.exports = { garden }
