// node ribbon/check.cjs [path to a trial tracks.js]
const path = require("node:path");
const { chromium } = require("playwright");

async function check() {
  const browser = await chromium.launch({ channel: "msedge", headless: true });
  try {
    const page = await browser.newPage();
    const base = path.resolve(__dirname, "..");
    await page.addScriptTag({ path: process.argv[2] || path.join(base, "tracks.js") });
    await page.addScriptTag({ path: path.join(base, "ribbon.js") });
    console.log(await page.evaluate(inspect));
  } finally {
    await browser.close();
  }
}

function inspect() {
  const bridge = LionBridge.track;
  const counts = { idle: 900, tap: 75, pet: 90, gift: 120, bridge: bridge.length };
  const canvas = document.createElement("canvas");
  const left = 337, top = 300, w = 296, h = 280;
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.translate(-left, -top);
  function requireOK(ok, detail) {
    if (!ok) throw new Error(detail);
  }
  function render(name, f, time) {
    ctx.clearRect(left, top, w, h);
    drawRibbon(ctx, name, f, time);
    const m = ctx.getTransform();
    requireOK(m.a === 1 && m.d === 1 && !m.b && !m.c && m.e === -left && m.f === -top &&
      ctx.lineCap === "butt" && ctx.globalAlpha === 1, "leaked drawing state");
    return ctx.getImageData(0, 0, w, h).data;
  }

  requireOK(bridge.length > 0 && bridge.length % 7 === 0, "incomplete bridge group");
  const report = {};
  for (const [name, count] of Object.entries(counts)) {
    const track = name === 'bridge' ? bridge : LionTracks[name];
    requireOK(track.length === count, name + " frame count");
    let lowest = 0, visible = 0, cheek = -Infinity;
    for (let f = 0; f < count; f++) {
      const tag = name + " " + f;
      const [x, y, angle] = track[f];
      const data = render(name, f, f / 30);
      if (name === "gift" && f < 23) {
        requireOK(!data.some(Boolean), tag + " early appearance");
        continue;
      }
      const pos = (Math.floor(y) - top) * w + Math.floor(x) - left;
      requireOK(data[4 * pos + 3] === 255 && data[4 * pos] > 180, tag + " missing clasp");
      visible++;
      // life.anchor gives the clasp half the head roll. Test in head space.
      const a = 2 * (angle - 9) * Math.PI / 180;
      const c = Math.cos(a), s = Math.sin(a);
      let purple = 0, bottom = 0;
      for (let i = 0; i < w * h; i++) {
        const j = 4 * i;
        if (data[j + 3] < 128) continue;
        const px = left + i % w, py = top + Math.floor(i / w);
        const dx = px + .5 - x, dy = py + .5 - y;
        const across = dx * c + dy * s, down = dy * c - dx * s;
        if (down >= -14 && down <= 25) cheek = Math.max(cheek, across);
        if (px <= left || px >= left + w - 1 || py <= top || py >= top + h - 1)
          throw new Error(tag + " check window too small");
        if (px >= 575 && py >= 528) throw new Error(tag + " front wrist");
        if (data[j + 2] > data[j + 1] + 35 && dy >= 28) purple++;
        bottom = py;
      }
      if (name !== "gift" || f >= 42) {
        requireOK(purple > 1800 && bottom - y >= 106, tag + " cloth missing");
      }
      lowest = Math.max(lowest, bottom);
    }
    requireOK(cheek < 25 && lowest < 546, name + " too near cheek or lower wrist");
    report[name] = { visible, lowest, cheek: +cheek.toFixed(2) };
  }

  // Hold wind phase fixed to isolate attachment and lag across cuts.
  const same = (a, b) => a.every((v, i) => v === b[i]);
  const neutral = render("idle", 0, 2);
  for (const [name, count] of Object.entries(counts)) {
    requireOK(same(neutral, render(name, count - 1, 2)), name + " end seam");
    if (name !== "gift" && name !== "bridge") requireOK(same(neutral, render(name, 0, 2)), name + " start seam");
  }
  requireOK(same(render("pet", 24, 3), render("pet", 60, 3)), "pet loop");
  requireOK(!same(neutral, render("idle", 0, 3)), "no movement in hold");
  // Replay each seven-frame group in isolation. Even its first folds must agree.
  for (let start = 0; start < bridge.length; start += 7) {
    const group = bridge.slice(start, start + 7);
    for (let i = 0; i < 7; i++) {
      const joined = render("bridge", start + i, 2);
      if (i === 6) requireOK(same(joined, neutral), "bridge seam " + start);
      LionBridge.track = group;
      requireOK(same(joined, render("bridge", i, 2)), "bridge history " + (start + i));
      LionBridge.track = bridge;
    }
  }
  return report;
}

check().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
