// 梅开如意 · 1280 × 720, clockwise degrees at the collar, time in seconds.
(() => {
  "use strict";

  const rad = Math.PI / 180;
  const tau = 2 * Math.PI;
  const bridgeSize = 7;
  const ink = "#52162c";

  function ease(x) {
    x = Math.max(0, Math.min(x, 1));
    return x * x * (3 - 2 * x);
  }

  function silk(ctx, x, y, u, v, colors) {
    const g = ctx.createLinearGradient(x, y, u, v);
    colors.forEach((color, i) => g.addColorStop(i / (colors.length - 1), color));
    return g;
  }

  function path(ctx, d, fill, edge, width) {
    const shape = typeof d === "string" ? new Path2D(d) : d;
    if (fill) {
      ctx.fillStyle = fill;
      ctx.fill(shape);
    }
    if (edge) {
      ctx.strokeStyle = edge;
      ctx.lineWidth = width;
      ctx.stroke(shape);
    }
  }

  function bead(ctx, x, y, r, fill, edge, width) {
    const p = new Path2D();
    p.arc(x, y, r, 0, tau);
    path(ctx, p, fill, edge, width);
  }

  // Plump enamel petals on the clasp, flat thread on the silk.
  function plum(ctx, x, y, r, tilt, enamel = false) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(tilt);
    ctx.scale(r, r);
    const petal = "M0 .02C-.18 -.13 -.61 -.57 -.34 -.86Q-.22 -1.01 0 -.96Q.25 -1.01 .37 -.79C.55 -.46 .16 -.18 0 .02Z";
    const gold = silk(ctx, -.6, -.9, .4, .74, ["#fffdd2", "#ffce70", "#eb8830", "#ffdf87"]);
    if (enamel) {
      bead(ctx, 0, 0, 1.02, gold, ink, .112);
      bead(ctx, 0, 0, .89, "#661744", "#b85426", .056);
      ctx.scale(.86, .86);
    }
    for (let i = 0; i < 5; i++) {
      ctx.rotate(tau / 5);
      if (enamel) {
        path(ctx, petal, silk(ctx, 0, -.98, 0, -.12,
          ["#ffc3b4", "#f26887", "#a02362", "#67184b"]), "#ffdb85", .086);
        path(ctx, "M-.28 -.63Q-.17 -.95 .14 -.83Q-.11 -.78 -.28 -.63", "#fff6d8");
      } else {
        path(ctx, petal, gold);
        path(ctx, "M-.09 -.23Q-.16 -.65 0 -.77Q.13 -.61 .06 -.31Z", "#9c3361");
      }
    }
    bead(ctx, 0, 0, .27, "#ffed94", "#ae4422", .063);
    bead(ctx, -.07, -.1, .094, "#fffde7");
    ctx.restore();
  }

  function fastening(ctx) {
    const metal = silk(ctx, -6, 11, 5, 26, ["#ae4925", "#fff7b8", "#d78127", "#fff0a6"]);
    path(ctx, "M-12 6Q-16 14 -12 22Q0 27 13 21Q15 16 11 7Z", metal, ink, 1.9);
    path(ctx, "M-11 16Q0 22 12 16", null, "#bd6529", 1.5);
    plum(ctx, 0, 0, 17.5, -.05, true);
    path(ctx, "M-15 -6Q-11 -15 -3 -16L-8 -13Z", "#ffffda");
    bead(ctx, 0, 22, 5.2, silk(ctx,-3,18,3,26,["#b6ffe1","#199d92","#0a3b53"]), "#65302e", 1.5);
    bead(ctx, -1.5, 20.5, 1.55, "#fff8cf");
  }

  // Equal-length spans keep the cloth from stretching as the lower folds lag.
  function drape(track, f, t, name, near) {
    const [x, y, roll] = track[f];
    const gift = name === "gift";
    const age = f - 23;
    // Each bridge is an independent return to rest in a shared movie.
    const first = name === "bridge" ? f - f % bridgeSize : 0;
    const last = name === "bridge" ? first + bridgeSize - 1 : track.length - 1;
    // Clear delayed head movement at all joins, including both pet loop seams.
    const seam = name === "pet" ? Math.min(Math.abs(24 - f), Math.abs(60 - f)) : Infinity;
    const follow = ease(Math.min(seam, last - f) / 7);
    const opening = gift ? ease((age - (near ? 1 : 3)) / 16) : 1;
    const length = (near ? 121 : 96) * (.08 + .92 * opening);
    const n = 20;
    const row = [];
    let cx = near ? -3 : 3;
    let cy = 13;
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      const lag = Math.round((near ? 7 : 5) * u);
      const earlier = track[Math.max(first, f - lag)];
      const drag = Math.max(-9, Math.min(9, .44 * (x - earlier[0]) + .12 * (earlier[1] - y)));
      const wave = t * tau / 5 - u * 1.45 + (near ? 0 : .64);
      const gust = (1.9 * Math.sin(wave) + 1.25 * Math.sin(wave * 5 / 3)) * u;
      const travel = Math.max(0, age - 3 - (near ? 7 : 5) * u);
      // The ferrule restrains the short fold from rebounding into the cheek.
      const recoil = gift ? 62 * Math.cos(travel * .21) * Math.exp(-travel * .08) * follow : 0;
      const swing = !near && recoil < 0 ? recoil * ease(u / .68) : recoil;
      const curl = (near ? 13 : -11) + (near ? 10 : -8) * Math.cos(u * tau - .54);
      const a = rad * (curl + gust + swing + roll * (1 - .64 * u) + follow * (drag + (earlier[2] - roll) * u));
      const sn = Math.sin(a), cs = Math.cos(a);
      const w = (near ? 21 : 16.5) * (.4 + .6 * ease(u * 2.5)) *
        (.65 + .35 * opening) * (1 + .07 * Math.sin(6.7 * u + .52 * Math.sin(wave)));
      // Half-step on either side of a cross section.
      const step = length / (2 * n);
      if (i) { cx -= sn * step; cy += cs * step; }
      row.push({ x: cx, y: cy, w, a, sn, cs });
      cx -= sn * step;
      cy += cs * step;
    }
    return {row, opening};
  }

  function streamer(ctx, cloth, near) {
    const {row, opening} = cloth;
    const n = row.length - 1;
    const last = row[n];
    const body = new Path2D();
    const hem = new Path2D();
    // A single cut, including the notch, carries both selvedges.
    for (const [p, inset] of [[body, 0], [hem, 3]]) {
      for (const side of [-1, 1]) {
        for (let i = 0; i < row.length; i++) {
          const r = row[side < 0 ? i : row.length - 1 - i];
          const end = (side < 0 ? i === row.length - 1 : i === 0) ? inset * 1.7 : 0;
          const v = (r.w - inset) * side;
          const x = r.x + r.cs * v + r.sn * end;
          const y = r.y + r.sn * v - r.cs * end;
          if (side < 0 && i === 0) p.moveTo(x, y);
          else p.lineTo(x, y);
        }
        if (side < 0) {
          const notch = (near ? 15 : 12) * opening + inset * 1.28;
          p.lineTo(last.x + last.sn * notch, last.y - last.cs * notch);
        }
      }
      p.closePath();
    }

    ctx.save();
    ctx.translate(2.5, near ? 4 : 2.5);
    path(ctx, body, "rgba(71,10,24,.34)", "rgba(91,27,25,.14)", 3.6);
    ctx.restore();
    const gold = silk(ctx,0,12,last.x,last.y,["#a54829","#ffcb66","#fff6ad","#d77930","#ffdd74"]);
    path(ctx, body, gold, ink, 2);
    ctx.save();
    ctx.clip(hem);
    path(ctx, hem, silk(ctx,0,13,last.x,last.y,near
      ? ["#471533","#943870","#ca6ead","#9e327c","#672060","#ae418b","#64214d"]
      : ["#370d2a","#6d2454","#a94a86","#541439","#922c68"]));

    // Pleats and specular ridges follow the same cross sections as the embroidery.
    function fold(lo, hi, color) {
      const s = new Path2D();
      row.forEach((r,i) => {
        const v = r.w * lo(i / n);
        s.lineTo(r.x + r.cs * v, r.y + r.sn * v);
      });
      for (let i = n; i >= 0; i--) {
        const r = row[i];
        const v = r.w * hi(i / n);
        s.lineTo(r.x + r.cs * v, r.y + r.sn * v);
      }
      s.closePath();
      path(ctx,s,color);
    }
    fold(() => -.77, u => -.63 + .1 * Math.cos(9*u), "#ffc9d96b");
    fold(u => .74 - .48 * (1-u)**3, () => 1, "#470e4085");
    fold(u => .23 - .85*u, u => .23 - .85*u + .17*Math.sin(6.28*u), "#ffd2ff3a");
    fold(() => -.46, u => -.46 + .21*(1-u)**4, "#481240bc");
    fold(() => -.06, u => -.06 + .05 * Math.sin(2.7*u), "#ffd8df42");
    const crease = near ? .29 : .44;
    const glint = (u) => Math.exp(-((u - crease)**2) * 53);
    fold(() => -.08, u => -.08 + .44 * glint(u), "#ffdaff2c");
    if (opening > .36) {
      ctx.globalAlpha *= ease((opening - .36) / .48);
      for (const [k, x, size] of near ? [[7,-3,5.1],[12,3.1,10.6],[16,-4,4.5]] : [[13,1,7]]) {
        const r = row[k];
        plum(ctx, r.x + r.cs * x, r.y + r.sn * x, size, r.a + .3 * k);
      }
      if (near) {
        const r = row[12];
        ctx.save();
        ctx.translate(r.x, r.y);
        ctx.rotate(r.a);
        ctx.scale(1,opening);
        path(ctx,"M-10 24Q-12 14 -3 8M-8 13Q-10 3 -5 -7M8 -9Q8 -22 -1 -25",null,"#ffca73",1.4);
        path(ctx,"M-7 14Q-3 11 2 14Q-3 19 -7 14M-8 2Q-15 -4 -11 -10Q-6 -6 -8 2M7 -16Q10 -23 13 -23Q13 -18 7 -16","#f9b965");
        bead(ctx, 9, 19, 1.5, "#ffe797");
        bead(ctx, -10, -20, 1.55, "#ffd571");
        ctx.restore();
      }
    }
    ctx.restore();
    path(ctx, hem, null, "#651c3d", 1);
  }

  window.drawRibbon = function drawRibbon(ctx, name, f, t = f / 30) {
    const track = name === "bridge" ? window.LionBridge?.track : window.LionTracks?.[name];
    const gift = name === "gift";
    if (!track?.[f] || (gift && f < 23)) return;
    const [x, y, angle] = track[f];
    ctx.save();
    ctx.lineCap = ctx.lineJoin = "round";
    ctx.translate(x, y);
    const pop = gift ? Math.min(1, (f - 22) / 6) : 1;
    ctx.rotate(angle * rad);
    const loop = "M-4 -11C-6 -21 2 -28 9 -23Q17 -18 7 -9";
    path(ctx, loop, null, ink, 5.5);
    path(ctx, loop, null, "#f3b359", 3.1);
    bead(ctx, 7, -24, 3.4, "#f4ae44", ink, 1.4);
    bead(ctx, 6.5, -25, 1.5, "#fff6c5");
    ctx.rotate(-angle * rad);
    ctx.save();
    ctx.translate(2, 3);
    bead(ctx,0,0,18.8 * Math.sqrt(pop),"rgba(68,13,24,.38)");
    ctx.restore();
    if (!gift || f >= 26) {
      streamer(ctx, drape(track, f, t, name, false), false);
      streamer(ctx, drape(track, f, t, name, true), true);
    }
    ctx.rotate(angle * rad);
    const scale = 1 + 2.2 * (pop - 1) ** 3 + 1.2 * (pop - 1) ** 2;
    ctx.scale(scale,scale);
    fastening(ctx);
    ctx.restore();
  };
})();
