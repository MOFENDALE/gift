// 原 turns 里的前额、近眼、耳钱与背花，各沿自己的弧走；两张母稿间按行定位。
// 角度 格 中心 冠球x  后脑下缘y  左缘/远眼/金鼻/近眼/耳钱/后花/右缘
// prettier-ignore
const keys=[
  [  0, 8,84,84,145, 12,53,83,112,142,150,155],
  [  7, 7,82,80,145, 12,50,77,108,137,145,154],
  [ 16, 6,80,76,145, 12,45,72,104,134,142,151],
  [ 23, 5,78,69,145, 15,42,66, 98,129,136,142],
  [ 31, 4,75,62,145, 12,38,59, 93,125,131,138],
  [ 41,11,73,57,145, 13,36,55, 89,122,127,132],
  [ 55,20,75,48,145, 14,19,32, 78,114,125,136],
  [ 68,19,75,38,144, 12,16,24, 68,107,123,137],
  [ 78, 2,73,34,144, 11,14,20, 64,101,118,135],
  [ 92, 9,76,38,140, 18,19,24, 66, 82,115,137],
  [108,13,72,40,135, 12,13,18, 52, 69,130,132],
  [128,12,77,56,124, 12,13,16, 37, 48,121,143],
  [151, 1,84,75,121, 12,13,14, 18, 28, 99,156],
  [180, 0,84,84,125, 12,13,14, 15, 16, 84,156],
]
// 每一向分开标两耳尖与两端口须。远耳退入后脑、背花绕出时不跟着金鼻横挤。
// prettier-ignore
const contour=[
// 左耳、右耳。下半脸：须左、嘴左、舌心、嘴右、须右。
 [24,140, 30,59,84,108,136],
 [23,138, 25,55,79,105,132],
 [23,134, 19,51,73,101,125],
 [26,132, 17,46,67, 98,122],
 [33,128, 15,42,60, 93,118],
 [36,121, 14,39,57, 91,115],
 [24,120, 16,28,47, 79,106],
 [17,116, 14,23,47, 75, 93],
 [16,111, 12,24,46, 74, 91],
 [19, 95, 19,31,52, 71, 86],
 [14, 76, 13,26,40, 58, 83],
 [16, 55, 14,20,32, 44, 75],
 [14, 35, 14,17,23, 32, 48],
 [13, 22, 13,14,15, 16, 32],
]
const { sin, round, abs, PI } = Math
const mix = (a, b, k) => a * (1 - k) + b * k
const R = PI / 180
module.exports = function faces({ createCanvas, art, scene, face, ease }, x, y) {
  const cells = keys.map(([, k]) => {
    const c = createCanvas(168, 186),
      g = c.getContext('2d')
    g.drawImage(art.turns, (k % 3) * 168, Math.floor(k / 3) * 186, 168, 186, 0, 0, 168, 186)
    return g.getImageData(0, 0, 168, 186).data
  })
  // 后脑逐行控制耳尖、额镜/耳钱、背花两侧与露出的下颌。左侧须簇被后绒挡住后才藏耳钱。
  // prettier-ignore
  const rear={
    13:[[12,30,56,75,96,119,131,132],[12,19,52,69,86,110,131,132],[12,23,40,57,77,97,131,132]],
    12:[[12,24,43,55,77,99,121,143],[12,17,34,47,64,91,121,143],[12,19,32,45,64,91,121,143]],
     1:[[12,16,21,33,60,81,99,156],[12,14,17,27,41,70,99,156],[12,15,18,25,37,65,99,156]],
     0:[[12,14,18,27,46,68,84,156],[12,13,14,16,24,54,84,156],[12,13,14,15,21,51,84,156]]
  }
  function between(angle) {
    const hi = Math.max(
        1,
        keys.findIndex((k) => k[0] >= angle),
      ),
      lo = hi - 1
    const t = (angle - keys[lo][0]) / (keys[hi][0] - keys[lo][0])
    const target = keys[lo].map((_, k) => mix(keys[lo][k], keys[hi][k], t))
    const back = keys[lo][0] >= 108
    function section(i, v) {
      const [, slot, , ball, , l, far, nose, eye, ring, disc, r] = keys[i]
      if (back) {
        const [temple, center, muzzle] = rear[slot]
        return temple.map((x, k) => mix(mix(x, center[k], ease(v, 32, 58)), muzzle[k], ease(v, 70, 93)))
      }
      const [e, f, tip, left, middle, right, beard] = contour[i]
      const ears = [l, Math.min(e, ball - 2), ball, ball + 14, f, Math.max(f + 3, r - 7), r]
      const eyes = [l, far, nose, eye, ring, disc, r]
      const chin = [tip, left, middle, right, beard, Math.max(beard + 1, disc), r]
      if (v < 56) return eyes.map((a, j) => mix(ears[j], a, ease(v, 21, 56)))
      if (v > 73) return eyes.map((a, j) => mix(a, chin[j], ease(v, 73, 104)))
      return eyes
    }
    const c = createCanvas(180, 152),
      g = c.getContext('2d'),
      p = g.createImageData(180, 152)
    const slot = keys[lo][1]
    for (let v = 0; v < 152; v++) {
      const left = section(lo, v),
        right = section(hi, v)
      const h = left.map((x, i) => mix(x, right[i], t))
      let seg = 0
      for (let u = 0; u < 180; u++) {
        const xx = u + target[2] - 90
        if (xx < target[5] - 0.5 || xx > target[11]) continue
        while (seg < h.length - 2 && xx > h[seg + 1]) seg++
        // 一粒只取一张母稿：先让远眼收窄，后耳与颌须在不同角度换向。
        let split = 0.5
        if (slot === 11) split = xx < h[2] ? 0.72 : 0.43
        if (slot === 20) split = xx < h[2] ? 0.56 : 0.35
        if (slot === 13) split = 0.59
        if (slot === 12) split = xx > h[4] ? 0.44 : 0.6
        if (slot === 1) split = xx > h[4] ? 0.44 : 0.55
        // 角和座不可分稿，过后脑时从耳根两旁交接。后颌按弧线逐渐被绒毛吃掉。
        if (v < 32 && abs(xx - target[3]) < 30) split = 0.5
        if (slot === 1 && v >= 52 && xx < h[4]) split = 0.53
        if (slot === 12 && v > 53 && xx < h[4]) split = 0.69
        if (slot === 12 && v >= 15 && v < 53 && xx < h[3] + 12) split = 0.54
        const j = t < split ? lo : hi,
          base = j === lo ? left : right,
          ref = keys[j]
        let row = v + ease(v, 74, 145) * (ref[4] - target[4])
        if (slot === 1 && j === lo && v > 53)
          row += 46 * t * ease(v, 58, 96) * (1 - ease(xx, h[4] - 6, h[4] + 11))
        if (slot === 12 && j === lo && v > 53)
          row += 16 * t * ease(v, 54, 120) * (1 - ease(xx, h[4] - 8, h[4] + 10))
        const sy = round(row)
        const frac = (xx - h[seg]) / Math.max(1, h[seg + 1] - h[seg])
        let col = mix(base[seg], base[seg + 1], frac)
        if (slot === 12 && j === hi && v < 50 && xx < h[3] + 18)
          col = mix(col, xx + 33 - h[3], 0.85 * (1 - ease(v, 35, 50)) * (1 - ease(xx - h[3], 5, 18)))
        if (slot === 1 && j === lo && xx < h[4]) {
          const cover = ease(t, 0.05, 0.53) * ease(v, 42, 78)
          col -= cover * (h[4] - xx) * 1.25
        }
        const crest = 1 - ease(v, 15, 27)
        if (back && v >= 15 && v < 29 && slot === 12 && j === hi && xx < target[3]) {
          // 左耳上缘与冠球不能同时按一条弧平移：耳尖先抵达，至角根再接回。
          const e = h[3],
            edge = target[3] - 12
          const crown =
            xx < e
              ? 33 + (xx - e) * 0.95
              : mix(33, ref[3] - 12, Math.min(1, (xx - e) / (edge - e))) + Math.max(0, xx - edge)
          col = mix(crown, col, ease(v, 22, 29))
        }
        const sx = round(
          mix(
            col,
            xx + ref[3] - target[3],
            slot === 12 && v >= 15 && xx < target[3] && j === hi ? 0 : crest,
          ),
        )
        if (sx < 0 || sx >= 168) continue
        const a = (v * 180 + u) * 4,
          b = (sy * 168 + sx) * 4
        for (let d = 0; d < 4; d++) p.data[a + d] = cells[j][b + d]
      }
    }
    g.putImageData(p, 0, 0)
    if (slot === 12 && t > 0.48 && t < 0.91) {
      // 耳后绒面接住角座，避免耳根翻面时留下透底针孔。
      g.save()
      g.globalCompositeOperation = 'destination-over'
      g.drawImage(art.turns, 168 + 41, 24, 31, 12, 90 - target[2] + target[3] - 24, 23, 32, 12)
      g.restore()
    }
    if (slot === 13 && t > 0.06 && t < 0.59) {
      // 背面团花从耳后先露一线金，再露花芯。此处只取纹样，避免切开后脑轮廓。
      const w = 1 + 17 * t
      const mid = 90 - target[2] + target[10] - w * 0.43
      g.save()
      g.beginPath()
      g.ellipse(mid, 56, w, 17, 0, 0, 2 * PI)
      g.clip()
      g.drawImage(art.turns, 109, 4 * 186 + 39, 24, 34, mid - w, 39, 2 * w, 34)
      g.restore()
    }
    if (angle > 127 && angle < 138) {
      const open = ease(angle, 127, 138)
      g.globalCompositeOperation = 'destination-over'
      g.drawImage(
        art.turns,
        168 + 117,
        15,
        39,
        40,
        90 - target[2] + target[11] - 36,
        40 - 25 * open,
        35,
        40,
      )
    }
    return c
  }
  return (g, p) => {
    const a = ((p.head + 180) % 360) - 180,
      h = abs(a)
    const xx = x - 21 * sin(p.shoulder * R) - 4 * sin(p.head * R)
    const yy = y - 154 + p.drop - p.rise - 4 * Math.cos(p.shoulder * R)
    g.save()
    g.translate(xx, yy + 85)
    g.rotate(p.tilt * R)
    g.scale(a < 0 ? -4 / 3 : 4 / 3, 4 / 3)
    g.translate(0, (-85 * 3) / 4)
    if (abs(h - 30) < 1.2) {
      face(
        g,
        art,
        {
          x: 0,
          y: 0,
          headX: -50,
          headY: 0,
          turn: 0,
          ear: p.ear,
          spine: { flutter: 0 },
          swing: 0,
          jaw: 0,
          gaze: 0,
          blink: 0,
        },
        180,
      )
    } else {
      g.drawImage(between(h), -60, 0, 120, 152 / 1.5)
      if (p.lid > 0) {
        g.translate(-56, 0)
        scene.drawEyes(g, art, { gaze: 0, blink: p.lid / 6 }, true)
      }
    }
    g.restore()
  }
}
