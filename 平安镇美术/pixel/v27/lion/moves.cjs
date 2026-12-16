// 单位：足印和旅行用原图集像素，肩胯和头沿 V2.1 原画坐标；每拍 1/30 秒。
const assert = require('node:assert/strict')
const ready = [0, 1, 0, 0, 0, 0, 0, 0.04, 0, 0, 0, 0]
//             头x y 转  肩x y 胯x y  尾   耳   颌    帘  眼
const low = [-5, 8, -9, -2, 4, 1, 0, -0.18, 0, -0.38, 0, -1]
const up = [-1, -5, 12, 1, -3, 0, 0, 0.1, 0.12, 0.3, 0, 1]
const search = [-7, 13, -6, -4, 10, 1, 2, -0.26, 0.18, -0.39, 0, -0.6]
const cock = [-4, 1, 11, -2, 1, 1, 0, 0.24, 0.08, 0.08, 0, -0.22]
function play(api) {
  const { ease, pulse, sample, rest, original } = api
  const frames = [],
    labels = [],
    bumps = [],
    legs = rest.map((x) => [[0, x, 0, 0]])
  let keys = [[0, ...ready]],
    roots = [[0, 0]],
    events = [],
    balls = [],
    take = null
  const point = (t, ...v) => keys.push([t, ...v]),
    root = (t, x) => roots.push([t, x]),
    prop = (t, x, y) => balls.push([t, x, y])
  const tap = (t, a, b, c, k, v) => bumps.push([t + a, t + b, t + c, k, v])
  function blink(t, smile = false) {
    tap(t, 0, 4, 9, 11, smile ? -6 : 6)
  }
  function ear(t, k = 1) {
    tap(t, 0, 3, 7, 9, 0.42 * k)
    tap(t, 5, 8, 13, 9, -0.15 * k)
  }
  function wag(t, k = 1) {
    tap(t, 0, 7, 16, 8, -0.34 * k)
    tap(t, 11, 20, 29, 8, 0.29 * k)
    tap(t, 24, 31, 41, 8, -0.16 * k)
  }
  function breath(t, n = 57, k = 1) {
    const q = (v) => Math.round((v * n) / 60)
    tap(t, 0, q(21), q(53), 5, -1.65 * k)
    tap(t, q(4), q(24), q(55), 2, -2 * k)
    tap(t, q(11), q(29), q(56), 7, -0.8 * k)
    tap(t, q(6), q(22), q(54), 10, 0.11 * k)
    tap(t, q(10), q(31), q(59), 8, -0.11 * k)
  }
  function paw(i, t, n, x, h = 11, roll = 10) {
    const row = legs[i],
      prev = row.at(-1)[1]
    assert(t >= row.at(-1)[0])
    row.push(
      [t, prev, 0, 0],
      [t + Math.round(n * 0.42), prev + (x - prev) * 0.39, h, roll],
      [t + Math.round(n * 0.75), prev + (x - prev) * 0.86, h * 0.48, -roll * 0.35],
      [t + n, x, 0, 0],
    )
  }
  function travel(t, n, x, order = [1, 2, 0, 3]) {
    const start = roots.at(-1)[1]
    root(t, start)
    root(t + n, x)
    const h = Math.min(12, Math.abs(x - start) * 0.55)
    order.forEach((i, j) => {
      const a = t + Math.round((n - 1) * j * 0.21)
      paw(i, a, Math.floor(n * 0.37), x + rest[i], h * (i < 2 ? 1 : 0.79), i < 2 ? 13 : -11)
    })
    tap(t, 0, Math.floor(n * 0.25), Math.floor(n * 0.55), 5, -2)
    tap(t, Math.floor(n * 0.31), Math.floor(n * 0.6), n, 7, 2)
    tap(t, Math.floor(n * 0.51), Math.floor(n * 0.83), n + 4, 5, 2.8)
    tap(t, Math.floor(n * 0.55), Math.floor(n * 0.88), n + 6, 2, 2.5)
  }
  function bow(t, k = 1) {
    // 扣住后足，重心先向后，前肩降在髋前；头和颌分别到位。起身后两拍回弹。
    point(t, ...ready)
    point(t + 6, 2, 4, -1, 2, 3, 1, 3, 0.24, -0.06, -0.32, 1, 0)
    point(t + 14, -1, -5, 9, 0, -3, 0, 0, -0.15, 0.21, 0.3, 0, 0.7)
    point(t + 21, -5, 5, -4, -3, 4, 0, 1, -0.38, 0.07, -0.08, 1, -0.3)
    point(t + 29, -8, 19, -14, -5, 15, -1, 4, -0.42, -0.26, -0.8, 6, -1)
    point(t + 34, -8, 18, -13, -5, 14, -1, 5, 0.05, -0.11, -0.7, 5, -1)
    point(t + 44, -3, 0, 5, -2, 0, 0, 2, 0.35, 0.23, 0.29, 0, 0.5)
    point(t + 49, -1, -4, 10, 0, -2, 0, 0, 0.1, 0.04, 0.35, 0, 0.8)
    point(t + 55, -1, 0, 5, 0, 1, 0, 1, -0.11, -0.08, -0.14, 0, 0.6)
    point(t + 63, -1, -2, 7, 0, 0, 0, 0, 0.04, 0.09, 0.15, 0, 0.6)
    ear(t + 42, 0.52 * k)
  }
  function originalPlay(t) {
    take = t
    // 逐粒采用原图集，扑前和看门后才交还分层控制。脚位也接回原格。
    const end = t + 144
    if (keys.at(-1)[0] < t) point(t, ...ready)
    root(t, 0)
    root(end, -65)
    point(end, ...up)
    for (let i = 0; i < 4; i++) legs[i].push([t, ...original[180].feet[i]], [end, ...original[324].feet[i]])
  }
  function finish(n) {
    for (const group of [keys, roots, ...legs, balls]) {
      for (let j = 1; j < group.length; j++)
        assert(group[j][0] > group[j - 1][0], JSON.stringify(group.slice(j - 1, j + 1)))
    }
    for (let f = 0; f < n; f++) {
      const old = take !== null && f >= take && f <= take + 144 ? original[f - take + 180] : null
      const p = [Math.round(sample(roots, f)[0]), ...sample(keys, f)]
      for (const [a, b, c, k, v] of bumps) if (a < f && f < c) p[k] += v * pulse(f, a, b, c)
      p[11] = Math.max(-6, Math.min(6, p[11]))
      p[8] = Math.min(0.48, Math.max(-0.57, p[8]))
      const feet = legs.map((g) => sample(g, f)),
        ball = balls.length ? sample(balls, f) : []
      // 试探只露侧趾；追球后继续看画左。沿用原时间表与头、腿图层，不切正脸和掌垫替换格。
      if (old && ((old.id >= 207 && old.id <= 214) || (old.id >= 255 && old.id <= 287))) {
        frames.push([null, old.p, old.feet, ball])
      } else frames.push(old ? [old.id, old.p, old.feet, ball] : [null, p, feet, ball])
      labels.push(events.findLast((x) => x[0] <= f)[1])
    }
    return { frames, labels, events }
  }
  function bridge() {
    keys = [[0, ...low]]
    events = [
      [0, '探球'],
      [73, '扑前犹豫'],
      [132, '听声'],
      [190, '耳动'],
      [208, '对视'],
      [236, '歪头'],
      [273, '寻人'],
      [341, '重见'],
      [374, '回应'],
      [403, '拜年'],
      [466, '留影'],
    ]
    point(19, -4, 5, -5, -2, 2, 1, 0, 0.14, 0.13, -0.12, 0, -1)
    point(34, ...low)
    point(47, -6, 12, -8, -3, 8, 2, 2, -0.21, -0.12, -0.4, 0, -1)
    point(60, -4, 5, -2, -2, 3, 2, 1, 0.21, 0.1, -0.17, 0, -1)
    point(83, ...low)
    point(96, -3, 4, 4, 0, 2, 2, 1, 0.1, 0.09, 0.03, 0, -1)
    point(112, 0, 12, -6, 1, 9, 3, 6, 0.36, -0.23, -0.46, 2, -1)
    point(123, -4, 9, -8, -2, 5, 1, 2, -0.03, 0, -0.21, 0, -1)
    point(146, ...low)
    point(167, -5, 11, -10, -3, 7, 1, 0, 0.18, -0.06, -0.25, 0, -1)
    point(190, ...low)
    paw(0, 20, 22, -69, 17, 10)
    paw(0, 54, 19, -44, 9, -9)
    paw(0, 86, 20, -67, 21, 13)
    paw(0, 118, 16, -44, 9, -11)
    prop(0, -109, -14)
    prop(23, -90, -14)
    prop(34, -90, -14)
    prop(42, -95, -14)
    prop(76, -101, -14)
    prop(96, -93, -14)
    prop(107, -94, -14)
    prop(138, -115, -14)
    prop(180, -116, -14)
    ear(8, 0.58)
    wag(28)
    blink(68)
    wag(108, 0.8)
    breath(135, 54)
    ear(190)
    wag(204, 0.9)
    point(197, -5, 7, -8, -2, 4, 1, 0, -0.1, 0, -0.18, 0, 0)
    point(210, ...ready)
    point(220, -2, -1, 4, -2, 0, 1, 0, 0.19, 0.13, 0.24, 0, 0)
    point(235, -3, 2, 2, -2, 1, 1, 0, 0.18, 0.02, 0.04, 0, -0.2)
    point(249, ...cock)
    point(259, ...cock)
    blink(253, true)
    point(273, ...ready)
    point(291, ...search)
    point(302, -8, 16, -8, -5, 13, 1, 3, -0.34, 0, -0.53, 1, -0.8)
    travel(280, 33, -20)
    point(320, ...search)
    point(335, -7, 9, 3, -3, 7, 1, 1, -0.09, 0.24, -0.24, 0, -0.3)
    wag(297, 0.9)
    ear(339)
    point(346, -5, 5, -1, -3, 3, 0, 0, 0.26, 0.02, 0.03, 0, 0)
    point(357, ...ready)
    point(370, ...ready)
    wag(353)
    ear(373)
    point(380, ...up)
    point(388, -3, -2, 8, -1, -2, 0, 0, 0.09, 0.16, 0.38, -5, 0.7)
    point(396, ...ready)
    travel(378, 24, -32)
    prop(310, -116, -14)
    prop(391, -116, -14)
    prop(410, -118, -14)
    bow(403)
    point(479, -2, 0, 5, -1, 0, 0, 0, -0.04, 0.07, 0.17, 0, 0.1)
    return finish(480)
  }
  function gate() {
    events = [
      [0, '候门'],
      [65, '发现'],
      [103, '歪头'],
      [114, '靠近'],
      [146, '小礼'],
      [202, '留步'],
    ]
    breath(0, 63)
    ear(24, 0.6)
    blink(40)
    point(62, ...ready)
    ear(65)
    point(75, ...up)
    point(87, ...up)
    wag(76)
    point(98, -2, -1, 1, -2, 2, 0, 0, 0.11, 0.05, -0.1, 0, 0.7)
    point(110, ...up)
    ear(101, 0.7)
    travel(110, 34, -45)
    point(127, -1, -3, 10, 0, 0, 0, 0, 0.07, 0.14, 0.18, 0, 1)
    point(138, ...up)
    bow(146)
    return finish(210)
  }
  return {
    bridge,
    gate,
    finish,
    point,
    prop,
    ear,
    blink,
    breath,
    wag,
    paw,
    travel,
    bow,
    originalPlay,
    events,
  }
}
module.exports = { play, ready, up, low, search, cock }
