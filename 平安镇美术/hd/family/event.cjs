// 第二幕 · 母女。沿用 B 稿的画层和原画坐标，关键帧均是本镜帧号。
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const { study } = require('./draw.cjs')
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict')
const W = 1617,
  H = 1897
function pose(f) {
  // [帧, 值]，每个动作各自留起势、过冲、回稳，不缩放整个人。
  function key(...points) {
    for (let i = 2; i < points.length; i += 2) {
      if (f > points[i]) continue
      const s = Math.max(0, (f - points[i - 2]) / (points[i] - points[i - 2]))
      return points[i - 1] + (points[i + 1] - points[i - 1]) * s * s * (3 - 2 * s)
    }
    return points.at(-1)
  }
  const blink = (a, b, c) => key(a, 1, b, 0, c, 1)
  return {
    girl: {
      x: key(2, 3, 8, 10, 18, 7, 24, -4, 43, -4, 54, 9, 75, 8, 103, 7),
      y: key(3, 6, 9, -3, 20, -6, 25, -8.5, 46, -8, 54, 0, 100, -1),
      open: blink(2, 4, 7) * blink(46, 48, 51) * blink(99, 101, 104),
      angle: key(3, 6, 7, 9, 17, -19, 27, -33, 33, -29, 43, -31, 57, -5, 73, -14, 84, -9, 107, -10),
      mouth: key(5, 0, 12, 0.38, 20, 0.25, 28, 0.54, 40, 0.31, 53, 0.7, 67, 1, 81, 0.8, 96, 1),
    },
    mum: {
      x: key(5, 6, 11, 9, 25, 7, 30, 8, 48, 7, 68, 8, 75, 10, 101, 9),
      y: key(5, 3, 12, 0, 25, 1, 30, 8, 44, 5, 67, 5, 74, 0, 101, 2),
      open: blink(8, 10, 14) * blink(30, 32, 35) * blink(73, 75, 78),
      angle: key(5, 5, 15, 1, 27, 3, 41, 28, 48, 24, 61, 25, 73, 20, 89, -3, 98, 1, 115, 0),
      mouth: key(26, 0.12, 41, 0.45, 57, 0.75, 78, 0.5, 96, 1),
    },
    lean: key(5, 0, 14, 0.6, 26, 0.4, 42, 2.7, 51, 2.3, 71, 2.5, 90, 0.3, 103, 1.2, 119, 1),
    reach: key(3, -1, 9, -2, 15, 0.5, 28, -2.5, 42, -2, 55, 0, 63, -3, 73, -1.5, 78, 0.4, 88, 0),
    dx: key(6, -6, 19, -5, 28, 11, 35, 7, 45, 9, 61, -5, 79, 4, 96, -2, 115, 0),
    dy: key(4, 4, 13, -2, 19, 2, 28, -24, 36, -15, 43, -18, 58, 2, 67, 6, 78, -5, 93, 2, 111, 0),
    tether: key(3, -3, 13, 1, 21, 0, 28, -11, 36, 6, 44, -4, 55, 3, 64, -2, 75, -5, 86, 4, 99, -2, 115, 0),
    fish: key(1, 3, 12, -1, 22, 1, 28, 10, 40, -9, 52, 6, 64, -7, 77, 7, 90, -4, 103, 2, 119, 0),
    arm: key(0, 104, 14, 97, 29, 102, 48, 98, 54, 108, 79, -6, 88, 0, 96, -1),
    bend: key(1, -22, 18, -27, 33, -20, 50, -30, 61, -53, 79, 0),
    wrist: key(0, 9, 25, 6, 48, 5, 59, 30, 71, -10, 79, -6, 88, -3, 96, 0),
    unfold: key(64, 0, 79, 1),
  }
}
function drawPair(ctx, frame) {
  assert(Number.isFinite(frame), 'expected local frame number')
  const v = pose(frame)
  study(
    ctx,
    ({
      c,
      at,
      p,
      l,
      dot,
      grad,
      clip,
      skirt,
      coat,
      motherHead,
      sleeve,
      legs,
      point,
      farSleeve,
      jacket,
      nearSleeve,
      nearCuff,
      collar,
      childHead,
      grip,
      carp,
    }) => {
      c.translate(-19, -53)
      c.scale(2, 2)
      function turn(x, y, a, fn) {
        at(x, y, a, 1, () => {
          c.translate(-x, -y)
          fn()
        })
      }
      function features(kid) {
        const { x, y, open, mouth } = kid ? v.girl : v.mum
        function eye(cx, cy, s, far = false) {
          at(cx, cy, far ? 2 : -3, s, () => {
            if (far) c.scale(0.57, 0.92)
            const upper = `M-22 0Q-9 ${14 - 34 * open} 12 ${5 - 18 * open}Q21 ${4 - 14 * open} 21 1`
            const eye = upper + `Q11 ${9 + 9 * open} -6 ${6 + 7 * open}Q-14 ${5 + 7 * open} -22 0Z`
            if (open > 0.09) {
              p('#fff4d6', eye)
              clip(eye, () => {
                dot(x, y, 14, 17, '#35172b')
                dot(x, y + 1, 11.6, 14.2, grad(x, y - 6, x, y + 14, '#3a1a2c', '#913b22', '#f9912e'))
                dot(x + 1, y - 2, 8.3, 11.5, '#26172a')
                dot(x + 2, y + 10, 4, 1.6, '#ffbf53')
                dot(x + 5, y - 6, 3.8, 3.7, '#fffae9')
                dot(x - 4, y - 2, 2.1, 2, '#ebe7ff')
              })
              l('#b75837', 1.7, `M-11 ${7 + open * 5}q9 4 14 2`)
            }
            l('#321628', 3.9, upper)
            l('#321628', 2.6, 'M-20 1L-27-4M-17-2L-23-9')
            const b = -20 - 4 * open - (kid ? mouth * 2 : 0)
            l('#472031', 3.5, `M-23 ${b + 6}Q-7 ${b - 11} 16 ${b - 1}`)
          })
        }
        if (kid) {
          eye(162, 99, 0.78, true)
          eye(111, 103, 0.96)
          l('#cf523c', 1.6, 'M88 128L92 124M94 129L98 125M100 129L103 126M165 128L168 125')
          p('#ce553d', 'M145 119Q153 117 154 121Q149 123 145 119')
          dot(151, 117, 3, 1.6, '#fff2bd')
          at(139, 134, 0, 1, () => {
            c.scale(0.57 + 0.43 * mouth, 0.15 + 0.85 * mouth)
            c.translate(-139, -134)
            p('#84202e', 'M120 133Q134 137 155 130C162 131 155 153 144 153Q127 153 120 133', '#702632', 2)
            p('#ff7c62', 'M129 145Q137 137 153 145Q144 159 129 145')
            p('#fff9d7', 'M123 134Q138 137 155 131L154 136Q139 142 126 138Z')
          })
        } else {
          eye(182, 119, 0.73, true)
          eye(133, 120, 0.87)
          l('#b85643', 1.5, 'M112 145L116 141M118 146L122 142M124 147L127 144')
          p('#d66245', 'M174 146L184 145L184 148L179 150L175 149')
          l('#913633', 1.6, 'M179 149L182 149')
          p(
            '#b0383c',
            `M145 ${164 - 5 * mouth}Q156 165 173 161Q180 159 183 162Q176 172 166 170Q153 167 145 ${164 - 5 * mouth}`,
          )
          l('#6f2134', 2, `M146 ${164 - 5 * mouth}Q157 ${163 + 4 * mouth} 181 162`)
          l('#fff2bc', 2, 'M165 173L173 173')
        }
      }
      function hand() {
        if (v.unfold === 1) return point()
        // 食指先抬掌指节，再松末节。其余三指留在掌心。
        const curl = 1 - v.unfold
        const a = (38 * curl * Math.PI) / 180,
          b = (143 * curl * Math.PI) / 180
        const fold = 1 - 0.38 * curl
        const x = 750 + (32 * Math.cos(a) + 13 * Math.sin(a)) * fold,
          y = 484 + (32 * Math.sin(a) - 13 * Math.cos(a)) * fold
        const X = x + (28 * Math.cos(b) + 12 * Math.sin(b)) * fold,
          Y = y + (28 * Math.sin(b) - 12 * Math.cos(b)) * fold
        const index = `M749 484L${x * 0.7 + 225} ${y * 0.7 + 145.2}Q${x} ${y} ${x * 0.7 + X * 0.3} ${y * 0.7 + Y * 0.3}L${X} ${Y}`
        l('#632337', 19, index)
        l('#ffda90', 13, index)
        l('#fff3bb', 2.7, `M749 479Q${x} ${y - 5} ${X} ${Y - 4}`)
        p(
          grad(744, 542, 758, 480, '#c5513e', '#ffa763', '#ffdb91'),
          'M702 506Q726 500 731 489Q741 472 751 473L774 484Q781 487 777 497Q781 504 772 509Q773 517 767 520Q756 527 738 526L714 541Z',
          '#632337',
          3.4,
        )
        p('#ffe2a0', 'M719 505Q733 500 738 487L750 479L763 483L755 494L741 493L734 510Z')
        p('#bc523c', 'M740 506Q753 519 767 502Q767 517 755 520Q743 523 728 517Z')
        l(
          '#a94236',
          2.3,
          'M776 485L764 483L757 490M777 496Q773 490 767 493L762 499M772 509Q771 501 764 504L756 512M734 490Q741 486 756 491Q760 495 755 499L746 500L741 504',
        )
        if (curl < 0.45) {
          c.globalAlpha = 1 - curl / 0.45
          l('#ffdb91', 7, 'M747 479L764 482')
          l('#fff6bd', 3, 'M737 482Q745 475 754 475')
          c.globalAlpha = 1
        }
      }
      function signal() {
        // 前臂在自己的坐标系里画；把上臂轮廓反转回肩，肘弯处仍是一整张袖子。
        const a = (-v.bend * Math.PI) / 180,
          co = Math.cos(a),
          si = Math.sin(a)
        const q = (x, y) =>
          `${618 + (x - 618) * co - (y - 571) * si} ${571 + (x - 618) * si + (y - 571) * co}`
        turn(535, 595, v.arm, () =>
          turn(618, 571, v.bend, () => {
            turn(720, 514, v.wrist, hand)
            farSleeve(
              `M${q(508, 575)}Q${q(548, 542)} ${q(588, 555)}Q611 538 636 535Q662 512 685 499L707 552Q670 587 642 595Q636 603 624 603Q${q(576, 638)} ${q(521, 638)}Z`,
              `M${q(553, 555)}L${q(587, 559)}Q618 536 637 538Q668 509 693 502`,
            )
          }),
        )
      }
      // 同一双手解两个袖口；外套绕胯转，裙和靴子留在地面。
      function fit(draw, x, y, X, Y, ax, ay) {
        const u = X - x,
          w = Y - y,
          dx = u + v.dx - ax,
          dy = w + v.dy - ay
        at(
          x + ax,
          y + ay,
          ((Math.atan2(dy, dx) - Math.atan2(w, u)) * 180) / Math.PI,
          Math.hypot(dx, dy) / Math.hypot(u, w),
          () => {
            c.translate(-x, -y)
            draw()
          },
        )
      }
      skirt()
      turn(217, 647, v.lean, () => {
        coat()
        at(243, 267 + Math.max(0, v.mum.angle - 10) * 0.87, v.mum.angle, 1, () => {
          c.translate(-112, -208)
          motherHead(() => features(false))
        })
      })
      fit(sleeve, 145, 330, 334, 586, 5.53 * v.lean, -1.26 * v.lean)
      legs()
      turn(502, 769, v.reach, () => {
        signal()
        jacket()
      })
      fit(nearSleeve, 465, 587, 398, 631, 3.17 * v.reach, -0.65 * v.reach)
      at(v.dx, v.dy, 0, 1, nearCuff)
      turn(502, 769, v.reach, () => {
        at(507, 568, -6, 0.7, () => collar(true))
        at(509, 551, v.girl.angle, 1, () => {
          c.translate(-82, -158)
          childHead(() => features(true))
        })
      })
      at(v.dx, v.dy, 0, 1, () => {
        grip(v.tether)
        turn(398, 665, v.tether, () => turn(342, 684, v.fish - v.tether, carp))
      })
    },
  )
}
function framePath(dir, i) {
  return path.join(dir, String(i).padStart(3, '0') + '.png')
}
// 用落盘帧排表，避免延迟绘图时八格全引用同一块复用的缓冲区。
async function strip(dir) {
  const samples = [0, 15, 28, 43, 60, 70, 79, 105]
  const page = createCanvas(2920, 2480),
    g = page.getContext('2d')
  const bg = g.createLinearGradient(0, 0, 2920, 2480)
  bg.addColorStop(0, '#21364c')
  bg.addColorStop(1, '#161d31')
  g.fillStyle = bg
  g.fillRect(0, 0, 2920, 2480)
  g.imageSmoothingQuality = 'high'
  function label(str, x, y, size, color = '#edb773') {
    g.fillStyle = color
    g.font = `600 ${size}px "Noto Sans SC"`
    g.fillText(str, x, y)
  }
  label('平安镇   /   回灯渡      ·      娘，快看！', 80, 92, 56)
  label('第二幕    04.00 – 08.00 s     /     30 fps     /     V2.2', 1975, 91, 36, '#b8cdd6')
  const names = [
    '听见动静',
    '抬眼寻声',
    '轻拉一下',
    '母亲低头',
    '转回举肘',
    '松开食指',
    '指向右上',
    '一起望去',
  ]
  const crops = [
    [28, 372, 919, '牵手上提'],
    [43, 679, 650, '回望母亲'],
    [60, 320, 1335, '鱼灯回摆'],
    [79, 965, 695, '展指落定'],
  ]
  for (const [n, f] of samples.entries()) {
    const img = await loadImage(framePath(dir, f))
    const x = 80 + (n % 4) * 700,
      y = 150 + Math.floor(n / 4) * 880
    g.drawImage(img, x, y, 645, 757)
    label('F' + String(f).padStart(3, '0'), x, y + 818, 37)
    label(names[n], x + 150, y + 818, 40, '#ffe6b3')
    const i = crops.findIndex((t) => t[0] === f)
    if (i < 0) continue
    const [, left, top, note] = crops[i],
      cx = 80 + i * 700
    g.fillStyle = '#2c4057'
    g.fillRect(cx, 1930, 645, 396)
    g.drawImage(img, left, top, 645, 396, cx, 1930, 645, 396)
    label('F' + String(f).padStart(3, '0') + '   ' + note, cx, 2401, 37, '#b8cdd6')
  }
  fs.writeFileSync(path.join(__dirname, 'event.jpg'), page.toBuffer('image/jpeg', 94))
}
function render(dir) {
  assert(dir, 'pass an output directory')
  fs.mkdirSync(dir, { recursive: true })
  const pad = 96,
    stage = createCanvas(W + 2 * pad, H + 2 * pad),
    c = stage.getContext('2d')
  const out = createCanvas(W, H),
    ctx = out.getContext('2d')
  let soles
  for (let i = 0; i < 120; i++) {
    c.clearRect(0, 0, stage.width, stage.height)
    c.save()
    c.translate(pad, pad)
    drawPair(c, i)
    c.restore()
    for (const box of [
      [0, 0, stage.width, pad],
      [0, pad + H, stage.width, pad],
      [0, pad, pad, H],
      [pad + W, pad, pad, H],
    ]) {
      const edge = c.getImageData(...box).data
      assert(
        !new Uint32Array(edge.buffer, edge.byteOffset, edge.length / 4).some((px) => px),
        `F${i} clipped near ${box}`,
      )
    }
    const feet = c.getImageData(pad, pad + 1750, 1290, H - 1750).data
    if (soles) assert.deepEqual(feet, soles, `F${i} shoe moved`)
    else soles = feet
    ctx.clearRect(0, 0, W, H)
    ctx.drawImage(stage, -pad, -pad)
    fs.writeFileSync(framePath(dir, i), out.toBuffer('image/png'))
  }
  return strip(dir)
}
module.exports = { drawPair, strip }
if (require.main === module) render(process.argv[2])
