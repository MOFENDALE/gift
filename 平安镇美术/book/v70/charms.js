;(() => {
  const gold = '#ffcf60', light = '#fff1ac', ruby = '#b01b1d', ink = '#671d16'
  let serial = 0
  const path = (d, fill = 'none', width = 3, stroke = ink) =>
    `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${width}"/>`
  const dot = (x,y,r,fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`
  const cord = (d, width = 6) => path(d,'none',width+3) + path(d,'none',width,'#e9281b') + path(d,'none',1.7,gold)
  const shine = d => path(d, 'none', 3, light)
  const flower = (x,y,size) =>
    `<g transform="translate(${x} ${y}) scale(${size})">` +
    [0,72,144,216,288].map(a=>`<ellipse rx="5" ry="7" cy="-7" fill="${light}" transform="rotate(${a})"/>`).join('') +
    dot(0,0,5,ruby) + dot(0,0,2,gold) + '</g>'
  function charm(name, meaning, base, paint) {
    return { name, meaning, get svg() {
      // 同一枝可挂多枚同款，内联 SVG 的颜料引用不能串到另一枚。
      const id = 'pingan' + ++serial
      const gradient = (key, a, b, c) =>
        `<radialGradient id="${id+key}" cx=".34" cy=".26" r=".76"><stop stop-color="${a}"/><stop offset=".53" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></radialGradient>`
      const red = `url(#${id}r)`, brass = `url(#${id}g)`, jade = `url(#${id}j)`
      return `<svg xmlns="http://www.w3.org/2000/svg" width="100" height="150" viewBox="0 0 100 150" role="img" aria-label="${name} · ${meaning}" stroke-linecap="round" stroke-linejoin="round"><defs>` +
        gradient('r','#ff8350','#ea291c','#920e20') +
        gradient('g','#fff8c6','#ffcb44','#d46512') +
        gradient('j','#88eed0','#2aab9e','#075665') + '</defs>' +
        cord('M50 0V39',3) + dot(50,19,6,ink) + dot(50,19,4.5,brass) +
        `<g transform="translate(50 ${base}) scale(1 ${(148-base)/48})">` +
        path('M0 -7Q-1 16 -12 43L-5 46 -1 39 -1 47 11 44Q5 29 4 10Z',red,2.5) +
        path('M0 18L-6 42M2 25L3 41','none',1.8,'#ff8d42') +
        dot(0,8,8,ink) + dot(0,8,6.5,brass) + dot(0,7,4,jade) +
        path('M-5 15H5','none',4, gold) + '</g>' +
        paint(red,brass,jade) + '</svg>'
    }}
  }
  window.charms = [
    charm('红灯笼','阖家团圆',99,(r,g) =>
      path('M31 37V28Q50 23 69 28V37M32 90V99Q50 104 68 99V90',g) +
      path('M30 34C0 39 -3 85 29 94Q50 99 71 94C103 85 100 39 70 34Q50 30 30 34Z',r,4) +
      path('M34 34C15 46 15 82 35 94M66 34C85 46 85 82 65 94M44 34Q33 65 44 94M56 34Q67 65 56 94','none',2.4,'#ffb549') +
      path('M19 40Q50 35 81 40M19 88Q50 93 81 88','none',3,gold) +
      shine('M17 56Q19 49 25 46') + flower(50,64,.93)),
    charm('福袋','福气盈门',105,(r,g,j) =>
      path('M36 47L23 28Q24 22 39 28Q52 17 60 28Q73 21 76 29L64 47C104 79 93 108 50 106C5 108 -3 79 36 47Z',r,4) +
      path('M38 46L28 31M62 46L69 31M38 50Q33 59 32 63M60 49L65 59','none',3,'#ff9e4b') +
      path('M30 42Q50 46 70 42L67 51Q50 54 33 51Z',g,2) +
      path('M64 48C78 23 96 48 64 48Q83 75 87 62','none',4,gold) +
      dot(65,47,6,j) + path('M50 55L72 77 50 99 28 77Z',g,2) +
      path('M50 60L67 77 50 94 33 77Z',ruby,0) + flower(50,77,.79) + shine('M16 80Q17 70 24 65')),
    charm('中国结','同心长久',109,(r,g,j) =>
      cord('M50 41C16 21 59 14 50 41L26 65C2 93 2 38 26 65L50 89C83 113 35 121 50 89L74 65C99 37 99 93 74 65Z',8) +
      cord('M30 84C17 71 58 47 60 39C68 22 85 42 73 51L44 80C38 86 34 92 30 84Z',9) +
      cord('M29 50C16 37 35 25 43 38L74 69C89 87 68 97 58 82Z',9) +
      cord('M34 72L59 47M65 73L53 85',9) +
      dot(50,62,10,ink) + dot(50,62,8,g) + dot(50,62,5,j)),
    charm('金元宝','财源广进',94,(r,g,j) =>
      cord('M25 54L50 24 75 54',4) +
      path('M8 48Q51 24 92 48L79 73 40 76Z','#b7550e') +
      path('M23 63C25 20 75 20 77 63L50 86Z',g,4) +
      shine('M34 49Q37 40 46 39') +
      path('M6 46Q49 84 94 46Q91 71 74 85L72 93Q50 99 28 93L26 85Q10 71 6 46Z',g,4) +
      path('M26 84Q50 92 74 84','none',3,'#c46213') + shine('M14 57Q29 69 48 70') +
      dot(50,75,9,ink)+dot(50,75,7,j)+dot(48,73,2,light)),
    charm('锦鲤','年年有余',103,(r,g,j) =>
      cord('M50 21L34 41M50 85V106',3) +
      path('M32 83Q9 71 5 103Q17 91 29 99Q34 118 56 112Q36 102 42 87Z',g) +
      path('M58 47Q91 29 94 57L76 54ZM59 79Q60 105 79 102L73 74Z',j) +
      path('M18 39C54 9 110 62 66 88Q48 99 28 93C69 67 19 76 18 39Z',r,4) +
      path('M20 39Q51 57 58 32Q47 27 37 31Z',light,0) +
      path('M29 61Q53 59 55 37M59 47Q67 60 74 48M53 58Q64 72 70 60M65 70Q73 77 79 64','none',2.6,gold) +
      path('M48 58Q19 59 19 80Q40 78 48 58Z',g,2) +
      dot(34,46,8,light)+dot(34,46,5,ink)+dot(32,44,2,'white') + shine('M42 90Q57 88 65 81')),
    charm('平安符','岁岁平安',104,(r,g,j) =>
      path('M21 46L36 28H64L79 46V101L50 108 21 101Z',j,4) +
      path('M27 48L39 34H61L73 48V96L50 101 27 96Z',r,3,gold) +
      path('M32 50L50 43 68 50 68 89 50 96 32 89Z',g,2) +
      path('M35 52L50 47 65 52 65 87 50 92 35 87Z',ruby,0) +
      path('M50 55L51 58M40 66V61H60V66M39 70H61M48 64L43 75Q53 78 59 84M56 70Q54 82 40 84','none',3.6,light) +
      cord('M50 38Q31 10 23 29Q20 43 50 38Q72 12 77 29Q78 40 50 38',4) + dot(50,37,6,g)),
    charm('如意','万事如意',106,(r,g,j) =>
      cord('M49 23L65 42M50 109L40 89',4) +
      path('M58 54C64 73 39 62 30 84Q8 76 11 95Q13 111 36 104Q49 107 47 91C48 78 83 85 77 52Z',g,4) +
      path('M61 55C72 78 45 64 33 91C20 81 8 102 32 100Q45 102 42 89C44 73 81 80 72 55Z',j,2) +
      path('M33 52C8 45 22 21 39 31C39 13 69 16 71 31C99 24 99 57 79 59Q60 77 33 52Z',g,4) +
      path('M37 47C20 45 24 29 41 37C45 20 64 21 66 39C92 27 91 54 74 53Q61 68 37 47Z',j,2) +
      flower(54,42,1) + cord('M42 73L53 84M47 70L58 80',4)),
    charm('小葫芦','福禄双全',108,(r,g,j) =>
      path('M48 38Q53 20 68 24','none',7,ink) +
      path('M48 38Q53 20 68 24','none',3,gold) +
      path('M52 32Q27 8 13 37Q37 47 52 32Z',j) + shine('M25 32L42 31') +
      path('M36 60C5 16 89 14 64 60C104 82 79 113 50 109C12 113 -1 76 36 60Z',g,4) +
      shine('M37 45Q39 35 48 35M25 85Q24 77 34 72') +
      path('M30 56Q50 61 69 55L71 65Q53 68 29 65Z',r) +
      cord('M66 62Q91 39 89 60Q86 66 66 62L88 83',5) +
      dot(66,61,6,j) + dot(52,86,14,ruby) + flower(52,86,.85))
  ]
  console.assert(window.charms.length === 8 && window.charms.every(c => c.meaning.length === 4))
})()
