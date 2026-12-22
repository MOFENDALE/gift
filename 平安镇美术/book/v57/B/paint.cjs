// 松风衔日 · 自绘长幅。以 1170 × 2532 为纸面坐标。
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const { createCanvas, Path2D } = require('@napi-rs/canvas');
const { PI, sin, cos, abs, floor, hypot } = Math;
const W = 1170,
  H = 2532,
  scale = 2;
const paper = createCanvas(W * scale, H * scale),
  g = paper.getContext('2d');
g.scale(scale, scale);
g.lineCap = g.lineJoin = 'round';
let seed = 3809518;
function R(a = 0, b = 1) {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return a + (b - a) * (seed / 4294967296);
}
const choice = (xs) => xs[floor(R(0, xs.length))];
const clamp = (n) => Math.max(0, Math.min(1, n));
function style(grad, tones) {
  tones.forEach((c, i) => grad.addColorStop(i / (tones.length - 1), c));
  return grad;
}
const grad = (x, y, u, v, ...tones) => style(g.createLinearGradient(x, y, u, v), tones);
const sky = (a, b, ...colors) => grad(0, a, 0, b, ...colors);
const radial = (x, y, r, ...colors) => style(g.createRadialGradient(x, y, 0, x, y, r), colors);
function within(fn) {
  g.save();
  fn();
  g.restore();
}
function place(x, y, s, a, fn, sy = s) {
  within(() => {
    g.translate(x, y);
    g.rotate(a);
    g.scale(s, sy);
    fn();
  });
}
function fade(alpha, fn) {
  within(() => {
    g.globalAlpha *= alpha;
    fn();
  });
}
function box(x, y, w, h, c) {
  g.fillStyle = c;
  g.fillRect(x, y, w, h);
}
function draw(d, c, l, w = 1) {
  const p = typeof d === 'string' ? new Path2D(d) : d;
  if (c) {
    g.fillStyle = c;
    g.fill(p);
  }
  if (l) {
    g.strokeStyle = l;
    g.lineWidth = w;
    g.stroke(p);
  }
  return p;
}
const ink = (d, c, w) => draw(d, null, c, w);
const cut = (p, fn) =>
  within(() => {
    g.clip(p);
    fn();
  });
function line(x, y, u, v, c, w = 1) {
  g.strokeStyle = c;
  g.lineWidth = w;
  g.beginPath();
  g.moveTo(x, y);
  g.lineTo(u, v);
  g.stroke();
}
function egg(x, y, w, h, c, a = 0, l, t) {
  const d = new Path2D();
  d.ellipse(x, y, w, h, a, 0, 2 * PI);
  return draw(d, c, l, t);
}
function wash(x, y, w, h, c, a = 0) {
  place(x, y, w, a, () => box(-1, -1, 2, 2, radial(0, 0, 1, c, c.slice(0, 7) + '00')), h);
}
function foil(x, y, w, h, n, m = 1) {
  for (let i = 0; i < n; i++) {
    let r = R() ** 0.65,
      a = R(0, PI * 2),
      u = x + w * cos(a) * r,
      v = y + h * sin(a) * r;
    let s = (0.3 + R() ** 4 * 4.5) * m;
    line(
      u,
      v,
      u + s * 0.9,
      v + R(-0.6, 0.6) * s,
      choice(['#fff1a6c0', '#b5792f93', '#edb14fc2', '#ffe39ad8', '#fff8dcca']),
      R(0.4, 1.4) * s,
    );
  }
}
const gold = ['#9e6128', '#fcda83', '#fff1a8', '#cf9142', '#f9df8d'];
// 云气以弧线收头，薄金界出内外层
function bank(x, y, s, a, opacity = 1) {
  place(
    x,
    y,
    s,
    a,
    () =>
      fade(opacity, () => {
        const d =
          'M-378 38C-285 18 -210 42 -151 5C-122 -14 -94 -22 -65 -16C-49 -71 31 -85 67 -44C95 -56 139 -50 150 -10C177 -19 217 -10 242 10C295 43 420 12 534 42C439 37 349 60 249 57C137 53 28 104 -118 74C-187 55 -281 39 -378 38';
        draw(d, sky(-63, 81, '#fffce8', '#fff2cdde', '#f9db9d11'), '#e7b666a0', 1.4);
        for (let i = 0; i < 4; i++)
          place(i * 3, i * 7, 1 - i * 0.058, 0, () => {
            ink(
              'M-372 38C-285 18 -210 42 -151 5C-122 -14 -94 -22 -65 -16C-49 -71 31 -85 67 -44C95 -56 139 -50 150 -10C177 -19 217 -10 242 10C295 43 420 12 516 39',
              i ? '#e1b96a77' : '#fff6d6',
              i ? 1 : 2.4,
            );
          });
        ink(
          'M-218 44Q-129 39 -82 17C-26 -8 -42 -30 -11 -36C23 -43 56 -6 26 9C4 20 -18 5 -5 -8Q5 -18 14 -8M62 -9C66 -32 116 -31 109 -7C106 5 84 5 90 -5M-52 38C66 17 124 38 169 15Q190 6 216 19',
          grad(-136, 0, 210, 0, ...gold),
          1.6,
        );
      }),
    abs(s) * 0.71,
  );
}
function dawn() {
  box(0, 0, W, H, sky(0, 1230, '#eacc92', '#f8e8c3', '#fff2d7', '#ffe1af', '#fff5cb'));
  wash(543, 270, 654, 379, '#fff9e1f8');
  wash(792, 650, 545, 439, '#f498617a');
  wash(782, 620, 345, 336, '#fffebbeb');
  for (let i = 0; i < 125; i++) {
    const x = R(-80, 1350),
      y = R(0, 900);
    wash(x, y, R(30, 420), R(1, 19), choice(['#f89a5121', '#f9ffff29', '#fffcec56']), -0.053);
  }
  for (let [x, y, w, h] of [
    [46, 240, 290, 550],
    [1112, 272, 251, 479],
    [505, 13, 390, 109],
  ]) {
    wash(x, y, w, h, '#d4a34d67');
    foil(x, y, w, h, 1600, 1.12);
  }
  bank(64, 109, 1.34, -0.14, 0.74);
  bank(1037, 108, -1.1, 0.08, 0.75);
  const rim = grad(742, 494, 862, 779, ...gold);
  egg(790, 623, 119, 119, sky(501, 743, '#ad2523', '#d83925', '#ea5833', '#f5954e'), 0, rim, 3.4);
  for (let i of [128, 132, 176])
    egg(790, 623, i, i, null, 0, i === 128 ? '#be8728ad' : '#fff6c4a2', i === 132 ? 2.7 : 1);
  for (let i = 0; i < 48; i++) {
    const a = R(0, 6.28),
      r = R(129, 140),
      q = r + R(5, 90);
    line(790 + cos(a) * r, 623 + sin(a) * r, 790 + cos(a) * q, 623 + sin(a) * q, '#fff6c47f', R(0.6, 1.7));
  }
  foil(837, 705, 108, 45, 300, 0.72);
  bank(1073, 571, -0.94, -0.1, 0.83);
  bank(634, 726, 1.06, -0.068);
}
// 各山头由主脊、侧面、凹壑构成。皴线顺着脊褶下行。
// 先积石青、石绿。每屏山峰分别裁出脊线，破笔分坡，用短点补苔。
const rock = [
  ['#517f82', '#a1b89d', '#f8e6aa', '#8c8451'],
  ['#246179', '#68aa9c', '#d6cc81', '#216468'],
  ['#103d55', '#217782', '#8cc698', '#14465b'],
  ['#122e42', '#154e5c', '#4f9a79', '#113f42'],
  ['#0d212f', '#143846', '#316260', '#152d35'],
];
function ridge(x, y, w, h, layer, slant = 0, opacity = 1) {
  const [dark, mid, lit, deep] = rock[layer];
  const count = Math.round(w / 1.3),
    phi = R(0, 10),
    bend = R(-0.18, 0.18),
    freq = R(7, 14);
  const brim = [],
    path = new Path2D();
  const upper = R(0.7, 1.35);
  for (let j = 0; j <= count; j++) {
    let m = (2 * j) / count - 1,
      u = abs(m);
    let z =
      u ** 1.36 * (0.78 + bend * m) +
      0.055 * sin(freq * m + phi) +
      0.023 * cos(26 * m + phi * 2) +
      0.008 * sin(66 * m) +
      0.004 * cos(m * 137 + phi) +
      R(-0.003, 0.003);
    z += 0.018 * sin(20 * z + phi) + 0.006 * cos(40 * z) + 0.008 * sin(23 * m + phi);
    brim.push([x + w * m + slant * z, y + h * z]);
  }
  path.moveTo(...brim[0]);
  brim.slice(1).forEach((p) => path.lineTo(...p));
  const closed = new Path2D(path);
  closed.lineTo(x + w * 1.37 + slant, y + 1.13 * h);
  closed.lineTo(x - w * 1.37 + slant, y + 1.13 * h);
  closed.closePath();
  fade(opacity, () => {
    draw(closed, sky(y, y + h, mid, mid, dark, deep));
    cut(closed, () => {
      for (let k = 0; k < 26; k++) {
        const j = Math.round(R(0.04, 0.96) * count),
          t = j / count - 0.5;
        const [u, v] = brim[j];
        const dx = slant * 0.81 + t * w * 0.91 + w * 0.24 * sin(j * 1.3);
        const ax = u + dx * 0.32 + R(-0.16, 0.13) * w,
          ay = v + h * R(0.12, 0.27);
        const bx = u + dx * 0.67 + R(-0.21, 0.04) * w,
          by = v + h * R(0.37, 0.59);
        const z = R(0.52, 0.99),
          endX = u + dx,
          endY = v + h * z;
        const width = R(0.06, 0.41) * w;
        const back = new Path2D();
        back.moveTo(u, v);
        back.bezierCurveTo(ax, ay, bx, by, endX, endY);
        back.lineTo(endX + width * 1.4, endY);
        back.bezierCurveTo(bx + width * 0.82, by, ax + width, ay, u + width, v - 0.19 * h);
        back.closePath();
        draw(
          back,
          grad(u, v, u + width, v, choice([deep + 'ae', dark + 'c4', lit + 'b0', lit + '82']), mid + '00'),
        );
        for (let q = 0; q < 9; q++) {
          const ox = R(0.1, 0.57) * width,
            oy = R(-24, 57);
          let stroke = new Path2D();
          stroke.moveTo(u + ox * 0.33, v + oy);
          stroke.bezierCurveTo(ax + ox, ay + oy * 0.68, bx + ox * 1.41, by + oy, endX + ox * 0.88, endY);
          ink(stroke, choice([deep + '48', dark + '5f', lit + '52', '#ffdc842e']), R(0.41, 2.69));
        }
        if (k % 4 === 0) {
          const p = new Path2D();
          p.moveTo(u, v);
          p.bezierCurveTo(ax, ay, bx, by, endX, endY);
          ink(p, sky(v, endY, '#ffe4a5b0', '#ffd07700'), 1.52);
        }
      }
      for (let j = 0; j < 53; j++) {
        const [u, v] = choice(brim);
        wash(
          u,
          v + R(-0.02, 0.23) * h,
          w * R(0.12, 0.48),
          h * R(0.11, 0.37),
          choice([lit + '88', '#61995e65', '#2169986c', '#eab65f48']),
          R(-0.87, 0.9),
        );
      }
      const haze = layer < 3 ? '#fcf0d1' : '#f5e8bc';
      box(
        x - w * 1.38 - abs(slant),
        y,
        2 * (w * 1.38 + abs(slant)),
        1.15 * h,
        sky(y + h * 0.08, y + h * 0.97, haze + '00', haze + '12', haze + '7c', haze + 'ff'),
      );
    });
    ink(path, dark + 'b0', 2);
    ink(path, grad(x - w, y, x + w, y + h, ...gold), 1.41);
    for (let i = 0; i < w * 0.1; i++) {
      let [u, v] = choice(brim);
      if (v > y + 0.36 * h) continue;
      if (R() < 0.14 && layer > 0 && w > 140) copse(u, v + 3, R(0.22, 0.53), deep);
      for (let j = 0; j < 12; j++) {
        const a = R(-9, 10),
          b = R(-5, 5) + a * 0.56;
        egg(
          u + a,
          v + b,
          R(0.8, 3.6) * upper,
          R(1, 3.35),
          choice([dark, mid, deep, '#f6d58b']),
          R(-0.21, 0.38),
        );
      }
    }
  });
}
// 山间的偃松、金顶和瀑布
function copse(x, y, s, q) {
  place(x, y, s, 0, () => {
    ink('M3 5Q-5 -8 1 -16L-1 -35M-1 -8L-13 -16M0 -14L14 -20', q, 2);
    for (let [a, b, w] of [
      [2, -33, 11],
      [10, -21, 14],
      [-11, -18, 13],
      [-5, -25, 10],
    ]) {
      for (let i = 0; i < 10; i++) {
        let u = R(-w, w),
          v = b + u * u * 0.017 + R(-3, 2);
        egg(a + u, v, 4, 3, q);
        if (R() < 0.44) line(a + u - 2, v - 2, a + u + 2, v - 3, '#e3ce84b5', 1.24);
      }
    }
  });
}
function bluff(x, y, s, q) {
  place(
    x,
    y,
    s,
    0,
    () => {
      const face = draw(
        'M-95 -43C51 -12 104 -51 135 -14L181 -10L201 3L234 6L238 27L219 42C234 87 218 109 256 138Q277 143 289 183L333 221L419 263L477 334H-115Z',
        sky(-26, 254, '#275a4c', '#123951', '#267476', '#a7cc9b94', '#fbeec900'),
      );
      cut(face, () => {
        ink(
          'M-28 -43C51 -12 104 -51 135 -14L181 -10L201 3L234 6L238 27L219 42C234 87 218 109 256 138Q277 143 289 183L333 221',
          sky(0, 220, '#ffe393', '#e4972b00'),
          4.6,
        );
        for (let j = 0; j < 21; j++) {
          let u = R(-35, 241),
            v = R(14, 77) + u * 0.091;
          const l = R(-24, 24);
          const m = new Path2D();
          m.moveTo(u, v - 60);
          m.lineTo(u + 22, v - 13);
          m.lineTo(u + 8, v + 9);
          m.lineTo(u + 35 + l, v + 60);
          m.lineTo(u + 38 + l, v + 94);
          m.lineTo(u + 96, v + 162);
          m.lineTo(u + 18, v + 172);
          m.lineTo(u + l, v + 86);
          m.lineTo(u + l + 5, v + 71);
          m.lineTo(u - 8, v + 47);
          m.closePath();
          draw(
            m,
            grad(
              u,
              v,
              u + 39,
              v - 12,
              ...choice([
                [q, '#69865b42'],
                ['#14425388', '#165878'],
                ['#95b16d92', '#214c51aa'],
              ]),
            ),
            '#10484068',
            1,
          );
          for (let a = 0; a < 6; a++) {
            const w = R(0, 16);
            place(u + w, v, 1, 0, () =>
              ink(
                'M0 -53L10 -16L1 6L' + (16 + l) + ' 56Q' + (22 + l) + ' 110 74 147',
                choice(['#0e3a53bd', '#f5d1838d', '#98ac6980']),
                R(0.43, 1.42),
              ),
            );
          }
        }
        wash(139, 57, 157, 105, '#1f47449f');
        box(-92, 130, 585, 217, sky(132, 278, '#fbebc700', '#f4e3b6c8', '#f8e6ba'));
      });
      for (let j = 0; j < 22; j++) {
        let u = R(0, 205);
        copse(u, -20 + u * 0.118 + R(-11, 5), R(0.66, 1.88), q);
      }
      for (let [a, b, k] of [
        [224, 58, 0.65],
        [256, 143, 1.18],
        [281, 169, 0.75],
        [303, 193, 0.58],
        [231, 133, 1.2],
      ])
        copse(a, b, k, q);
      if (s > 0) {
        draw(
          'M167 4C172 37 157 70 173 94C198 129 178 201 214 252H154C189 164 144 141 152 105C155 64 162 35 155 5Z',
          sky(0, 218, '#fffde4', '#b8e6d9', '#e4ecd700'),
        );
        for (let i = 0; i < 16; i++)
          place(R(-7, 6), 0, 1, 0, () =>
            ink(
              'M163 4C159 54 150 69 162 100S181 155 181 234',
              sky(0, 223, '#fffde5ec', '#fffde5ab', '#fffde500'),
              R(0.52, 2),
            ),
          );
      } else {
        ridge(22, 49, 101, 186, 3, 8);
        copse(44, 52, 2.1, q);
        copse(81, 59, 1.37, q);
      }
      wash(205, 223, 279, 134, '#fff1ce');
    },
    abs(s),
  );
}
function pavilion(x, y, s) {
  place(x, y, s, 0, () => {
    const roof = 'M-86 -2C-49 5 -14 -29 0 -34C15 -26 44 0 86 -2C55 19 -58 18 -86 -2';
    for (let i of [-1, 1]) {
      box(i * 44 - 4, -62, 8, 62, '#813a28');
      box(i * 44 - 4, -62, 3, 62, '#e59b58');
      box(i * 18 - 4, -62, 8, 62, '#542f27');
      box(i * 18 - 4, -62, 3, 62, '#d66a43');
      line(i * 60, -49, i * 44, -28, '#843521', 4);
      wash(i * 62, -31, 23, 29, '#ff902cdc');
      egg(i * 62, -31, 7, 9.5, radial(i * 62, -32, 9, '#ffe67b', '#f0511d', '#bd2519'), 0, '#fcbe57', 1.2);
      line(i * 62, -23, i * 62, -14, '#bc6638', 2);
    }
    box(-49, -10, 98, 9, '#914b37');
    box(-54, -13, 108, 3, '#f9cd78');
    for (let i = -5; i <= 5; i++) box(i * 10, -22, 2.4, 13, '#763822');
    line(-53, -21, 53, -21, '#9f3320', 3);
    for (let j of [0, 1])
      place(0, -58 - j * 22, 1 - j * 0.34, 0, () => {
        box(-48, 9, 96, 10, '#a3482c');
        line(-48, 10, 48, 10, '#fbca72', 3);
        draw(roof, sky(-30, 15, '#286365', '#134151', '#122833'), '#704929', 1.2);
        for (let k = -9; k < 10; k++) line(k * 1.2, -26, k * 6, 9 - abs(k) * 0.6, '#bac78e93', 1.1);
        ink('M-92 -9C-74 12 -8 1 0 -39C12 1 74 12 92 -9M-84 0Q-73 10 0 12Q73 10 84 0', '#f6cb77', 2.8);
        line(0, -34, 0, -51, '#77522e', 3);
        egg(0, -51, 3, 4, '#ffcd6a');
      });
  });
}
function landscape() {
  for (let p of [
    [12, 445, 223, 601, 0, -3],
    [1143, 414, 245, 741, 0, 55],
    [947, 634, 193, 433, 0, 4],
    [330, 664, 256, 426, 0, 42],
    [651, 837, 185, 264, 0, 15],
  ])
    ridge(...p);
  wash(650, 944, 1063, 298, '#fff1cc');
  for (let p of [
    [781, 842, 221, 460, 1, 49],
    [388, 785, 200, 457, 1, -68],
    [172, 631, 194, 582, 1, -28],
    [1081, 622, 166, 666, 1, 46],
  ])
    ridge(...p);
  bank(290, 873, 1.15, -0.013, 0.8);
  bank(1028, 825, -1.17, -0.042, 0.85);
  for (let p of [
    [52, 553, 212, 685, 2, -10],
    [151, 749, 180, 557, 2, -51],
    [1172, 689, 179, 631, 2, -6],
    [1004, 938, 179, 462, 2, 12],
  ])
    ridge(...p);
  for (let i = 0; i < 34; i++) {
    const x = R(0, W);
    copse(x, 1232 - R(0, 40) - abs(x - 610) * 0.18, R(0.3, 0.94), '#437b6b');
  }
  bank(660, 1160, -1.8, -0.03, 0.9);
  wash(562, 1018, 559, 386, '#ffefcdef');
  box(0, 1130, W, 640, sky(1130, 1628, '#ffefc500', '#fce6bb', '#c7d3ad', '#66aa9f', '#3e8888'));
  for (let i = 0; i < 1200; i++) {
    let x = R(0, W),
      y = R(1266, 1640);
    line(x, y, x + R(2, 89), y, choice(['#abcdad66', '#195b6745', '#fef9c697', '#f3d28095']), R(0.3, 1.9));
  }
  bluff(1196, 1114, -0.89, '#17474a');
  bluff(-9, 1064, 1.2, '#163d42');
  draw(
    'M-25 1072L111 1068L135 1052L164 1057L239 1066L234 1077Q176 1082 160 1082Q85 1116 -32 1119Z',
    '#204741',
    '#edc780',
    1.45,
  );
  for (let i = 0; i < 140; i++) {
    const x = R(0, 190),
      y = 1085 + R(-2, 17) - x * 0.04;
    egg(x, y, R(1, 6), R(1, 3), choice(['#194f4a', '#597344', '#28605d', '#e5c36c']), -0.15);
  }
  box(108, 1072, 124, 5, '#715835');
  pavilion(158, 1072, 1.04);
  copse(98, 1062, 2.1, '#184748');
  copse(250, 1108, 1.19, '#163c42');
  wash(247, 1328, 501, 114, '#fff1cdfe');
  wash(1083, 1332, 436, 113, '#fff3d7');
  box(0, 1240, W, 319, sky(1240, 1555, '#fff4d800', '#fff2cd7a', '#ffedc8', '#cdd6ac', '#75ad9d'));
  bank(62, 1384, 0.89, -0.19, 0.91);
  bank(1124, 1390, -0.91, 0.09, 0.87);
  for (let i = 0; i < 482; i++) {
    const x = R(-180, W + 47),
      y = R(1358, 1560);
    line(x, y, x + R(8, 91), y, choice(['#fff3be96', '#edb74d66', '#30847028', '#fffcd477']), R(0.3, 1.84));
  }
  wash(630, 1424, 424, 250, '#fff3ceec');
  for (let i = 0; i < 368; i++) {
    let a = R(0, 6.28),
      q = R(),
      x = 739 + q * cos(a) * 163,
      y = 1408 + q * sin(a) * 158;
    line(x, y, x + R(2, 42), y, choice(['#fffade', '#f7d07b', '#fff0b6']), R(0.65, 2.3));
  }
  foil(100, 896, 173, 88, 326);
  foil(1038, 973, 174, 78, 275);
}
function shore() {
  let slab = draw(
    'M-30 1485C91 1441 245 1520 361 1512L533 1501L655 1514Q854 1491 932 1517L1071 1495L1197 1450V2540H-15Z',
    sky(1478, 2491, '#fff0c7', '#f1cc8e', '#f4e0af', '#e9c58a', '#c89f65'),
    '#e9c582',
    3,
  );
  cut(slab, () => {
    wash(580, 1734, 711, 388, '#fff4ce');
    for (let i = 0; i < 250; i++) {
      let x = R(-44, 1198),
        y = R(1503, 2214);
      wash(x, y, R(3, 137), R(0.76, 19), choice(['#b5773421', '#fedb8b42', '#ffffd34a']), R(-0.084, 0.06));
    }
    foil(105, 1673, 241, 200, 530);
    foil(1033, 1698, 221, 215, 514);
  });
  bank(3, 1568, 1.12, 0.094, 0.95);
  bank(1125, 1532, -0.92, -0.05, 0.86);
  bank(100, 1868, 1.3, 0.12, 0.7);
  bank(1018, 1891, -1.22, -0.16, 0.9);
  ridge(40, 2176, 349, 580, 2, -45);
  ridge(1248, 2030, 360, 631, 2, 72);
  ridge(1130, 2257, 168, 496, 3, 146);
  ridge(10, 2226, 212, 517, 3, -62);
  bank(237, 2404, 1.52, -0.039, 0.94);
  bank(852, 2476, -1.9, -0.18, 0.91);
}
// 一鹤正展，一鹤压翼。初级飞羽白，次级飞羽墨黑。
function feather(ax, ay, x, y, w, c, e, angle) {
  const h = hypot(x - ax, y - ay);
  place(ax, ay, 1, Math.atan2(y - ay, x - ax), () => {
    const p = new Path2D();
    p.moveTo(0, -w * 0.43);
    p.quadraticCurveTo(h * 0.59, -w * 0.74, h, angle);
    p.bezierCurveTo(h * 0.89, w * 0.53 + angle, h * 0.27, w * 0.56, 0, w * 0.5);
    draw(p, c, e, 0.71);
    line(0, 0, h * 0.84, angle * 0.68, '#f7e2ba87', 0.72);
  });
}
// 翼根短绒覆盖肩缝，长羽按螺旋开扇，最外侧几根各自翻尖。
function plumage(x, y, u, v, w, c, rim, flex) {
  const h = hypot(u - x, v - y);
  place(x, y, 1, Math.atan2(v - y, u - x), () => {
    const d = new Path2D();
    d.moveTo(0, -w * 0.35);
    d.bezierCurveTo(0.35 * h, -w * 0.53, 0.69 * h, -w * 0.55 - flex * 0.43, h, flex);
    d.bezierCurveTo(h * 0.81, w * 0.7 - flex * 0.36, 0.48 * h, w * 0.57, 0, 0.37 * w);
    draw(d, c, rim, 0.86);
    const shaft = new Path2D();
    shaft.moveTo(0, 0);
    shaft.quadraticCurveTo(h * 0.65, -flex * 0.57, h * 0.89, flex * 0.49);
    ink(shaft, '#fcf2ce99', 0.65);
  });
}
function wing(high) {
  const f = high ? '#775232' : '#725233';
  draw('M12 0Q-1 -51 7 -92Q-29 -95 -58 -66L-48 -19Q-29 -11 -14 3Z', '#343533');
  for (let i = 0; i < 12; i++) {
    const t = i / 11;
    plumage(
      -24 + 27 * t,
      -9 - 58 * t,
      -84 + 22 * t * t,
      -39 - 58 * t,
      18 - 3 * t,
      grad(0, -58, 0, 12, '#2d373c', '#162027', '#0f2028'),
      '#101820',
      8 - 2 * t,
    );
  }
  draw(
    'M-13 4Q-44 -28 -41 -68Q-11 -75 12 -92L18 -42L18 3Z',
    sky(-91, 0, '#e0ceb1', '#fffefa', '#eddbc2'),
    f,
    1,
  );
  const tips = high
    ? [
        [-66, -97],
        [-59, -109],
        [-54, -119],
        [-48, -129],
        [-40, -135],
        [-29, -148],
        [-18, -154],
        [-5, -163],
        [9, -147],
        [19, -134],
      ]
    : [
        [-68, -102],
        [-62, -113],
        [-55, -123],
        [-48, -134],
        [-39, -141],
        [-26, -151],
        [-14, -154],
        [1, -158],
        [17, -156],
        [26, -151],
      ];
  tips.forEach(([x, y], i) => {
    plumage(
      -30 + 5 * i,
      -51 - 3 * i,
      x,
      y,
      15 - i * 0.64,
      grad(0, -92, 0, -36, '#fffefa', '#fff8ec', '#ddceb5', '#f4ecd8'),
      f,
      i < 4 ? 6 : 11,
    );
  });
  for (let i = 0; i < 17; i++) {
    const t = i / 16;
    feather(
      -8 + 25 * t,
      1 - 70 * t,
      -54 + 45 * t,
      -25 - 69 * t,
      12 - t * 3,
      grad(-43, -28, 10, -17, '#fffce7', '#f3ead4', '#b4926f'),
      '#a99572',
      -1.32,
    );
  }
  draw(
    'M-23 -4C-46 -33 -10 -66 7 -85Q24 -90 20 -68C14 -47 23 -21 26 3',
    grad(18, -21, -34, -23, '#fffdf4', '#fff6dd', '#eadbc5', '#a07f5c'),
    f,
    1,
  );
  for (let j = 0; j < 13; j++) {
    const y = -j * 5.2,
      x = -18 - 0.29 * y;
    ink('M' + (x + 11) + ' ' + (y - 5) + 'q-8 -1 -13 -9', '#9174537e', 0.91);
  }
}
function bird(x, y, k, a, sweep) {
  place(x, y, k, a, () => {
    for (let j of [0, 1]) {
      const u = -158 - j * 9,
        v = 5 + j * 10;
      line(-39, j * 5, u, v, '#212f31', 2.65);
      egg(-110, v * 0.75, 4, 2.4, '#212d32');
      for (let n of [-1, 0, 1]) line(u + 4, v, u - 12 + 3 * abs(n), v + n * 3.4, '#332e27', 1.5);
    }
    place(0, 0, sweep ? 1 : 0.9, sweep ? -0.04 : -0.62, () => wing(true), sweep ? 0.83 : 0.5);
    for (let j = 0; j < 7; j++)
      feather(-25, j - 4, -81 + j * 1.3, j * 2.75 - 12, 7.6, '#fff9ec', '#987859', -1);
    draw(
      'M-64 1Q-25 -37 13 -19C38 -10 57 -5 88 -13L95 -7C76 -2 51 6 31 14C-7 29 -28 13 -64 1',
      sky(-19, 19, '#fffefa', '#fff7e2', '#d1c5af'),
      '#806242',
      1.2,
    );
    draw(
      'M22 -14C62 -4 85 -18 98 -21Q118 -25 119 -14C117 -10 108 -6 97 -7C66 7 50 9 36 11Q26 2 22 -14',
      sky(-25, 10, '#fffdd9', '#172228', '#172c34'),
      '#514832',
      1,
    );
    ink('M30 -11C55 -4 82 -18 102 -19', '#fffbe8', 3.2);
    egg(106, -21, 9, 3.4, '#d12a17', -0.07, '#883825', 0.78);
    egg(110, -15, 2.3, 2.3, '#0f161d', 0, '#fcca6f', 0.94);
    egg(110.6, -15.6, 0.7, 0.7, '#fff6bf');
    draw('M117 -17L161 -20L117 -11Z', '#b18b48', '#635738', 1);
    line(118, -16, 154, -19, '#fff6cc', 1);
    place(-3, 6, 1, sweep ? 0.23 : -0.46, () => wing(false), sweep ? -0.73 : -1.15);
    draw(
      'M-39 -6Q-27 -18 -6 -10Q14 -10 23 2Q9 -1 4 3L10 7Q-7 1 -31 3Z',
      sky(-17, 6, '#fffdf2', '#fff9e9', '#e1cfa9b5'),
    );
    for (let i = 0; i < 5; i++) ink('M' + (-35 + i * 9) + ' -8q3 0 6 6', '#ba925f7a', 0.77);
  });
}
function pair() {
  bird(407, 722, 0.568, -0.22, false);
  bird(541, 588, 0.88, -0.26, true);
}
// 由笔压定枝干各截粗细。跨节引丝，老皮积斑。
function point(b, t, side = 0) {
  const i = Math.min(b.length - 2, floor(t)),
    k = t - i;
  function spline(c) {
    const a = b[Math.max(i - 1, 0)][c],
      d = b[Math.min(i + 2, b.length - 1)][c],
      m = b[i][c],
      n = b[i + 1][c];
    return m + k * 0.5 * (n - a + k * (2 * a - 5 * m + 4 * n - d + k * (3 * (m - n) + d - a)));
  }
  let x = spline(0),
    y = spline(1),
    w = spline(2);
  const dx = b[i + 1][0] - b[i][0],
    dy = b[i + 1][1] - b[i][1],
    s = (w * side) / hypot(dx, dy);
  return [x - s * dy, y + s * dx, w];
}
function bough(b, old = true) {
  const m = b.length - 1,
    w = b[0][2];
  const strip = (u, v, a, n, jitter, c) => {
    const p = new Path2D();
    for (let j of [1, -1])
      for (let t = 0; t <= 34; t++) {
        let k = (j > 0 ? t : 34 - t) / 34;
        let [x, y] = point(b, u + k * (v - u), a + n * j + sin(k * 13 + a) * jitter);
        p.lineTo(x, y);
      }
    p.closePath();
    draw(p, c);
  };
  strip(0, m, 0, 1, 0.018, old ? '#382d29' : '#513326');
  strip(0, m, -0.22, 0.7, 0.057, old ? '#544236' : '#754031');
  strip(0, m, -0.49, 0.35, 0.08, old ? '#746044' : '#9b5635');
  strip(0, m, -0.84, 0.072, 0.024, '#f8d891');
  for (let i = 0; i < w * 5; i++) {
    const a = R(0, m * 0.96),
      v = Math.min(m, a + R(0.2, 2.4));
    strip(
      a,
      v,
      R(-0.91, 0.91),
      R(0.012, 0.092),
      R(0.03, 0.14),
      choice(['#201c1ea3', '#211a1781', '#2c2524c2', '#edc07088', '#b3915b83']),
    );
  }
  if (w > 7)
    for (let i = 0; i < 88; i++) {
      let [x, y, r] = point(b, R(0, m * 0.91), R(-0.93, 0.94));
      for (let n = 0; n < 5; n++) {
        let s = R(1, 5) * Math.min(1, r / 9);
        egg(
          x + R(-6, 6),
          y + R(-5, 5),
          s,
          s * 0.67,
          choice(['#c29c5cba', '#8f8a51a7', '#282d24c9', '#e8b96880', '#1b3333b3']),
          R(0, PI),
        );
      }
    }
}
// 松针簇顶见光，底层偏蓝，间露赭色短枝
function tuft(x, y, w, a) {
  place(x, y, w / 58, a, () => {
    egg(0, -17, 48, 20, '#153934dd');
    for (let j = 0; j < 75; j++) {
      const a = R(-1.94, 1.94),
        k = R(27, 63);
      const dx = sin(a) * k,
        dy = -cos(a) * k * 0.82;
      let p = new Path2D();
      p.moveTo(0, 4);
      p.quadraticCurveTo(dx * 0.42, dy * 0.72, dx, dy);
      p.quadraticCurveTo(dx * 0.53, dy * 0.52, 0, 4);
      draw(p, choice(['#133335', '#0c363a', '#184441', '#124139', '#215647']), '#153832', 1.25);
    }
    for (let j = 0; j < 100; j++) {
      const a = R(-1.9, 1.9),
        k = R(23, 62);
      const dx = sin(a) * k,
        dy = -cos(a) * k * 0.79;
      const p = new Path2D();
      p.moveTo(dx * 0.15, dy * 0.14);
      p.quadraticCurveTo(dx * 0.48, dy * 0.7, dx, dy);
      ink(p, choice(['#1f6158', '#488473', '#2d695c', '#78a36e', '#346251', '#e3bd68']), R(0.5, 1.55));
      if (R() < 0.22) line(dx * 0.88, dy * 0.93, dx, dy, '#ffdf8e', R(0.55, 1.75));
    }
    for (let k = 0; k < 5; k++)
      egg(R(-10, 10), R(-6, 2), R(1, 3), 1.75, '#a77037', R(-1, 1), '#e8c378', 0.43);
  });
}
function pine(x, y, w, h) {
  place(x, y, 1, 0, () => {
    for (let j = 0; j < 10; j++) {
      let u = R(-0.78, 0.78) * w,
        v = R(-0.7, -0.1) * h + (u / w) ** 2 * h * 0.63;
      line(R(-9, 8), 7, u, v, '#3c3226', R(2, 7));
      line(R(-6, 6), 6, u, v, '#a9763c', 0.95);
    }
    for (let j = 0; j < 24; j++) {
      let u = R(-0.88, 0.88),
        v = R(-0.55, 0.28) + u * u * 0.47;
      tuft(u * w, v * h, R(0.4, 0.91) * h, u * 1.08 + R(-0.3, 0.28));
    }
  });
}
function pines() {
  bough([
    [-32, 502, 38],
    [15, 444, 36],
    [21, 394, 31],
    [84, 343, 24],
    [110, 278, 18],
    [99, 221, 11],
    [179, 195, 8],
    [223, 154, 4],
    [302, 135, 1],
  ]);
  bough([
    [64, 354, 18],
    [119, 362, 14],
    [164, 316, 12],
    [209, 317, 10],
    [233, 308, 6],
    [258, 307, 2],
  ]);
  bough([
    [136, 214, 12],
    [131, 173, 8],
    [73, 130, 5],
    [60, 80, 3],
  ]);
  bough([
    [-36, 127, 15],
    [88, 110, 11],
    [183, 67, 7],
    [242, 76, 4],
    [342, 34, 2],
  ]);
  for (let p of [
    [17, 328, 73, 72],
    [77, 267, 82, 60],
    [209, 309, 66, 42],
    [159, 299, 76, 50],
    [264, 135, 83, 49],
    [164, 159, 114, 57],
    [15, 169, 80, 78],
    [345, 34, 124, 50],
    [220, 77, 97, 51],
    [76, 90, 126, 96],
  ])
    pine(...p);
  place(
    405,
    0,
    0.68,
    0,
    () => {
      bough([
        [1240, 2490, 39],
        [1152, 2409, 35],
        [1079, 2399, 31],
        [1018, 2342, 25],
        [947, 2315, 18],
        [879, 2323, 15],
        [835, 2302, 10],
        [779, 2308, 5],
        [734, 2280, 1],
      ]);
      bough([
        [1069, 2393, 19],
        [1004, 2421, 17],
        [955, 2418, 14],
        [909, 2449, 11],
        [805, 2451, 6],
        [757, 2477, 2],
      ]);
      bough([
        [986, 2323, 21],
        [1020, 2262, 16],
        [1001, 2212, 10],
        [1041, 2180, 6],
      ]);
      bough([
        [1155, 2411, 16],
        [1137, 2349, 11],
        [1164, 2285, 7],
      ]);
      for (let p of [
        [1077, 2345, 91, 54],
        [1160, 2277, 114, 71],
        [1124, 2146, 79, 64],
        [1018, 2198, 92, 59],
        [980, 2279, 80, 53],
        [857, 2280, 103, 61],
        [751, 2324, 103, 50],
        [977, 2411, 81, 51],
        [854, 2430, 113, 59],
        [691, 2475, 119, 64],
        [1095, 2501, 155, 74],
      ])
        pine(...p);
    },
    1,
  );
}
// 朱梅有正、侧、含蕊三种；枝梢穿插少数白梅
function bloom(x, y, s, a, tilt, white = false) {
  place(
    x,
    y,
    s,
    a,
    () => {
      const palette = white
        ? ['#fff6cd', '#fff8ed', '#fed7b2', '#bb6852']
        : ['#ffa288', '#ff6c58', '#d82e32', '#7d1b2a'];
      egg(0, 1, 14, 14, palette[3]);
      for (let i = 0; i < 5; i++) {
        place(0, 0, R(0.88, 1.08), (i * 2 * PI) / 5, () => {
          draw(
            'M0 3C-8 0 -18 -9 -12 -18Q-8 -25 -1 -22Q7 -27 13 -18C18 -11 9 -2 0 3',
            sky(-24, 2, ...palette),
            white ? '#e6a46e' : '#ad3526',
            0.86,
          );
          for (let j = -2; j <= 2; j++)
            ink('M0 0Q' + j + ' -1 ' + j * 4 + ' -16', white ? '#de9c725e' : '#ffcab388', 0.63);
          ink('M-12 -18Q-8 -25 -1 -22Q7 -27 13 -18', '#ffe6aa', 1.29);
        });
      }
      egg(0, 0, 5, 5, '#b33c1e');
      for (let j = 0; j < 19; j++) {
        let a = (j * 6.28) / 19,
          x = cos(a) * R(7, 14),
          y = sin(a) * R(7, 14);
        line(0, 0, x, y, choice(['#f4a132', '#ffe798', '#ffca4d']), 0.77);
        egg(x, y, R(0.97, 1.64), 1.14, '#fff1a1', a, '#aa5a21', 0.33);
      }
      egg(0, -1, 2, 3, '#fff89c');
    },
    s * tilt,
  );
}
function bud(x, y, s, a) {
  place(x, y, s, a, () => {
    egg(0, -4, 7, 10, grad(-7, -8, 7, 3, '#ffc28d', '#e7372a', '#982530'), 0, '#793126', 0.84);
    draw('M-9 -4Q-2 4 0 -4Q3 4 9 -5L5 5L-2 9Z', '#863125', '#d88636', 0.87);
    ink('M-5 -8Q-4 -13 0 -12', '#ffe6a5', 1.2);
  });
}
function spray(x, y, u, v, w, k, white = false) {
  let dx = u - x,
    dy = v - y;
  const d = hypot(dx, dy),
    a = Math.atan2(dy, dx);
  place(x, y, 1, a, () => {
    const branch = [
      [0, 0, w],
      [d * 0.24, R(-9, 8), w * 0.74],
      [d * 0.56, R(-9, 7), w * 0.51],
      [d * 0.76, R(-9, 6), w * 0.25],
      [d, 0, 0.75],
    ];
    bough(branch, false);
    let side = choice([-1, 1]);
    for (let i = 0; i < k; i++) {
      const t = ((i + R(0.16, 0.94)) * 4) / k;
      let [m, n] = point(branch, t),
        len = R(9, 26);
      side *= -1;
      const l = m + R(-3, 13),
        r = n + side * len;
      line(m, n, l, r, '#672925', 2.34);
      line(m - 1, n, l - 1, r, '#dba659', 0.78);
      if (i > k * 0.78 || R() < 0.19) bud(l, r, R(0.69, 1.31), side * 1.16);
      else {
        const size = R(0.66, 1.18) * (1 - t * 0.095),
          rot = R(0, 6.28),
          pose = R(0.67, 1);
        place(l, r, 1, -a, () => place(0, 0, 1.45, 0, () => bloom(0, 0, size, rot, pose, white), 1));
      }
      if (R() < 0.43) bud(m, n, R(0.68, 1.18), R(-1, 2));
    }
    bud(d, 0, 0.83, 1.58);
  });
}
function plums() {
  place(
    393,
    0,
    0.669,
    0,
    () => {
      bough(
        [
          [1213, 75, 36],
          [1126, 125, 28],
          [1091, 189, 23],
          [1016, 224, 15],
          [997, 300, 10],
          [942, 344, 7],
          [920, 416, 3],
          [854, 455, 1],
        ],
        false,
      );
      bough(
        [
          [1136, 118, 19],
          [1047, 116, 16],
          [999, 74, 12],
          [924, 88, 10],
          [874, 65, 8],
          [812, 56, 6],
          [695, 81, 1],
        ],
        false,
      );
      for (let p of [
        [1075, 196, 900, 151, 6, 6],
        [1015, 227, 849, 293, 6, 6],
        [1079, 192, 1015, 44, 4, 5, true],
        [1165, 108, 1091, 343, 7, 9],
        [1109, 285, 1000, 310, 4, 3],
        [1117, 270, 1007, 452, 6, 7],
        [988, 308, 837, 395, 4, 6, true],
        [952, 356, 848, 464, 5, 6],
        [1098, 145, 923, 53, 4, 6],
        [985, 83, 875, -38, 5, 5, true],
        [865, 64, 691, 85, 4, 7],
        [742, 71, 660, 8, 4, 4],
        [1149, 123, 1187, 408, 7, 8],
        [1189, 293, 1085, 477, 4, 6, true],
      ])
        spray(...p);
    },
    1,
  );
  place(
    -34,
    0,
    0.622,
    0,
    () => {
      bough([
        [-60, 2583, 54],
        [19, 2445, 44],
        [39, 2330, 36],
        [123, 2291, 34],
        [141, 2250, 29],
        [235, 2202, 22],
        [292, 2104, 17],
        [371, 2079, 12],
        [416, 2018, 8],
        [512, 2010, 5],
        [578, 1959, 1],
      ]);
      bough([
        [109, 2289, 24],
        [167, 2318, 19],
        [220, 2306, 15],
        [295, 2337, 11],
        [336, 2317, 8],
        [396, 2340, 3],
      ]);
      bough([
        [34, 2346, 28],
        [62, 2241, 20],
        [26, 2170, 17],
        [35, 2091, 11],
        [12, 2035, 8],
      ]);
      for (let p of [
        [53, 2239, 197, 1997, 8, 9],
        [35, 2129, -18, 1869, 8, 9, true],
        [23, 2087, 147, 1855, 5, 6],
        [174, 2240, 167, 2111, 6, 5],
        [217, 2206, 359, 2012, 7, 7, true],
        [291, 2106, 266, 1923, 5, 6],
        [360, 2078, 564, 1958, 7, 8],
        [403, 2039, 404, 1895, 4, 5],
        [199, 2306, 367, 2222, 7, 6],
        [371, 2330, 521, 2306, 5, 6, true],
        [273, 2323, 472, 2386, 5, 8],
        [73, 2322, 241, 2414, 7, 5],
        [30, 2437, 376, 2501, 8, 11],
        [18, 2413, 166, 2271, 6, 5, true],
      ])
        spray(...p);
    },
    1,
  );
  for (let i = 0; i < 16; i++) {
    let x = R() < 0.5 ? R(20, 284) : R(832, 1144),
      y = R(1535, 1881);
    place(x, y, R(0.46, 1.21), R(-0.84, 0.6), () => {
      egg(-2, 5, 12, 3, '#ae613237');
      draw('M-9 0Q-5 -7 0 -5Q9 -7 13 2Q7 5 -9 0', sky(-5, 3, '#ef5038', '#ffb086'), '#c0542e', 0.52);
    });
  }
}
// 下缘的云潮，用长短交错的勾金带出山脚回旋
function scroll() {
  const water =
    'M-38 2390C128 2304 201 2436 346 2425C486 2416 536 2349 664 2421C716 2449 788 2479 867 2448Q1015 2399 1188 2339V2560H-38Z';
  let pool = draw(water, sky(2391, 2560, '#deae60', '#c09b59', '#367b73', '#0b434c'));
  cut(pool, () => {
    for (let i = 0; i < 32; i++) {
      const y = 2390 + i * 5.7;
      place(R(-12, 8), y, 1, 0, () =>
        ink(
          'M-34 17C135 -84 226 74 372 39C499 10 577 -5 710 52Q755 69 853 54C985 33 1078 -4 1213 -24',
          grad(200, 0, 920, 0, ...gold),
          R(0.56, 2.26),
        ),
      );
    }
    for (let k = 0; k < 3; k++)
      place([465, 675, 302][k], [2494, 2464, 2453][k], [0.93, 0.61, 0.57][k], -0.09, () => {
        const d =
          'M-205 56C-56 24 -129 -26 -26 -55C47 -82 100 -23 76 17C55 57 -28 60 -39 17C-47 -13 -14 -34 14 -21C39 -10 25 15 7 11L6 5C19 6 25 -7 11 -12C-14 -23 -38 -3 -27 15C-5 49 44 29 45 1C47 -49 -33 -52 -59 0Q-78 53 -165 72Z';
        draw(d, grad(0, -58, 0, 62, '#fff2b1', '#ca8a39', '#fcdf84'), '#ffd77d', 1.5);
        for (let i = 0; i < 6; i++)
          place(-i * 2, i * 6, 1, 0, () =>
            ink('M-187 50C-57 22 -106 -20 -29 -49C42 -72 77 -19 68 3', '#9d652665', 0.91),
          );
      });
    foil(543, 2486, 319, 109, 1014, 0.98);
  });
  ink(water, grad(85, 2380, 1039, 2510, ...gold), 5.6);
}
// 叠绢色：矿物颗粒、底绢经纬、箔粉、金泥泛光。坐标漂移沿岩脊与水纹收放。
function mineral(ctx) {
  const page = ctx.getImageData(0, 0, W, H),
    pixels = page.data,
    ref = pixels.slice();
  function veil(span, ratio) {
    const cols = Math.ceil(W / span) + 2,
      rows = Math.ceil(H / (span * ratio)) + 2;
    const table = Float32Array.from({ length: cols * rows }, () => R(-1, 1));
    return (x, y) => {
      let a = x / span,
        b = y / (span * ratio),
        u = floor(a),
        v = floor(b),
        p = v * cols + u;
      a -= u;
      b -= v;
      a *= a * (3 - 2 * a);
      b *= b * (3 - 2 * b);
      return (
        (table[p] * (1 - a) + table[p + 1] * a) * (1 - b) +
        (table[p + cols] * (1 - a) + table[p + cols + 1] * a) * b
      );
    };
  }
  const shal = veil(88, 0.62),
    cloud = veil(31, 1),
    fib = veil(5, 0.73),
    pit = veil(2, 0.95),
    ch = veil(12, 1.61);
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const idx = (y * W + x) * 4,
        r = ref[idx],
        b = ref[idx + 2],
        v = ref[idx + 1];
      if (ref[idx + 3] !== 255) throw Error('纸面未铺满');
      const j = shal(x, y),
        f = cloud(x, y),
        a = fib(x, y),
        h = pit(x, y),
        e = ch(x, y);
      const cold = clamp((v - r + 22) * 0.017),
        cliff = clamp((y - 420) * 0.01) * clamp((1486 - y) * 0.009);
      const stone = cold * cliff;
      const z = R(-1, 1),
        z1 = R(-1, 1),
        z2 = R(-1, 1);
      const target =
        idx +
        4 *
          (Math.round((a + h * 0.38 + z * 0.22 + f * 2.5) * stone) +
            Math.round((a * 0.67 + h + e * 1.97) * stone) * W);
      let stain = 0;
      if (target >= 0 && target < ref.length) stain = 0.5 * stone;
      const light = (r + v + b) / 765;
      const cloth = ((y % 3 === 0 ? 1 : -0.3) * 1.34 + (x % 3 === 0 ? 0.95 : -0.47)) * (0.61 + 0.49 * h);
      const grains = z * 5.1 + z1 * 4.4 + z2 * 3.1 + e * 3 + a * 3 + h * 4;
      let u = (1.03 - light * 0.39 + cold * 0.47) * (grains + cloth * 1.24 + j * 5.3 + f * 4);
      const glint = clamp((r - b - 42) / 74) * clamp((v - 84) / 64);
      const leaf = glint * (j * 5 + f * 4 + h * 8) + cold * clamp((f + e + z + z2 - 1.89) * 2) * 54;
      u += leaf;
      const chroma = cold * cliff * 4 + (e * 3 + j * 8 + a * 2) * (0.22 + cold * 0.76);
      const sample = stain ? target : idx;
      pixels[idx] = r - stone * 18 + (ref[sample] - r) * stain + u + chroma;
      pixels[idx + 1] = v + stone * 3 + (ref[sample + 1] - v) * stain + u;
      pixels[idx + 2] = b + stone * 9 + (ref[sample + 2] - b) * stain + u - chroma;
    }
  }
  ctx.putImageData(page, 0, 0);
}
// 金泥轻提，看得见实笔也看得见绢面
function leaf() {
  const d =
    'M-53 51C34 32 57 64 120 25S186 -28 221 -7C257 17 241 48 213 49C194 49 181 36 189 24S211 17 211 27C206 22 197 23 197 31S214 40 222 33C240 18 205 -8 181 8C158 23 153 38 109 50C151 47 183 65 255 45C311 30 315 56 392 34C369 52 317 42 283 59C162 109 96 34 -53 71Z';
  for (let [x, y, w, a, alpha] of [
    [-16, 1811, 0.96, 0.2, 0.93],
    [1181, 1842, -0.78, -0.19, 0.91],
    [1178, 1529, -0.56, 0.15, 0.91],
    [-14, 862, 0.74, -0.19, 0.81],
    [1176, 928, -0.72, 0.38, 0.76],
  ]) {
    place(
      x,
      y,
      w,
      a,
      () =>
        fade(alpha, () => {
          draw(
            d,
            grad(-5, 44, 321, 0, '#c58b33', '#fff9d2', '#e4ae49', '#fff4b5', '#dd9d3d'),
            '#c18938',
            1.28,
          );
          for (let i = 0; i < 4; i++) {
            place(-6 * i, -8 * i, 1 - 0.021 * i, 0, () => {
              ink(
                'M-67 49C34 32 57 64 120 25S186 -28 221 -7C270 24 283 66 423 34',
                grad(4, 0, 409, 0, ...gold),
                i === 0 ? 3 : 1.69,
              );
              ink('M-36 94C161 51 186 117 340 67C399 48 493 76 610 35', grad(0, 0, 604, 0, ...gold), 1.36);
            });
          }
          foil(81, 44, 165, 76, 154, 0.87);
        }),
      abs(w) * 0.87,
    );
  }
  for (let [x, y, s] of [
    [10, 942, 1],
    [1187, 975, -0.93],
    [-10, 1485, 0.77],
    [1176, 1441, -1.2],
  ]) {
    place(x, y, s, 0, () => {
      const shell =
        'M-67 18Q-18 -1 23 5C59 9 85 24 144 3C236 -32 228 4 314 -2C412 -10 416 -28 549 -6C446 -16 422 -2 368 6C305 17 262 -4 205 3C111 15 141 39 -21 28Z';
      draw(shell, grad(0, 0, 549, 0, '#fff9d2aa', '#fea938a7', '#eab14d80', '#fff7d700'));
      for (let i = 0; i < 3; i++)
        place(0, -i * 8, 1, 0, () =>
          ink(
            'M-67 18Q-18 -1 23 5C59 9 85 24 144 3C236 -32 228 4 314 -2C412 -10 416 -28 549 -6',
            grad(0, 0, 549, 0, '#f0ce7a', '#fff3b4', '#dda449', '#fcdb9a00'),
            2 - i * 0.5,
          ),
        );
    });
  }
}
// 岸上留出脚底净区。只在右岸淡扫映梅，左侧积些重金。
function light() {
  wash(579, 1711, 667, 180, '#fffadc5c');
  wash(1168, 1846, 268, 420, '#dc81382c');
  wash(0, 1646, 236, 472, '#dd8a321a');
  const shadow = grad(798, 1681, 1261, 1923, '#ae5c3310', '#b3573634');
  draw(
    'M1194 1891Q1163 1837 1096 1801Q1054 1774 1039 1739Q979 1714 951 1734Q920 1715 892 1718Q910 1713 951 1727Q980 1707 1031 1728Q940 1679 914 1637Q971 1690 1045 1729L1105 1790Q1115 1779 1111 1732L1063 1681Q1121 1729 1132 1798Q1147 1812 1194 1836Z',
    shadow,
  );
  for (let [x, y, w] of [
    [937, 1657, 14],
    [987, 1694, 15],
    [1123, 1742, 14],
    [1082, 1703, 8],
    [1110, 1792, 24],
    [1028, 1724, 14],
    [959, 1730, 9],
    [1071, 1784, 12],
  ]) {
    for (let j = 0; j < 5; j++) {
      const a = (2 * PI * j) / 5;
      egg(x + cos(a) * w, y + sin(a) * w * 0.76, w * 0.92, w * 0.86, '#b36f3119', a);
    }
  }
  foil(54, 115, 233, 194, 390, 0.63);
  foil(47, 1599, 208, 205, 447, 0.97);
  foil(1098, 2257, 129, 231, 320, 0.84);
  foil(1019, 239, 149, 210, 390, 0.68);
}
dawn();
landscape();
shore();
pair();
leaf();
scroll();
light();
pines();
plums();
const out = path.resolve(process.argv[2] || __dirname);
fs.mkdirSync(out, { recursive: true });
const final = createCanvas(W, H),
  ctx = final.getContext('2d');
ctx.imageSmoothingQuality = 'high';
ctx.drawImage(paper, 0, 0, W, H);
mineral(ctx);
fs.writeFileSync(path.join(out, 'scene.webp'), final.toBuffer('image/webp', 96));
