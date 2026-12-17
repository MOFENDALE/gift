// Source coordinates are in the 192-square actor grid, not screen pixels.
const images = {}
function load(key, url) {
  const image = (images[key] = new Image())
  image.src = url
  return image.decode()
}
const actors = Promise.all(Array.from({ length: 8 }, (_, i) => load(i, `reel/${i}.webp`)))
const clamp = (x) => Math.max(0, Math.min(1, x))
function ease(x) {
  const s = clamp(x)
  return s * s * (3 - 2 * s)
}
function oval(g, x, y, w, h, color) {
  g.fillStyle = color
  g.beginPath()
  g.ellipse(x, y, w, h, 0, 0, Math.PI * 2)
  g.fill()
}
function actor(g, f, x, y, s, ribbon, age = 100) {
  const [, near, far, hind, back, rise, kx, ky] = score[f]
  g.save()
  g.translate(Math.round(x), Math.round(y))
  g.scale(s, s)
  oval(g, 0, -6, 78 - rise * 0.5, 10, '#140f2859')
  ;[near, far, hind, back].forEach((a, i) => {
    if (a !== null) oval(g, a, i % 2 ? -11 : -2, 16, 3, '#130d27a6')
  })
  g.translate(-96, -192 - rise)
  g.imageSmoothingEnabled = false
  const n = f % 60
  g.drawImage(
    images[Math.floor(f / 60)],
    (n % 10) * 192,
    Math.floor(n / 10) * 192,
    192,
    192,
    0,
    0,
    192,
    192,
  )
  if (ribbon) {
    g.translate(kx, ky)
    g.scale(1, ease(age / 10))
    for (const sign of [1, -1]) {
      for (let j = 0; j < (sign === 1 ? 38 : 43); j++) {
        const a = Math.round(
          sign * (2 + j * 0.26) +
            j *
              (0.33 +
                0.18 * Math.sin(f * 0.13 - j * 0.09) +
                0.09 * Math.sin((j - Math.min(age, 42)) * 0.15)),
        )
        g.fillStyle = '#671729'
        g.fillRect(a - 4, j, 9, 1)
        g.fillStyle = j === 32 || j === 35 ? '#fff0ac' : ribbon
        g.fillRect(a - 3, j, 7, 1)
        g.fillStyle = '#ffcc74'
        g.fillRect(a - 3, j, 1, 1)
      }
    }
    oval(g, 0, 0, 6, 6, '#7e3123')
    oval(g, 0, 0, 5, 5, '#ffd175')
    oval(g, 0, 0, 3, 3, ribbon)
  }
  g.restore()
}
function study(g, f) {
  g.fillStyle = '#273749'
  g.fillRect(0, 0, 540, 960)
  g.fillStyle = '#93a4ad'
  g.fillRect(0, 687, 540, 1)
  // Pan only while walking. The ground ticks move with the camera.
  const camera = Math.round(-score[f][0] * 1.35)
  for (let x = -400; x < 600; x += 40) g.fillRect(x + camera, 688, 1, 6)
  actor(g, f, 335 + score[f][0] * 2 + camera, 692, 2)
}
