// 晴窗候信 · 1170 × 2532. No external artwork or fonts.
"use strict";
const { createCanvas, Path2D } = require("@napi-rs/canvas");
const { writeFileSync } = require("node:fs");
const { join } = require("node:path");
const { sin, cos, PI, abs, sqrt } = Math;
const W = 1170,
  H = 2532,
  S = process.argv.includes("--proof") ? 1 : 2;
const art = createCanvas(W * S, H * S),
  c = art.getContext("2d");
c.scale(S, S);
c.lineCap = "round";
c.lineJoin = "round";
let seed = 5117;
function r(a = 0, b = 1) {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
  return a + ((b - a) * seed) / 4294967296;
}
const choose = (a) => a[Math.floor(r(0, a.length))];
const col = (s) => (typeof s === "string" ? "#" + s : s);
function grad(g, cs) {
  cs.forEach((x, i) => g.addColorStop(i / (cs.length - 1), col(x)));
  return g;
}
const linear = (x, y, u, v, ...cs) => grad(c.createLinearGradient(x, y, u, v), cs);
const h = (x, u, ...cs) => linear(x, 0, u, 0, ...cs);
const v = (y, z, ...cs) => linear(0, y, 0, z, ...cs);
const rad = (x, y, w, ...cs) => grad(c.createRadialGradient(x, y, 0, x, y, w), cs);
function mark(d, fill, edge, w = 1) {
  const p = typeof d === "string" ? new Path2D(d) : d;
  if (fill) {
    c.fillStyle = col(fill);
    c.fill(p);
  }
  if (edge) {
    c.strokeStyle = col(edge);
    c.lineWidth = w;
    c.stroke(p);
  }
  return p;
}
const L = (d, s, w) => mark(d, null, s, w);
function line(x, y, u, v, s, w) {
  const p = new Path2D();
  p.moveTo(x, y);
  p.lineTo(u, v);
  L(p, s, w);
}
function rect(x, y, w, h, s) {
  c.fillStyle = col(s);
  c.fillRect(x, y, w, h);
}
function oval(x, y, w, h, s, angle = 0, edge, t) {
  const p = new Path2D();
  p.ellipse(x, y, w, h, angle, 0, PI * 2);
  return mark(p, s, edge, t);
}
function at(x, y, s, a, f, sy = s) {
  c.save();
  c.translate(x, y);
  c.rotate(a);
  c.scale(s, sy);
  f();
  c.restore();
}
function clip(d, f) {
  c.save();
  c.clip(typeof d === "string" ? new Path2D(d) : d);
  f();
  c.restore();
}
function halo(x, y, w, h, t, a = 0) {
  at(
    x,
    y,
    w,
    a,
    () =>
      rect(
        -1,
        -1,
        2,
        2,
        rad(
          0,
          0,
          1,
          t,
          t.slice(0, 6) +
            Math.round(parseInt(t.slice(6) || "ff", 16) * 0.45)
              .toString(16)
              .padStart(2, "0"),
          t.slice(0, 6) + "00",
        ),
      ),
    h,
  );
}
function shade(x, y, w, h, t = "71302d", a = 0) {
  halo(x, y, w, h, t + "70", a);
  halo(x, y, w * 0.72, h * 0.65, t + "80", a);
}
function specks(x, y, w, h, n, palette, min = 0.36, max = 2) {
  for (let i = 0; i < n; i++) {
    const dx = r(-1, 1),
      k = r(min, max);
    oval(x + dx * w, y + r(-1, 1) * h * sqrt(1 - dx * dx), k, k * r(0.35, 1.4), choose(palette), r(-1, 1));
  }
}
function glint(x, y, k) {
  halo(x, y, k * 3, k * 3, "fff7bba0");
  at(x, y, k, 0.2, () =>
    mark("M0 -1.5 Q.065 -.09 .95 0 Q.06 .08 0 1.5 Q-.07 .07 -.9 0 Q-.08 -.08 0 -1.5", "fffddd"),
  );
}
function leaf(x, y, w, t, angle, pal) {
  at(x, y, w / 100, angle, () => {
    const bend = r(-15, 16);
    const d =
      "M0 0 Q25 " +
      -t * 1.8 +
      " 69 " +
      (-t * 0.76 + bend * 0.63) +
      " Q93 " +
      (bend - 0.45 * t) +
      " 104 " +
      bend +
      " Q63 " +
      (1.28 * t + bend) +
      " 48 " +
      t * 0.8 +
      " Q16 " +
      t * 0.9 +
      " 0 0";
    mark(d, linear(0, -t, 22, t, pal[0], pal[1], pal[2]), pal[2], 0.9);
    mark("M0 0 Q38 -4 98 " + bend + " Q43 " + (bend + t * 1.14) + " 0 0", pal[2] + "55");
    L("M-9 2 Q45 -5 87 " + bend, pal[0] + "a0", 1.4);
    L(
      "M34 0 Q44 " + -t * 0.47 + " 58 " + -t * 0.66 + " M25 1 Q35 " + t * 0.26 + " 47 " + t * 0.5,
      pal[0] + "73",
      0.9,
    );
  });
}
const jade = ["cfda85", "528477", "2b5256"],
  winter = ["c4ddd3", "84b5aa", "527e80"];
function petal(x, y, k, a, pink) {
  at(
    x,
    y,
    k,
    a,
    () => {
      const d = "M0 1 C-9 -1 -16 -11 -12 -20 Q-10 -26 -4 -25 Q0 -22 3 -26 C13 -27 16 -14 11 -8 Q7 -1 0 1";
      mark(
        d,
        pink
          ? v(-26, 2, "fff2cf", "ffa48b", "f16a65", "c83b4f")
          : v(-26, 2, "fffdf2", "fff3da", "ffc1a5", "e5756c"),
        "bc514e8f",
        0.88,
      );
      L("M-10 -10 Q-16 -25 -5 -24 L-1 -23 M4 -25 Q9 -26 11 -20", "fffdddbe", 1.35);
      L("M-1 -3 Q-5 -7 -6 -13 M2 -1 Q7 -8 6 -15 M1 -3 L1 -11", "bf37455a", 0.75);
      mark("M3 -24 Q8 -23 9 -18 Q7 -19 3 -24", "fff4da91");
    },
    k * r(0.78, 1.12),
  );
}
function plum(x, y, k, pink = true, side = 1) {
  at(
    x,
    y,
    k,
    r(-1, 1),
    () => {
      oval(0, 2, 19, 18, "973136a4");
      for (let i = 0; i < 5; i++) petal(0, 0, r(0.85, 1.16), i * 1.257 + r(-0.16, 0.16), pink);
      oval(0, 0, 9, 9, rad(-1, -1, 10, "9c3945", "d85a45", "f05a5300"));
      for (let j = 0; j < 19; j++) {
        let a = j * 2.399,
          w = r(6, 15);
        line(cos(a) * 3, sin(a) * 3, cos(a) * w, sin(a) * w, "ffdfa6", 0.7);
        oval(cos(a) * w, sin(a) * w, 1.12, 1.55, "ffed99", a, "e88a36", 0.4);
      }
      oval(0, 0, 2.5, 2.1, "ffe9a2");
    },
    k * side,
  );
}
function bud(x, y, k, a) {
  at(x, y, k, a, () => {
    oval(0, -7, 8, 11, rad(-3, -12, 16, "ffcfad", "f1656e", "973848"));
    mark("M0 4 Q-8 2 -10 -9 L-3 -2 L1 -7 L4 -3 L9 -8 Q7 1 0 4", "88403d");
    L("M-6 -10 Q-7 -16 -2 -16", "ffefd9", 1.6);
  });
}
function branch(d, k) {
  L(d, "644043", k);
  L(d, "a85b49", k * 0.63);
  c.save();
  c.translate(-k * 0.15, -k * 0.26);
  L(d, "d89063", k * 0.22);
  c.restore();
}
function bamboo() {
  // Side grove, bamboo leaves stroke in tapering groups.
  for (const [x, lean] of [
    [67, 0.16],
    [100, 0.28],
    [187, -0.06],
    [113, -0.13],
  ]) {
    at(x, 568, 1, lean, () => {
      rect(-11, 0, 22, 950, h(-12, 12, "548279", "98b392", "c9ce8f", "799a7d"));
      for (let y = 60; y < 920; y += 148) {
        oval(0, y, 13, 4, "517c74");
        oval(0, y - 3, 12, 2, "e9e0ab");
      }
    });
  }
  for (const [x, y, s, a] of [
    [61, 804, 0.78, -0.37],
    [46, 885, 0.96, 0.05],
    [129, 992, 0.84, 0.05],
    [87, 1123, 0.91, -0.54],
    [40, 1212, 0.72, -0.22],
    [1107, 889, 0.68, 3.42],
  ]) {
    at(
      x,
      y,
      s,
      a,
      () => {
        L("M-36 -14 Q80 56 223 -5 M53 14 Q100 -6 119 -54 M126 17 Q164 21 202 74", "608570", 3);
        for (const [u, b] of [
          [28, 5],
          [69, 1],
          [111, 10],
          [116, -47],
          [166, 2],
          [188, 58],
          [218, -4],
        ]) {
          for (let i = 0; i < 4; i++)
            leaf(
              u,
              b,
              r(57, 120),
              r(5, 12),
              -0.79 + i * 0.65 + r(-0.22, 0.22),
              choose([winter, jade, ["e2dd91", "9cbb86", "61856f"]]),
            );
        }
        mark("M-10 -5 Q25 -7 41 1 Q58 -8 73 1 Q90 -6 104 4 L159 6 Q75 26 -10 -5", "f7f7e5");
      },
      s * (x > 1000 ? -1 : 1),
    );
  }
}
function ridge(x, y, w, ht, colors) {
  let d = "M" + x + " " + y;
  const p = [];
  for (let i = 0; i <= 104; i++) {
    const t = i / 104;
    let a = x + t * w,
      b = y - ht * sin(t * PI) * (0.83 + 0.1 * sin(t * 13) + 0.04 * cos(t * 47) + r(-0.032, 0.032));
    d += " L" + a + " " + b;
    p.push([a, b]);
  }
  const shape = mark(d + " V1350 H" + x + "Z", v(y - ht, y + 32, ...colors));
  clip(shape, () => {
    for (let [a, b] of p) {
      const t = r(25, 115);
      mark(
        "M" + a + " " + b + " l" + -t * 0.48 + " " + t + " l" + t * 0.33 + " " + -t * 0.83 + "Z",
        choose(["f5faeb48", "4b9fa120", "d7fff555"]),
      );
    }
  });
}
function roof(x, y, w, e, bright) {
  // Snow-capped grey tiles, exposed half-round eaves, undulating ridge.
  at(
    x,
    y,
    w / 200,
    0,
    () => {
      const crest = "M-91 -46 Q-37 -35 0 -38 Q65 -34 91 -47";
      mark(
        "M-99 -11 Q-48 4 0 0 Q66 4 100 -11 L88 0 Q40 16 -91 1Z",
        v(-11, 8, "496177", "815b50", "bb825f"),
      );
      for (let i = -88; i < 94; i += 11) {
        const u = -0.001 * i * i;
        rect(i, u, 4, 9, "68434a");
        rect(i + 1, u + 2, 2, 6, "dd936f");
      }
      mark(
        crest + " Q95 -18 113 -15 Q71 5 0 -1 Q-81 4 -113 -16 Q-94 -18 -91 -46",
        v(-38, 0, "405973", "8795a1", "456174"),
        "586874",
        1.6,
      );
      for (let i = -103; i < 106; i += 6) {
        const u = -0.0011 * i * i;
        L("M" + i + " " + (u - 2) + " l" + -i * 0.15 + " -32", "bbd0d0", 1.45);
        oval(i, u - 2, 3.4, 2.8, "405474", 0, "a9babb", 0.8);
      }
      mark(
        crest +
          " Q102 -23 111 -19 Q59 -7 35 -10 Q21 -5 8 -8 Q-5 -3 -37 -10 Q-40 -7 -57 -11 Q-78 -11 -108 -20 Q-84 -36 -91 -46",
        v(-48, -7, "fef6de", "fffeef", "e1eee7", "aecfda"),
      );
      L(crest, "77859a", 8);
      c.translate(0, -4);
      L(crest, "fff9e6", 6);
      for (const a of [-91, 91]) {
        line(a, -39, a + Math.sign(a) * 3, -56, "576580", 4);
        oval(a, -57, 5, 4, "fffbea");
      }
      specks(0, -24, 91, 13, 48, ["d0e1e7", "f8f6e8"], 0.7, 2.6);
      if (bright) L("M-94 -19 Q-69 -14 -19 -11", "fffbd8", 3);
    },
    (w / 200) * e,
  );
}
function house(x, y, w, k, lit) {
  at(x, y, w / 200, 0, () => {
    rect(-83, -2, 166, k, v(0, k, "916c65", "efd5b4", "f4d8b5", "dfc7b2"));
    for (const i of [-78, -31, 27, 69]) rect(i, 0, 5, k, "ad6851");
    for (const i of [-73, -23, 32]) {
      rect(i + 4, 16, 32, 37, "694e51");
      for (let n = 0; n < 4; n++) rect(i + 7 + 7 * n, 20, 4, 29, lit ? "ffb366" : "abbfc4");
      rect(i + 4, 29, 33, 3, "79555a");
      rect(i + 4, 49, 33, 3, "ae7057");
    }
    rect(-85, 55, 170, 6, "965c4b");
    roof(0, 0, 205, 1, lit);
    if (lit)
      for (const i of [-73, 70]) {
        line(i, 6, i, 42, "a8513d", 1.5);
        oval(i, 25, 7, 10, rad(i - 3, 21, 14, "ffdb85", "f47945", "b33b39"));
        line(i - 3, 34, i + 3, 34, "f5c471", 3);
      }
  });
}
function landscape() {
  rect(0, 440, W, 1010, v(515, 1132, "65c8db", "a8e2e4", "fff0ce", "fbe3cc", "bad5d4"));
  halo(311, 707, 505, 465, "fff9d6f9");
  for (let j = 0; j < 28; j++) {
    let x = r(150, 948),
      y = r(527, 805),
      u = r(38, 217);
    at(x, y, u / 180, r(-0.1, 0.04), () =>
      mark(
        "M-15 4 Q48 1 63 -5 Q84 -14 107 -9 Q127 -19 163 -5 L234 -3 Q130 2 71 1Z",
        choose(["fff7dc95", "fffce3af", "fffdf347"]),
      ),
    );
  }
  ridge(-63, 912, 728, 195, ["8fc7cb", "f4ead4"]);
  ridge(350, 876, 835, 213, ["82bdc8", "f6e1cc"]);
  ridge(-162, 955, 671, 197, ["80bcc1", "b8d6cd", "fce4c6"]);
  ridge(470, 955, 558, 155, ["5c9eac", "d5dace"]);
  for (let i = 0; i < 138; i++) {
    const x = r(40, 1100),
      y = 844 + 31 * sin(x * 0.014) + r(-15, 26);
    oval(x, y, r(8, 29), r(16, 58), choose(["82b9b9", "a4c9bc", "bad3c2", "81aeb1"]));
    oval(x - 3, y - 24, 12, 8, "fff4d4aa");
  }
  halo(535, 831, 826, 125, "fff5e8ae");
  // Snow beyond the water, light-house and bridge on the left bank.
  rect(50, 933, 1060, 590, v(940, 1349, "a6c9c7", "8ab7ba", "d2e0d3", "7cb4b0"));
  for (let i = 0; i < 560; i++) {
    const x = r(60, 1110),
      y = r(963, 1372);
    line(
      x,
      y,
      x + r(4, 67),
      y + r(-1, 1),
      choose(["fff4ce82", "f7fff785", "719ba64f", "f2fff080"]),
      r(0.3, 3.6),
    );
  }
  for (let x = 89; x < 1030; x += 99) house(x, r(832, 871), r(141, 171), 139, r() > 0.6);
  L("M87 931 Q281 946 501 938 Q754 929 1089 950", "92ada7", 27);
  L("M87 931 Q281 946 501 938 Q754 929 1089 950", "ffffe6", 16);
  // Small lanterns at the riverside eaves.
  for (let [x, y, k] of [
    [541, 897, 0.65],
    [751, 886, 0.87],
    [819, 899, 0.91],
  ]) {
    at(x, y, k, 0, () => {
      line(0, -3, 0, 31, "84453a", 2);
      oval(0, 12, 8, 11, rad(-3, 7, 16, "ffe492", "ee7e40", "c6462b"));
      line(-5, 3, 5, 3, "774431", 2);
      line(-4, 22, 4, 22, "be7d3b", 3);
    });
  }
  for (let i = 3; i >= 0; i--) {
    let s = 1 - i * 0.135,
      y = 895 - i * 49;
    c.save();
    c.translate(127, 10);
    rect(
      317 - s * 54,
      y - 10,
      108 * s,
      69,
      h(317 - 55 * s, 317 + 55 * s, "994a34", "d47d45", "93382c", "7c3933"),
    );
    for (let a = -4; a < 5; a++) {
      rect(314 + a * 11 * s, y + 2, 7 * s, 33, v(y - 1, y + 35, "be583d", "ffd594", "ffdb94", "df9545"));
      rect(314 + a * 11 * s, y + 18, 7 * s, 2, "a34833");
    }
    rect(317 - s * 58, y + 6, 116 * s, 5, "aa513e");
    rect(317 - s * 58, y + 29, 116 * s, 4, "bb5735");
    if (i === 3) {
      line(317, y - 79, 317, y - 25, "895949", 3);
      for (let t = 0; t < 4; t++) oval(317, y - 54 - 5 * t, 5 - t, 3, "eaa055");
    }
    roof(317, y, 163 * s, i === 3 ? 1.79 : 0.79, true);
    if (i === 3) line(317, y - 57, 317, y - 37, "9c4728", 3.2);
    for (let dir of [-1, 1]) {
      const x = 317 + dir * 78 * s;
      line(x, y - 6, x, y + 14, "885344", 1.1);
      oval(x, y + 10, 3.6, 5.1, "f87843", 0, "e6552d", 0.7);
      oval(x - 1, y + 8, 1.2, 2.2, "ffcd75");
    }
    c.restore();
  }
  c.save();
  c.translate(127, 10);
  mark("M301 865L317 849L333 865L317 881Z", "f8b354", "b05d3a", 3);
  halo(317, 867, 35, 41, "ffda6180");
  c.restore();
  for (const d of [
    [147, 894, 147],
    [261, 948, 255],
    [465, 928, 178],
    [1048, 903, 239],
    [880, 943, 231],
  ])
    house(...d, 95, true);
  rect(571, 917, 229, 30, v(918, 947, "c7aa97", "edd9bb", "ffe6bd"));
  for (let j = 0; j < 19; j++) {
    let x = 568 + j * 18;
    rect(x, 918, 5, 23, "865148");
    rect(x - 1, 916, 7, 4, "fbecd6");
  }
  line(565, 924, 907, 924, "ab5846", 3.4);
  line(565, 922, 907, 922, "fff9dc", 2);
  L("M374 946 Q431 960 580 937 M580 944 H974", "879498", 7);
  L("M400 946 Q435 953 561 937 M583 938 H974", "fffee7", 6);
  mark("M712 1001 L1164 989 L1174 1069 L724 1042Z", "798b9d");
  for (let i = 0; i < 20; i++) line(716 + i * 23, 1014, 723 + i * 23, 1040, "afb5ad", 1.4);
  L("M711 1007 Q838 1013 1090 987", "f4f4e9", 15);
  for (let j = 0; j < 198; j++) {
    const x = 78 + ((j * 53) % 512);
    const y = 1008 + j * 0.69;
    line(x, y, x + (sin(j * 47) + 1.32) * 11, y, "77918c32", 2.1);
  }
  for (let i = 0; i < 156; i++) {
    let x = r(726, 1125),
      y = 1042 + (x - 724) * 0.065 + r(0, 84);
    line(x, y, x + r(13, 39), y, choose(["92646551", "d7865039", "fff7bd6b", "9091965c"]), r(0.8, 4.4));
  }
  mark("M0 962 L549 962 L575 981 Q565 1006 457 1007 L126 1030 H0Z", "779aa1");
  rect(185, 960, 159, 50, "8098a1");
  for (let i = 0; i < 37; i++) line(169 + i * 10, 979, 169 + i * 10, 1003, "52677f37", 1.6);
  L("M43 968 Q202 978 521 964 Q566 966 548 976 L101 1007", "ffffec", 15);
  for (let j = 0; j < 5; j++) line(82, 978 + j * 9, 492 - j * 6, 976 + j * 8, "535e773e", 2);
  // Arched crossing with blue reflected shadow beneath.
  halo(383, 1136, 264, 37, "426d8294");
  mark("M116 1087 Q299 991 453 1072 L465 1102 Q420 1104 401 1097 Q342 1014 262 1101 L120 1117Z", "62788b");
  L("M93 1092 Q255 988 459 1070", "f4e4c5", 11);
  for (let x = 137; x < 449; x += 28)
    line(x, 1039 + 0.0011 * (x - 304) ** 2, x, 1015 + 0.0011 * (x - 304) ** 2, "8d5d51", 4);
  oval(457, 1104, 61, 6, "ffefdb");
  line(401, 1101, 466, 1103, "8c8b91", 4);
  L("M140 1046 Q293 986 452 1041", "b66f56", 6);
  L("M140 1042 Q293 982 452 1037", "faf3db", 5);
  rect(0, 630, W, 780, v(630, 1410, "ffefbc10", "f4fbeb27", "ffe6ca68", "fff6dba0"));
  halo(246, 780, 308, 332, "fff5c936");
  bamboo();
}

// A low twisting bough and the two nearby snowy roof planes.
function plumTree() {
  house(1094, 1189, 378, 155, true);
  roof(1113, 1302, 441, 1.19, true);
  halo(928, 1219, 510, 361, "fff3db7f");
  c.save();
  c.translate(25, 5);
  c.scale(0.993, 0.946);
  const bark = mark(
    "M1178 1161 Q1079 1124 1031 1011 C985 901 1006 859 937 829 L864 789 Q838 766 817 748 C784 716 749 722 705 709 C760 708 786 697 835 731 Q879 750 882 766 L958 789 Q996 795 1012 847 C1054 925 1050 983 1178 1018Z",
    linear(968, 968, 1074, 908, "603e47", "724049", "9e5944", "d28952", "ffbd72"),
    "563747",
    3.6,
  );
  clip(bark, () => {
    for (let i = 0; i < 87; i++) {
      const x = r(800, 1100),
        y = 743 + Math.max(0, x - 899) * 1.2 + r(-89, 74);
      at(x, y, r(0.4, 1.6), x > 974 ? 1.13 : 0.4, () =>
        mark(
          "M-40 -6 Q1 4 97 -3 Q33 6 11 4 Q7 12 -40 -6",
          choose(["3e2e4387", "572637a2", "efa15490", "d8925589"]),
        ),
      );
    }
    specks(960, 846, 245, 200, 560, ["4e2940", "f5b2619d", "c89745"], 0.6, 3.2);
  });
  const stems = [
    ["M1035 914 Q1003 801 1035 749 L1093 654", 15],
    ["M1032 776 Q982 726 990 687 Q987 651 1016 605", 6],
    ["M977 818 Q947 774 938 732 Q939 694 899 678 L870 655 Q878 633 861 602", 11],
    ["M916 689 Q873 681 833 627 L784 608 Q770 592 729 582", 4],
    ["M830 627 Q818 631 773 624 L699 593", 2.6],
    ["M865 774 Q821 692 801 665 Q795 648 756 655 L716 635", 4],
    ["M762 716 Q693 685 648 702 Q614 695 594 667", 7],
    ["M708 703 Q656 676 655 645 L658 623 Q628 614 611 597", 4],
    ["M669 686 Q628 658 620 621 L567 597", 3.6],
    ["M714 702 Q664 713 636 734 L590 749 L553 739", 4],
    ["M640 731 Q623 761 593 767 L556 787", 2.4],
    ["M930 820 C903 817 874 835 850 811 Q824 789 784 788 L739 765", 6],
    ["M865 813 L831 775 L792 761", 3],
    ["M1058 996 Q1004 963 1004 918 L955 895 L938 869", 5.5],
  ];
  for (let [d, w] of stems) branch(d, w);
  for (let [x, y, k] of [
    [1041, 982, 11],
    [1027, 969, 7],
    [841, 762, 12],
    [1002, 859, 8],
    [810, 738, 6],
    [941, 814, 11],
    [921, 811, 6],
    [959, 832, 8],
  ]) {
    oval(x, y, k * 1.3, k, "5e4d47");
    specks(x, y, k * 1.1, k * 0.72, 34, ["6e8364", "acb587", "a88147", "e2ac6b"], 1.1, 3.1);
  }
  // Slumped snow on branches with sky-blue reflected edges.
  for (const [x, y, w, a] of [
    [683, 699, 125, 0.117],
    [827, 733, 68, 0.69],
    [869, 768, 123, 0.31],
    [901, 672, 54, 0.52],
    [986, 803, 68, 1.11],
    [605, 744, 55, -0.28],
    [754, 766, 76, 0.43],
    [999, 909, 79, 1.1],
  ]) {
    at(x, y, w / 100, a, () => {
      mark(
        "M0 6 Q-6 -2 9 -4 Q14 -16 35 -10 Q51 -22 69 -13 Q75 -8 88 -6 Q106 -3 101 9 Q71 7 64 4 Q57 6 55 14 Q50 18 44 9 L40 6 Q29 12 21 4Z",
        v(-12, 12, "fffdee", "fffbee", "e8eeee", "a4c5d1"),
      );
      L("M8 -4 Q20 -17 35 -10 Q50 -20 66 -13", "fffef7", 3);
    });
  }
  branch(
    "M666 707 Q695 692 752 718 L766 725 M637 742 Q664 718 704 710 Q743 714 763 718 M862 785 Q886 803 914 796 M810 675 L855 718 M838 715 L843 729",
    4.3,
  );
  branch(
    "M652 621 L663 614 M737 708 L701 695 M752 718 L722 725 M881 770 Q829 749 816 733 M937 786 L960 764 M823 627 L828 656 M909 686 Q920 703 924 747 M837 626 Q858 658 844 673 M799 678 Q809 692 844 723 M881 769 Q888 796 880 814 M808 620 L760 624 M930 814 L957 771",
    3.4,
  );
  branch(
    "M837 709 Q839 698 832 669 L859 618 M773 626 L790 624 M888 795 L896 795 L919 817 M828 637 L817 641",
    3,
  );
  for (const [x, y, a] of [
    [555, 788, -2],
    [551, 739, -1.2],
    [586, 744, 0.2],
    [578, 777, 1.7],
    [591, 667, -0.91],
    [620, 621, -0.3],
    [566, 597, -1.29],
    [636, 648, -1.36],
    [705, 596, -0.42],
    [716, 636, -1.51],
    [759, 622, 0.1],
    [853, 605, 0.3],
    [960, 771, 0.8],
    [908, 684, 0.24],
    [743, 766, -1.6],
    [799, 759, -0.69],
    [1015, 824, 0.54],
    [958, 893, -2],
    [822, 787, -0.6],
    [700, 699, 1.4],
    [880, 812, -1.22],
    [910, 823, 2.3],
  ])
    bud(x, y, r(0.6, 1.24), a);
  for (const [x, y, k, b, f] of [
    [736, 716, 0.58],
    [593, 768, 0.5],
    [612, 742, 0.83],
    [647, 710, 1.04],
    [672, 694, 0.69, 1],
    [656, 630, 0.76],
    [654, 653, 0.51],
    [711, 710, 0.7],
    [777, 651, 1.02],
    [802, 671, 0.65, 1],
    [821, 707, 0.96],
    [815, 735, 0.71],
    [845, 724, 1.25],
    [804, 616, 0.83],
    [846, 648, 0.92],
    [866, 656, 0.46, 1],
    [844, 672, 0.57],
    [904, 706, 1.06],
    [955, 743, 1.37, 1],
    [924, 743, 0.74],
    [979, 706, 0.7],
    [912, 793, 0.78],
    [875, 770, 1.24, 1],
    [928, 812, 1.18],
    [788, 788, 0.79],
    [825, 807, 0.64],
    [849, 819, 0.71, 1],
    [982, 851, 0.83],
    [1003, 883, 1.22],
    [999, 930, 0.8],
  ])
    plum(x, y, k, !b, f ?? r(0.61, 1));
  bud(608, 613, 0.51, -0.7);
  bud(798, 627, 0.61, 0.44);
  bud(766, 725, 0.51, 1.59);
  for (const [x, y] of [
    [536, 708],
    [684, 602],
    [671, 745],
    [765, 740],
    [932, 872],
    [976, 975],
    [585, 825],
    [415, 761],
  ])
    petal(x, y, r(0.27, 0.55), r(-2, 3), true);
  c.restore();
  halo(663, 1039, 460, 260, "fff6e88d");
  halo(548, 1198, 590, 437, "fff6e8b9");
}
function timber() {
  at(582, 1010, 1, 0, () => {
    halo(29, 25, 591, 594, "a46654b0");
    for (let [k, t] of [
      [530, "925348"],
      [527, "e49068"],
      [521, "f6bb88"],
      [515, "9c4943"],
      [502, "b5634e"],
      [497, "ffd297"],
      [494, "783c38"],
      [491, "b1654f"],
      [481, "8c4b48"],
    ]) {
      oval(0, 0, k, k, linear(-265, -459, 248, 451, t, "9b5245", t, "ffe4a2", "bd694e"));
    }
    for (let i = 0; i < 164; i++) {
      const p = new Path2D(),
        k = r(480, 528),
        a = r(-PI, PI);
      p.arc(0, 0, k, a, a + r(0.12, 1.5));
      L(p, choose(["81353369", "76343663", "ffd68b81", "ffddb345"]), r(0.4, 2.7));
    }
    oval(0, 0, 481, 481, "714046");
    const hole = oval(0, 0, 475, 475, "fff3db");
    clip(hole, () => {
      c.translate(-582, -1010);
      landscape();
      plumTree();
      const rim = rad(
        599,
        1025,
        518,
        "5b333a00",
        "5b333a00",
        "5b333a00",
        "5b333a00",
        "5b333a00",
        "5b333a00",
        "7e454a10",
        "4731478d",
      );
      rect(0, 500, W, 930, rim);
      // At the reveals the brass-and-wood lattice fades into reflected light.
      for (let side of [1, -1])
        at(
          582,
          1010,
          side,
          0,
          () => {
            for (const p of [
              "M-457 -310 V328 M-443 -284 V333 M-404 -274 V316",
              "M-480 -99 H-404 L-360 -142 L-302 -202 L-390 -279 M-481 -113 H-405 L-320 -202 L-400 -267 M-471 134 H-405 L-365 174 L-318 221 L-411 317 M-464 120 H-402 L-300 221 L-401 322",
              "M-404 -100 V-192 H-310 M-404 119 V207 H-317 M-405 -218 H-378 V-191 M-404 207 H-378 V234 H-404",
            ]) {
              L(p, "7e3f39", 10);
              L(p, "b6634a", 7);
              c.save();
              c.translate(-2, -2);
              L(p, "ffc57e", 2);
              c.restore();
            }
            for (let u of [-191, 207]) {
              at(-404, u, 0.74, 0.785, () => {
                rect(-16, -16, 32, 32, "994739");
                rect(-12, -12, 24, 24, "eea35f");
                rect(-9, -9, 18, 18, "a74b3b");
                oval(0, 0, 6, 6, rad(-3, -4, 9, "fff5b6", "ffc76a", "b96339"));
              });
            }
          },
          1,
        );
      halo(271, 836, 435, 446, "fff1a51f");
    });
    for (let t of [-1, 1])
      at(
        0,
        0,
        t,
        0,
        () => {
          for (let i = -8; i <= 8; i++)
            at(0, 0, 1, i * 0.094, () =>
              mark(
                "M505 0 Q518 -1 509 -18 Q497 -26 509 -30 Q502 -26 512 -20 Q520 -14 514 -6 L512 -2 L513 0 L512 2 L514 6 Q520 14 512 20 Q502 26 509 30 Q497 26 509 18 Q518 1 505 0",
                "f4ca83a3",
              ),
            );
        },
        1,
      );
  });
}
function slant(x, y, w, len, alpha, a = 0.73) {
  at(x, y, 1, a, () => rect(0, -w / 2, len, w, v(-w / 2, w / 2, "fff5ae00", "fff7c1" + alpha, "fff5ae00")));
}
function wall() {
  rect(0, 0, W, 1660, linear(0, 0, 810, 1518, "eaa984", "f9d29d", "f2bb91", "bd6957"));
  halo(488, 318, 963, 826, "fff2d5ff");
  halo(634, 219, 680, 454, "fff5dbf5");
  halo(114, 668, 417, 530, "fff3bbaf");
  // Lime wash and flecks. Plane of winter light broken by the upper lattice.
  for (let i = 0; i < 2100; i++) {
    const x = r(0, W),
      y = r(0, 1144),
      w = r(3, 93);
    oval(x, y, w, r(1, 12), choose(["f9c6970e", "fffddd1c", "c76e4b09"]), r(-1, 1));
  }
  for (let [x, y, w, a] of [
    [-95, 122, 297, "b7"],
    [251, -16, 101, "67"],
    [275, -134, 250, "83"],
    [598, -6, 97, "70"],
  ])
    slant(x, y, w, 1450, a);
  mark("M-25 92L-12 386L1011 1299L1147 1139Z", "fffae064");
  mark("M661 -7 H765 L1170 357 V463Z", "fffdde46");
  // Soft bamboo shadows across plaster.
  c.save();
  c.filter = "blur(" + 6 * S + "px)";
  for (let [x, y, a, s] of [
    [1135, 363, 3.34, 1.5],
    [1121, 372, 3.83, 1.4],
    [1172, 586, 3.84, 1.82],
    [40, 446, -0.4, 1.37],
    [27, 662, -0.81, 1.17],
    [2, 707, -0.21, 1.25],
  ]) {
    at(x, y, s, a, () => {
      L("M0 0 Q88 -13 167 37 M31 -3 Q41 -25 82 -32", "ae6e532e", 3);
      for (let [m, n] of [
        [25, 1],
        [60, 4],
        [110, 13],
        [160, 35],
        [79, -32],
      ])
        for (let i = 0; i < 3; i++)
          at(m, n, r(0.6, 1.45), r(-1.1, 1.5), () =>
            mark("M0 0Q48 -23 93 2 Q62 1 34 8 Q15 9 0 0", choose(["90574e25", "bb80562b", "af79664a"])),
          );
    });
  }
  c.restore();
  specks(585, 750, 917, 966, 5500, ["eb975622", "fff4bf9d", "bc7f5c19", "a1564c15"], 0.3, 2.5);
  c.save();
  c.translate(0, 71);
  timber();
  c.restore();
}

// Gilt threads curl at the hem. The two curtains are cut differently.
const gold = (x, u) => h(x, u, "935038", "eca558", "fff1ad", "ffdb77", "b86437", "f8b65a", "a35833");
function bead(x, y, w, green = false) {
  oval(x + 2, y + 4, w * 1.04, w, "6129374c");
  oval(
    x,
    y,
    w,
    w,
    rad(
      x - 0.36 * w,
      y - 0.48 * w,
      w * 1.65,
      ...(green
        ? ["f9ffd5", "8bd8c1", "277567", "22485a", "8dd4a9"]
        : ["fffde7", "ffdc75", "ed8c39", "9f4c31", "efad4e"]),
    ),
    0,
    green ? "715649" : "ac5631",
    1.4,
  );
  oval(x - w * 0.4, y - w * 0.47, w * 0.28, w * 0.19, "fffce4eb", -0.6);
}
function tassel(x, y, k, a) {
  at(x, y, k, a, () => {
    const d = "M-11 -4 C-15 22 -6 63 -25 102 Q0 118 17 103 L14 87 L20 100 L18 78 C26 49 13 13 10 -3Z";
    mark(d, h(-25, 20, "902639", "f15a36", "ff9061", "d43938", "962039", "f47540"), "972b31", 1.5);
    clip(d, () => {
      for (let j = -18; j <= 21; j += 1.7) {
        L(
          "M" + j * 0.54 + " 0 Q" + (14 + j) + " 51 " + (j - 8) + " " + r(102, 127),
          choose(["fa845183", "963137ba", "ffd49387"]),
          1.15,
        );
      }
    });
    L("M-10 9 C-19 46 -1 72 -30 96 M12 4 C16 43 30 59 22 97", "db432e", 1.8);
    rect(-12, -9, 24, 17, gold(-13, 12));
    oval(0, -9, 12, 5, "ffc960");
    oval(0, 8, 14, 4, gold(-11, 17), 0, "bd6740", 1.2);
    line(-11, -3, 11, -3, "a85631", 2.2);
    bead(0, -17, 9, true);
    bead(0, -28, 5);
  });
}
function bell() {
  at(153, 422, 1.045, 0.023, () => {
    // High loop, button knot, two jade beads, petalled bell.
    L("M5 -457 Q0 -371 0 -7", "793031", 5.6);
    L("M4 -457 Q-1 -371 -1 -7", "ff8651", 2.3);
    for (let y of [-214, -204, -116, -74, -14, 34]) bead(0, y, y === -74 ? 13 : 6, y === -74);
    bead(0, -168, 10, true);
    for (let j = 0; j < 4; j++)
      at(0, 1, 1, (j * PI) / 2, () => {
        const p = "M-7 -5 C-36 -24 -24 -42 -9 -30 C-3 -23 -16 -7 -1 -6 Q3 -5 12 5";
        L(p, "862437", 8);
        L(p, "de4832", 5.8);
        L(p, "ff9a50", 1.3);
      });
    line(0, 0, 0, 53, "943538", 4);
    bead(0, 0, 14);
    bead(0, 0, 10, true);
    L("M-5 60 C-16 39 16 39 6 58", gold(-9, 8), 7);
    line(0, 92, 0, 183, "962338", 4);
    tassel(0, 175, 0.84, -0.092);
    const d = "M-38 106 C-24 96 -42 56 0 53 C40 54 25 95 38 106 C22 119 -10 118 -38 106";
    mark(d, gold(-38, 38), "974535", 2.5);
    clip(d, () => {
      rect(-42, 54, 87, 57, v(55, 111, "fff3869b", "fda43717", "a8502e40", "7d302cb2"));
      L("M-34 81 Q0 67 35 81 M-34 84 Q0 70 35 84", "a9552e", 1.4);
      for (let x of [-27, 0, 27])
        at(x, 92, 0.45, x * 0.009, () => {
          for (let j = 0; j < 5; j++)
            oval(13 * cos(j * 1.256), 13 * sin(j * 1.256), 10, 7, "a43c2d", j * 1.256, "ffd67c", 1.45);
          bead(0, 0, 7);
        });
      L("M-23 73 Q-18 59 -5 59", "ffffbd", 4);
      L("M-22 78 L-24 89", "fffcc7", 2.4);
    });
    oval(0, 108, 42, 10, gold(-40, 39), 0, "a84b2b", 1.7);
    oval(0, 111, 38, 6, "773435", 0, "ffce6c", 1.8);
    bead(0, 116, 10);
    glint(-23, 71, 8);
  });
}
function rosette(x, y, k, a, ink) {
  at(x, y, k, a, () => {
    for (let i = 0; i < 6; i++)
      at(0, 0, 1, (i * PI) / 3, () => {
        L(
          "M0 -7 C-21 -23 -8 -26 -11 -35 Q-2 -32 0 -44 Q3 -34 10 -35 C6 -26 19 -25 0 -7 M0 -14 Q-10 -26 0 -28 Q8 -26 0 -14 M-1 -3 Q-22 -9 -22 -31 M-22 -31 Q-22 -9 -1 1",
          ink,
          1.8,
        );
      });
    oval(0, 0, 7, 7, ink);
  });
}
function curtain() {
  for (let dir of [1, -1])
    at(
      dir === 1 ? 0 : 1170,
      0,
      dir,
      0,
      () => {
        const wide = dir === 1 ? 0.94 : 0.79;
        at(
          0,
          0,
          wide,
          0,
          () => {
            const d =
              "M-40 -28 H312 Q221 113 161 288 Q130 404 77 542 Q37 601 39 727 Q69 1113 -13 1282 L-38 1331Z";
            const path = mark(
              d,
              linear(-30, 0, 260, 139, "527b79", "538b86", "78aaa0", "d4dbb0", "9bbbb0", "6b9e9a"),
              "698885",
              2,
            );
            clip(path, () => {
              for (let [x, y, s, f] of [
                [294, -2, 1, "97cabe"],
                [181, -32, 0.75, "509389"],
                [103, -100, 0.8, "588986"],
                [44, -147, 0.5, "93b7a0"],
              ])
                at(x, y, s, 0, () => {
                  mark(
                    "M0 0 Q-100 287 -296 673 Q-244 362 -104 0Z",
                    linear(-106, 0, 10, 53, "2946548c", f, "bbe8c4", "829f9160"),
                  );
                  L("M-17 0 Q-94 218 -258 580", "fffbb255", 6);
                });
              for (let i = 0; i < 8; i++)
                for (let j = 0; j < 5; j++)
                  rosette(338 - 83 * j - 35 * i, 25 + i * 88, 0.76, i, "fff0af60");
              halo(289, 241, 220, 262, "fffccb8f");
              L(d, "456d69", 43);
              L(d, "ffe5a6", 39);
              L(d, "c08e59", 32);
              L(d, "ffdda5", 28);
              L(d, "508578", 25);
              L(d, "ecb45f", 14);
              L(d, "fff1b1", 8);
              L("M-48 159 Q64 106 312 413", "e6ffbc42", 99);
            });
            L("M312 0 Q217 134 175 235", "fff6ad", 2);
          },
          dir === 1 ? 1 : 1.42,
        );
      },
      1,
    );
  bell();
  // A fine silk cord ending at a looped jade fitting on the right.
  L("M1184 234 Q1114 355 1037 384", "9a4731", 7);
  L("M1184 233 Q1114 353 1037 382", "ffd584", 3);
  line(1037, 373, 1037, 528, "b44333", 4);
  bead(1037, 390, 11);
  oval(1037, 423, 23, 23, null, 0, "776a4c", 15);
  oval(1037, 423, 23, 23, null, 0, "8fb794", 12);
  L("M1015 428 Q1010 402 1036 400", "f5ffd3", 4);
  bead(1037, 455, 10);
  tassel(1037, 491, 0.76, 0.1);
}

// Rosewood ledge, celadon gaiwan and gold-edged blossom spray.
function grain(x, y, w, t, n, cs) {
  for (let i = 0; i < n; i++) {
    const a = r(x - 108, x + w + 30),
      b = r(y, y + t),
      s = r(25, 357);
    at(a, b, s / 261, r(-0.017, 0.017), () => {
      mark("M0 0 Q51 -4 98 0 T261 -1 Q120 6 93 .5 Q50 -3 0 0", choose(cs));
      if (r() > 0.78) L("M52 -3 Q88 0 96 -5 Q120 -11 141 -3 Q149 1 201 -1", choose(cs), 1.1);
    });
  }
}
function shelf() {
  rect(0, 1332, W, 440, v(1332, 1612, "81443e", "eba66d", "de8e6a", "a14940", "be8061"));
  rect(0, 1333, W, 115, h(0, W, "cd815c", "f8bf86", "ffe8a9", "fbd59b", "c17760", "c87750"));
  line(0, 1334, W, 1334, "fffbb4", 5);
  for (let y of [1375, 1424]) {
    line(0, y, W, y, "ae62595a", 3);
    line(0, y + 3, W, y + 3, "ffe597", 2);
  }
  grain(0, 1336, W, 107, 181, ["b0593c54", "f6af7641", "ffe8b08a", "953b301f"]);
  for (let [x, y] of [
    [153, 1432],
    [219, 1433],
    [315, 1418],
    [963, 1433],
    [902, 1436],
    [317, 1389],
  ]) {
    shade(x, y, 16, 5);
    petal(x, y + 2, 0.55, r(-1.5, 1.5), true);
  }
  rect(0, 1447, W, 43, v(1447, 1490, "ffd498", "dc8961", "954239", "f0a268", "984c40", "743a3c"));
  grain(0, 1452, W, 18, 71, ["f3aa8b7e", "8e383447"]);
}
function gaiwan() {
  at(92, 1381, 0.91, 0, () => {
    const glaze = (w) =>
      h(-w, w, "568c88", "87c3ac", "f2efbe", "a9d7b6", "6ba999", "418480", "37787c", "306562", "80ae92");
    shade(66, 18, 224, 41);
    halo(131, 12, 180, 31, "b64232a6");
    oval(0, 3, 134, 25, "753e38");
    mark("M-144 -35 Q-147 -5 -69 5 Q0 20 68 6 Q139 -2 144 -35", glaze(141), "4c6962", 2.5);
    oval(0, -33, 145, 31, v(-56, -5, "4c968e", "559d95", "b4d8a8"), 0, "f7dc91", 3);
    oval(0, -32, 119, 20, "32656688", 0, "80b8a0", 1.4);
    oval(9, -29, 86, 13, "334e54aa");
    oval(0, -43, 64, 17, glaze(62), 0, "465c4d", 1.6);
    const d =
      "M-106 -142 C-94 -127 -91 -66 -55 -43 Q-5 -24 54 -42 C88 -67 94 -115 108 -141 Q0 -169 -106 -142";
    mark(d, glaze(100), "346360", 2.5);
    clip(d, () => {
      rect(-126, -158, 246, 129, v(-149, -39, "2c443f7e", "a1d9a300", "effff30c", "28505e5c"));
      L("M-97 -123 Q-7 -94 94 -121", "fff6b7", 2);
      L("M-89 -64 Q0 -30 89 -64", "dbb56e", 2);
      branch("M-96 -104 Q-74 -103 -64 -79 L-38 -65 Q-15 -78 0 -112", 3.4);
      L("M-57 -78 Q-52 -101 -30 -103 M-29 -73 Q-3 -66 9 -76", "9c5342", 2);
      for (let [x, y] of [
        [-63, -89],
        [-38, -74],
        [-24, -91],
        [-4, -102],
        [-47, -96],
      ])
        plum(x, y, r(0.3, 0.46), x !== -24);
      bud(7, -76, 0.56, 0.5);
      bud(-30, -103, 0.43, 0.36);
      L("M-80 -116 L-75 -101 M-73 -92 L-67 -80", "fffeddc4", 4);
      L("M-71 -115 L-69 -110", "fffdd1", 7);
      specks(0, -102, 93, 64, 119, ["e0d59383", "36696e67", "fffed473"]);
      oval(0, -143, 107, 29, "1e4d5f4a");
    });
    oval(0, -140, 110, 22, glaze(104), 0, "ab6443", 4);
    oval(0, -140, 108, 20, "693731", 0, "ffda7f", 3);
    oval(0, -139, 103, 17, "ad582f");
    oval(0, -138, 93, 13, "de772f");
    L("M-92 -143 Q-25 -123 89 -140", "ffd488", 3);
    at(-22, -153, 1, -0.15, () => {
      mark("M-92 6 Q-53 -61 38 -31 Q79 -15 92 6 Q29 31 -92 6", glaze(88), "2f6059", 2);
      L("M-90 5 Q-24 27 92 6", "a45f3f", 9);
      L("M-90 3 Q-24 25 92 4", "ffe296", 5);
      L("M-74 -10 Q-23 5 71 -8", "efe8a9", 2);
      L("M-65 -16 Q-48 -28 -29 -30", "fffbd7", 5);
      oval(0, -34, 35, 7, "23565884");
      mark("M-35 -61 Q-28 -47 -22 -36 Q0 -28 22 -36 L35 -61Z", glaze(36), "48786b", 2);
      oval(0, -60, 35, 9, "397473", 0, "ffc572", 3.5);
      oval(0, -59, 26, 5, "52918c");
      glint(-26, -66, 9);
    });
    for (let [u, w, a] of [
      [70, 1, 0.03],
      [114, 0.8, 0.18],
    ]) {
      at(u, -140, w, a, () => {
        const s =
          "M0 0 C42 -57 -49 -80 -6 -136 C25 -177 14 -195 2 -232 C48 -168 -18 -144 9 -97 C36 -64 50 -32 0 0";
        mark(s, v(0, -230, "fffde1db", "fffef693", "fffde6a0", "fffee400"));
        L(s, "fffde251", 2);
        halo(11, -60, 33, 91, "fffada7b");
      });
    }
  });
}
function citrus(x, y, k, a) {
  at(x, y, k, a, () => {
    const d =
      "M-1 -47 C-34 -61 -68 -23 -55 11 C-45 49 -21 49 -3 47 C22 52 49 39 55 11 C65 -26 36 -59 -1 -47";
    mark(d, rad(-20, -28, 94, "ffec8e", "ffbd39", "ff841e", "d4451e", "a0402c"), "b64f32", 1.7);
    clip(d, () => {
      specks(0, 0, 54, 54, 500, ["fa9b149d", "a53a2550", "fff6bb77", "ed502444"], 0.4, 1.5);
      for (let i = -3; i < 4; i++) L("M0 -39 Q" + i * 28 + " -23 " + i * 9 + " 31", "ffb9384a", 1.4);
      halo(-30, -20, 18, 11, "fff7bdbf", -0.53);
      oval(-39, -18, 5, 2.8, "fff5cfb6", -0.54);
      oval(-26, -26, 4, 2, "ffffe5", -0.55);
      L("M40 -32 Q72 -6 37 34", "ffac40", 3);
    });
    shade(4, -37, 24, 7, "9f3d22");
    mark(
      "M-22 -41 Q-5 -39 -11 -48 L-4 -45 L-5 -57 L1 -59 L3 -44 L19 -48 L10 -40 L19 -36 L5 -37 L-3 -32 L-6 -39Z",
      "646d32",
      "785834",
      1,
    );
    L("M-3 -53 L0 -41 L10 -40", "b5b45a", 2);
  });
}
function basket() {
  at(1100, 1397, 1, 0, () => {
    shade(10, 3, 222, 34);
    shade(-6, 0, 155, 15);
    const a = "M-146 -92 Q-157 -353 41 -282 Q121 -234 127 -96";
    L(a, "884538", 22);
    L(a, "d08440", 17);
    L(a, "ffcc75", 11);
    L(a, "bc7537", 5);
    c.setLineDash([2, 9]);
    L(a, "8a452e9f", 17);
    c.setLineDash([]);
    oval(0, -111, 164, 34, "7f4232", 0, "e28a45", 8);
    citrus(-72, -158, 1.03, -0.41);
    citrus(39, -173, 1.2, 0.14);
    citrus(-13, -127, 1.02, 0.45);
    citrus(-112, -123, 0.73, -0.83);
    for (let [x, y, w, t, a] of [
      [-86, -201, 102, 18, 3.34],
      [-94, -205, 92, 20, 2.44],
      [-90, -200, 96, 21, 4.13],
      [50, -225, 127, 22, 3.38],
      [-91, -163, 85, 20, 2.14],
      [42, -220, 92, 19, 5.41],
      [4, -163, 80, 27, 0.39],
    ]) {
      leaf(x, y, w, t, a, jade);
    }
    const body = mark(
      "M-163 -111 Q-158 -34 -107 -7 Q0 11 107 -7 Q158 -39 163 -111 Q-10 -59 -163 -111",
      v(-107, 6, "e4a060", "d0783c", "a25835", "87332e"),
      "97412e",
      3,
    );
    clip(body, () => {
      for (let j = 0; j < 13; j++) {
        const y = -98 + j * 9;
        at(0, y, 1, 0, () => {
          L("M-161 -3 Q-16 41 162 -3", "793133", 8);
          L("M-161 -4 Q-16 40 162 -4", "da8e4c", 5.8);
          L("M-161 -5 Q-16 38 162 -5", "ffc574", 1.5);
        });
      }
      for (let i = -12; i < 13; i++) {
        const d = "M" + 13 * i + " -120 L" + 9 * i + " 6";
        c.setLineDash([9, 9]);
        c.lineDashOffset = (i % 2) * 9;
        L(d, "8f4125", 9);
        L(d, "edac61", 6);
        L(d, "ffc575", 2);
      }
      c.setLineDash([]);
      c.lineDashOffset = 0;
      rect(-178, -120, 367, 127, rad(-113, -91, 168, "ffe99470", "ae411931", "74242d91"));
    });
    for (let [d, w] of [
      ["M-165 -110 Q-10 -60 165 -110", 15],
      ["M-113 -12 Q0 6 108 -12", 13],
    ]) {
      L(d, "7f3424", w);
      L(d, "e49443", w * 0.75);
      L(d, "ffd68b", w * 0.36);
      c.setLineDash([2.6, 6]);
      L(d, "983c2756", w);
      c.setLineDash([]);
    }
    leaf(-114, -140, 113, 22, 2.17, jade);
    leaf(-122, -133, 100, 23, 2.91, jade);
  });
}

// Padded silk daybed: pale apricot damask, celadon gusset and corded seams.
function cord(d, w) {
  L(d, "854537", w + 3.5);
  L(d, "cc873d", w + 1);
  L(d, "ffd98e", w - 3);
  c.setLineDash([3.6, 5.7]);
  L(d, "97443482", w - 1);
  c.setLineDash([]);
  c.save();
  c.translate(0, -w * 0.27);
  L(d, "fff1ad", w * 0.19);
  c.restore();
}
function folds(x, y, k, angle, light, low) {
  at(x, y, k, angle, () => {
    mark(
      "M-6 -6 C33 -5 37 8 91 -9 Q139 -20 173 -15 Q109 -19 69 2 Q37 21 -6 15Z",
      v(-7, 14, light + "00", light + "b3", light + "23"),
    );
    mark(
      "M-13 0 C45 -3 23 15 102 -7 Q62 -2 52 9 C19 25 6 4 -13 13",
      v(-1, 17, low + "00", low + "78", low + "00"),
    );
    mark("M2 11 Q39 23 78 4 Q31 36 -6 21", low + "26");
    L("M-12 -2 Q34 -4 50 1", light + "af", 2.8);
  });
}
function pillow() {
  rect(0, 1488, W, 1044, v(1450, 2532, "a55748", "f4b675", "9d5344", "e49369", "ba7161", "a04f46"));
  grain(0, 1490, W, 1041, 993, ["b1594546", "f1a66d80", "ffc486af", "85332b50"]);
  for (let i = 0; i < 6; i++) {
    const y = 1580 + i * 180;
    line(0, y, W, y, "6a35365a", 5);
    line(0, y + 3, W, y + 3, "faaf73", 2);
  }
  // Woven throw draped over the foot of the daybed.
  const rug = mark(
    "M93 1790 Q192 1826 460 1833 H1143 L1193 2570 H-79Z",
    linear(453, 1839, 662, 2534, "984d46", "b76c51", "efb581", "f7c789", "f3bd8f", "d89075"),
  );
  clip(rug, () => {
    for (let i = 0; i < 26; i++)
      for (let j = 0; j < 10; j++) {
        const x = i * 122 + (j % 2 === 0 ? 61 : 0) - 95,
          y = 1899 + j * 91;
        at(
          x,
          y,
          1,
          0,
          () => {
            L("M-61 0 Q-26 -3 0 -45 Q26 -3 61 0 Q26 3 0 45 Q-26 3 -61 0", "ffefb53e", 3);
            rosette(0, 0, 0.82, 0, "ef795038");
          },
          0.79,
        );
      }
    for (let x of [50, 63, 1110, 1125]) line(x, 1830, x < 100 ? x - 130 : x + 48, 2580, "ffe3a575", 6);
    for (let i = 0; i < 3300; i++) {
      const x = r(-1, W),
        y = r(1842, 2532);
      line(x, y, x + r(1, 60), y, choose(["f9e48e40", "9e38241c", "ffe5a771"]), r(0.45, 1.32));
    }
    halo(475, 2327, 792, 614, "fff1bddc");
    slant(-135, 1776, 289, 1425, "be", 0.63);
    slant(30, 2041, 56, 1131, "ce", 0.63);
  });
  c.save();
  c.translate(0, 142);
  halo(588, 1907, 946, 232, "73303aaa");
  // Throws cast a shallow contact shadow, independent of the character.
  shade(610, 1899, 751, 85);
  shade(563, 1886, 733, 55);
  const edge =
    "M-19 1739 C18 1793 155 1784 228 1781 C323 1779 509 1793 592 1792 C732 1791 874 1781 975 1786 Q1188 1794 1185 1736";
  const band = mark(
    edge +
      " L1180 1841 Q1169 1896 1070 1901 Q917 1898 810 1909 C588 1920 448 1908 302 1904 Q125 1909 28 1889 Q-10 1879 -19 1835Z",
    v(1761, 1914, "305762", "538580", "a4cfad", "7ab7a4", "66948e", "4b746e", "234855"),
    "763332",
    4,
  );
  clip(band, () => {
    rect(
      -25,
      1740,
      1230,
      194,
      h(0, 1170, "29575d86", "fff4b850", "fff5c25c", "edf9c427", "45736165", "1b374b9a"),
    );
    for (let i = 0; i < 14; i++) {
      at(
        -120 + 124 * i,
        1846 + 5 * sin(i * 0.33),
        1,
        0,
        () => {
          L(
            "M-59 -2 Q-26 -4 -22 -35 Q0 -12 22 -35 Q24 -7 59 -2 Q29 3 22 34 Q0 11 -22 34 Q-25 3 -59 -2",
            "204f587a",
            3,
          );
          rosette(0, 0, 0.68, 0, "ffefbcae");
          rosette(63, 0, 1, 0.49, "ffeda194");
          oval(0, 0, 5, 5, "eab15c");
          for (let a of [-1, 1])
            L(
              "M-46 " + a * 48 + " Q-20 " + a * 48 + " 0 " + a * 35 + " Q20 " + a * 48 + " 46 " + a * 48,
              "d0d79c",
              2,
            );
        },
        0.91,
      );
    }
    for (let [x, y, k, a] of [
      [50, 1758, 1, 1.08],
      [108, 1917, 0.51, -1.08],
      [243, 1773, 0.72, 1.6],
      [458, 1918, 0.64, -1.55],
      [989, 1916, 0.82, -1.93],
      [1132, 1754, 1, 2.32],
    ])
      folds(x, y, k, a, "ffffc6", "264759");
    halo(581, 1782, 940, 39, "223044b0");
    specks(576, 1858, 864, 88, 2604, ["12343346", "ffe9af78", "ffffd97c"], 0.32, 1.12);
  });
  cord("M-9 1834 Q6 1907 274 1891 Q447 1894 570 1899 Q840 1904 958 1893 Q1172 1897 1182 1849", 9);
  const top = mark(
    edge +
      " C1178 1637 1110 1451 1069 1344 Q1043 1300 932 1301 Q759 1311 619 1305 C451 1310 276 1292 157 1308 Q117 1316 91 1373 Q0 1523 -19 1739",
    v(1303, 1826, "f3af73", "ffda95", "ffe4b1", "ffdeb7", "ffdfa5", "fac58e", "d28461"),
    "c9744c",
    3.6,
  );
  clip(top, () => {
    rect(
      -22,
      1286,
      1236,
      533,
      h(0, W, "c36a483e", "fff4b54a", "fff3bc71", "ffc48d48", "ffbb8966", "b44d44ae"),
    );
    for (let i = 0; i < 9; i++)
      for (let j = 0; j < 4; j++) {
        const k = 0.87 + j * 0.12;
        at(65 + 155 * i, 1389 + j * 104, k, 0, () => rosette(0, 0, 1.42, 0.6, "c55f4120"), k * 0.6);
      }
    halo(360, 1439, 526, 292, "fff8ced6");
    halo(604, 1694, 590, 159, "ffefbfc6");
    slant(-115, 1173, 215, 1387, "99", 0.72);
    slant(-91, 1280, 52, 1172, "9e", 0.72);
    // Raised seams and short folds leave the central standing area quiet.
    for (let [x, y, k, a] of [
      [79, 1360, 1.09, 0.42],
      [72, 1334, 0.83, 0.31],
      [80, 1400, 0.66, 0.35],
      [27, 1558, 0.91, 0.08],
      [18, 1632, 0.7, -0.07],
      [-25, 1705, 1.1, -0.27],
      [1001, 1299, 0.95, 2.91],
      [933, 1307, 0.54, 2.89],
      [1086, 1382, 1.1, 2.82],
      [1118, 1418, 0.56, 2.92],
      [1163, 1644, 0.9, 3.26],
      [1191, 1704, 1.22, 3.39],
      [1007, 1798, 1.29, -2.58],
      [1082, 1784, 0.8, -1.93],
      [917, 1792, 0.71, -1.48],
      [489, 1798, 0.49, -1.25],
      [537, 1797, 0.32, -1.56],
      [214, 1792, 0.88, -0.88],
      [140, 1794, 0.81, -0.5],
      [97, 1774, 1.25, -0.44],
    ]) {
      folds(x, y, k, a, "fff6c4", "af533d");
    }
    for (let i = 0; i < 2340; i++) {
      const x = r(-1, W),
        y = r(1340, 1796);
      line(x, y, x + r(1, 35), y, choose(["e79a5219", "9e372110", "fff6cd53"]), r(0.45, 1.2));
    }
    halo(623, 1712, 416, 83, "fff4cf8d");
    L("M-20 1718 C22 1778 128 1767 246 1769 S862 1773 937 1770 Q1140 1769 1180 1729", "a44d354c", 3);
    L("M-20 1714 C22 1774 128 1763 246 1765 S862 1769 937 1766 Q1140 1765 1180 1725", "ffde9080", 2);
  });
  cord(edge, 11);
  L("M91 1376 Q118 1318 157 1311 Q223 1300 334 1306", "fff6c2", 5);
  c.restore();
  for (let [x, y] of [
    [95, 1696],
    [141, 1705],
    [1064, 1647],
    [1036, 1642],
    [1117, 1735],
  ]) {
    shade(x + 4, y + 4, 18, 6);
    petal(x, y, 0.82, r(-2.6, 1.79), true);
  }
}

// Foreground: blank envelopes tied in two colours of silk, on a low stool.
function letter(x, y, k, a, paper, trim) {
  at(
    x,
    y,
    k,
    a,
    () => {
      shade(14, 12, 213, 105, "833130");
      const hull = "M-165 -90 L157 -90 L165 94 H-175Z";
      for (let i = 6; i > 0; i--) {
        c.save();
        c.translate(0, i * 3);
        mark(hull, choose(["f6c684", "fce3a2", "fff3d1"]), i % 2 ? "a76148" : "e8b774", 1.2);
        c.restore();
      }
      mark(hull, v(-90, 93, ...paper), "924a36", 2);
      for (let path of [
        "M-172 89 L-43 -8 Q-13 -29 15 -9 L159 89",
        "M-165 -89 L-11 26 Q-4 32 9 25 L157 -90",
      ]) {
        L(path, "8b443a80", 5);
        L(path, "ffdc97", 2);
      }
      mark("M-155 -87 H149 L6 22 Q0 26 -6 22Z", linear(44, -79, 11, 20, paper.at(-1), paper[0]), trim, 2);
      L("M-149 -77 H144 M-155 -77 L-164 81 H153 L148 -74", trim, 1.6);
      specks(0, 0, 159, 86, 216, [trim + "82", "fef0cf5c", "bd473531"], 0.7, 2.45);
      for (let j of [-1, 1]) rosette(125 * j, 56, 0.55, 0.1, trim);
    },
    k * 0.89,
  );
}
function letters() {
  at(1107, 2477, 1, -0.34, () => {
    shade(-14, 43, 375, 322, "77292d");
    const d = "M-294 -88 Q-289 -145 -224 -150 H303 V198 H-318Z";
    c.save();
    c.translate(0, 60);
    mark(d, "713a39", "502e37", 4);
    c.restore();
    c.save();
    c.translate(0, 41);
    mark(d, "bc644d", "713437", 4);
    c.restore();
    mark(d, linear(-271, -131, 0, 72, "f8bc77", "cf764d", "993f37", "cf6d49"), "7e3835", 5);
    clip(d, () => grain(-297, -147, 485, 357, 184, ["ffb6656b", "74223185", "fdb77867", "c96c4514"]));
    L("M-301 -80 Q-287 -148 -224 -149 H224", "ffcf83", 6);
    L("M-312 167 L-277 -79 Q-270 -132 -216 -130 H111", "773634", 6);
    L("M-309 171 L-275 -77 Q-267 -128 -214 -126 H112", "eba95d", 4);
    letter(-40, -20, 1.19, 0.02, ["fcb562", "ffc78c", "f49857"], "bb4642");
    letter(-78, -32, 1.06, 0.21, ["ffdf99", "fff9d5", "fdd394"], "e49247");
    letter(-58, -58, 1.19, -0.073, ["fff0c2", "fffadd", "ffe2a6"], "d6a967");
    const ribbon = "M-149 -148 Q-150 -55 -154 47 L-156 90 M-256 -32 L100 -64";
    for (let [w, s] of [
      [18, "a644303a"],
      [11, "a8362c"],
      [8, "ec4b2d"],
      [2, "ffbf60"],
    ])
      L(ribbon, s, w);
    at(-153, -44, 1, -0.2, () => {
      const knot =
        "M-2 2 C-91 -75 -72 6 -48 -3 Q-30 -5 1 0 Q74 -9 63 -32 C57 -52 22 -29 2 0 M0 1 Q-4 39 -48 32 L-68 43 M-1 -7 Q24 44 70 38";
      L(knot, "883124", 9);
      L(knot, "e4432c", 7);
      L(knot, "ff9253", 2);
      bead(0, 0, 18);
      bead(0, 0, 13, true);
      glint(-9, -13, 11);
    });
    // A flowering twig tucked under the cord.
    branch("M-146 -69 Q-132 -93 -56 -113 L-34 -126 M-67 -110 L-57 -146", 4);
    bud(-29, -128, 0.77, 1);
    bud(-57, -144, 0.66, 0.2);
    plum(-107, -91, 0.93);
    plum(-72, -113, 1.17);
    plum(-37, -119, 0.51, false, 0.72);
  });
}
function nearSpray() {
  // Edge of a plum pot and its reflection on the throw.
  halo(3, 2395, 164, 263, "9b434575");
  at(-47, 2494, 0.92, -0.22, () => {
    oval(-4, 91, 154, 136, rad(75, -24, 158, "d4dbb0", "66a193", "357377", "31575c"), 0, "6a4f43", 4);
    oval(-17, -9, 128, 35, "4c5651", 0, "d99149", 15);
    oval(-17, -13, 125, 34, "4f3931", 0, "ffe19b", 4);
    for (let a = 0; a < 6; a++) leaf(12, -28, r(118, 203), r(14, 23), r(-2.5, -0.6), jade);
    branch("M13 -14 Q-17 -98 2 -155 L-2 -196 Q11 -254 55 -267 L94 -362", 11);
    branch(
      "M-4 -102 Q16 -123 62 -101 Q83 -129 92 -148 L109 -153 M51 -100 Q88 -101 105 -67 M82 -131 L70 -195 M12 -206 Q-8 -263 16 -365",
      5,
    );
    for (let [x, y, a] of [
      [112, -153, 0.9],
      [101, -65, 2.6],
      [95, -141, -0.52],
      [69, -198, 0.61],
      [92, -361, 0.2],
      [58, -282, 0.61],
      [18, -360, 0.4],
      [86, -127, 1.05],
    ])
      bud(x, y, 1.32, a);
    for (let [x, y, k] of [
      [70, -111, 1.52],
      [17, -293, 1.45],
      [35, -254, 1.36],
      [63, -295, 1.1],
      [77, -330, 1.26],
      [94, -91, 0.88],
      [88, -148, 0.97],
      [67, -183, 0.95],
      [17, -181, 1.23],
      [21, -213, 0.93],
      [41, -125, 0.8],
      [30, -86, 1.67],
    ])
      plum(x, y, k, true, r(0.61, 1));
    oval(5, 9, 116, 31, null, 0, "d57a435d", 3);
  });
  // Farther end of the branch returns above the lower margin.
  branch(
    "M-27 2283 Q11 2229 17 2207 Q26 2167 33 2147 Q37 2104 85 2098 L115 2101 M24 2191 Q59 2168 67 2142 L87 2131 M17 2206 Q13 2178 -3 2158",
    5,
  );
  bud(119, 2101, 0.97, 1.45);
  bud(88, 2130, 0.91, 0.8);
  bud(20, 2210, 0.82, 0.9);
  plum(62, 2152, 0.87);
  plum(37, 2127, 1.23);
  plum(19, 2187, 0.92);
  plum(85, 2098, 0.63);
  for (const [x, y, k, a] of [
    [200, 2094, 0.67, 0.63],
    [152, 2100, 0.85, 0.14],
    [225, 2500, 0.97, 1.1],
    [443, 2503, 0.8, 0.2],
    [716, 2492, 1.18, -1.05],
    [860, 2144, 0.73, -0.42],
    [968, 2200, 0.62, 0.4],
    [930, 2181, 0.78, -0.3],
    [815, 2429, 0.83, 2.22],
  ]) {
    shade(x + 4 + 7 * sin(a), y + 4 - 8 * cos(a), 22 * k, 7 * k);
    petal(x, y, k, a, true);
  }
}
function sunlight() {
  // Sunbeam through the open pane, warm bounce light on the lower right.
  halo(196, 761, 419, 461, "fff6b234");
  halo(329, 796, 185, 192, "ffefac2c");
  slant(93, 757, 310, 1700, "51", 0.833);
  slant(94, 864, 80, 1561, "48", 0.828);
  slant(236, 678, 99, 1304, "59", 0.82);
  slant(277, 656, 25, 1222, "49", 0.819);
  halo(1111, 1574, 234, 658, "ffb66756");
  halo(400, 1519, 619, 181, "fff7b749", 0.19);
  halo(1024, 2339, 615, 547, "ff9b6231");
  for (let i = 0; i < 85; i++) {
    const t = r(-0.35, 1.16),
      x = 287 + 733 * t + r(-155, 151),
      y = 680 + 877 * t + r(-174, 176),
      w = r(1, 3.6);
    halo(x, y, w * 4, w * 4, "ffda80b6");
    oval(x, y, w, w, "fffde3d9");
  }
  for (let [x, y, k] of [
    [252, 704, 7.5],
    [323, 879, 6],
    [395, 610, 4],
    [1000, 682, 4],
    [461, 924, 5],
    [927, 1552, 4],
    [229, 1448, 5],
    [826, 1727, 5],
    [243, 1733, 7],
    [1111, 1070, 6],
    [1037, 399, 5],
    [213, 1231, 5],
  ])
    glint(x, y, k);
}

// Pigment pools in the drawing paper. Use independent noise grids for wash,
// rag fibres and subpixel edge unevenness. Screen-space radii at both sizes.
function paper() {
  const layer = createCanvas(W, H),
    g = layer.getContext("2d");
  g.imageSmoothingQuality = "high";
  g.drawImage(art, 0, 0, W, H);
  const src = g.getImageData(0, 0, W, H).data;
  const out = g.createImageData(W, H),
    dest = out.data;
  function wash(dx, dy) {
    const n = Math.ceil(W / dx) + 2,
      grid = Float32Array.from({ length: n * (Math.ceil(H / dy) + 2) }, () => r(-1, 1));
    return (x, y) => {
      const u = x / dx,
        t = y / dy,
        i = (u | 0) + (t | 0) * n,
        a = u % 1,
        b = t % 1;
      return (
        ((1 - a) * grid[i] + a * grid[i + 1]) * (1 - b) + b * ((1 - a) * grid[i + n] + a * grid[i + n + 1])
      );
    };
  }
  const mottling = wash(22, 26),
    clay = wash(6, 6),
    tint = wash(60, 82);
  const fibres = wash(3, 1.36),
    bristle = wash(1.7, 3.1);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4,
        paint = clay(x, y),
        linen = fibres(x, y),
        tooth = bristle(x, y);
      const a = 0.35 * linen + 0.22 * paint,
        b = 0.37 * tooth - 0.155 * paint;
      const dx = x === 0 || x === W - 1 ? 0 : a < 0 ? -4 : 4,
        dy = y === 0 || y === H - 1 ? 0 : b < 0 ? -4 * W : 4 * W;
      const s = abs(a),
        t = abs(b),
        tone = tint(x, y);
      const d = r(-3.6, 3.6) + 2.9 * linen + 2.55 * tooth + paint * 2.7 + mottling(x, y) * 2.8;
      for (let j = 0; j < 3; j++) {
        const k = i + j;
        const pigment =
          ((1 - s) * src[k] + s * src[k + dx]) * (1 - t) +
          t * ((1 - s) * src[k + dy] + s * src[k + dx + dy]);
        dest[k] = pigment + d + tone * (j === 2 ? 4 : -2);
      }
      dest[i + 3] = 255;
    }
  g.putImageData(out, 0, 0);
  return layer;
}

// Light through the fret. Shade on the far return of the quilt, bounced
// apricot light inside the wood bead and bamboo shadows on both corners.
function cast() {
  c.save();
  clip("M0 1328 H1170 V1887 Q1140 1940 840 1930 L400 1931 Q63 1930 0 1890Z", () => {
    c.filter = "blur(" + 5 * S + "px)";
    mark("M135 1268 L226 1293 L457 1514 L407 1513 L333 1444 L225 1453 L195 1422 L310 1421Z", "942b2523");
    mark("M938 1291 L1204 1360 L1198 1854 Q1144 1700 940 1498 L1070 1488Z", "6b2e4129");
    mark("M-25 1350 Q35 1494 287 1867 L326 1938 H-56Z", "7d335727");
    mark("M-37 1659 Q48 1767 174 1948 H-13", "7139482c");
    L("M-9 1372 L196 1644 H62 M176 1596 L212 1525 L68 1394 H-20", "ab51401e", 15);
    for (let [x, y, s, a] of [
      [-41, 1489, 1.7, 0.15],
      [-50, 1640, 1.74, 0.38],
      [1002, 1331, 1.9, 0.53],
      [1119, 1447, 1.77, 0.8],
    ]) {
      at(x, y, s, a, () => {
        L("M0 0 Q63 5 131 65 M32 7 Q57 -19 93 -7", "95504433", 3);
        for (let [u, b] of [
          [36, 11],
          [89, -7],
          [91, 34],
          [130, 63],
        ])
          for (let i = 0; i < 4; i++)
            at(u, b, r(0.56, 1.1), -0.44 + 0.51 * i + r(-0.21, 0.21), () =>
              mark("M0 0 Q33 -20 83 3 Q73 0 38 9 Q14 12 0 0", choose(["8941452b", "87404036", "6838572a"])),
            );
      });
    }
  });
  c.restore();
  halo(2, 1324, 285, 187, "ffb95930");
  halo(1095, 1894, 251, 627, "ffcb7338");
  halo(48, 1920, 139, 194, "b130362e");
}

wall();
curtain();
shelf();
gaiwan();
basket();
pillow();
cast();
letters();
nearSpray();
sunlight();
const preview = process.argv.includes("--proof");
const destination = process.argv.slice(2).find((a) => a !== "--proof") || __dirname;
writeFileSync(join(destination, preview ? "proof.webp" : "scene.webp"), paper().toBuffer("image/webp", 96));
