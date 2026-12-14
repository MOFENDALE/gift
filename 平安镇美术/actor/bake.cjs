// 《雪夜归狮》独立透明演员，30 fps。原工程只读，运行端只取 PNG 和 motion.js。
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const { compileFunction } = require('node:vm')
const { createRequire } = require('node:module')
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const sharp = require('sharp')

const repo = path.resolve(__dirname, '../..')
const mp = path.join(repo, '醒狮拜年小程序')
const sceneFile = path.join(mp, 'miniprogram/pages/bainian/scene.js')
// 仅在烘焙进程中取出画头、绣袖、下颌等分层函数；不改小程序的公开接口。
const scene = compileFunction(fs.readFileSync(sceneFile, 'utf8') + `
  return { drawHead, drawLayer, drawTail, ribbon, leg, polygon, drawEyes,
    PAW_SIDE, PAW_FAR, PAW_REAR, PAW_SHADE, PAW_ROLL, FACE_TURNS }`,
  ['require', 'module'], { filename: sceneFile })(createRequire(sceneFile), {})
const SIZE = 192, COLS = 10, SCALE = 4 / 3, SS = 3, BORDER = 12
const footTypes = [scene.PAW_SIDE, scene.PAW_FAR, scene.PAW_REAR, scene.PAW_SHADE]
const rest = [-44, -20, 43, 17] // 近掌、远掌、近后、远后；相对 6 秒站位，图集像素
const floor = [-2, -11, -2, -10]
const {sin, cos, PI, round} = Math
const rad = PI / 180
function ease(f, a, b) {
  const k = Math.max(0, Math.min(1, (f - a) / (b - a)))
  return k * k * (3 - 2 * k)
}
function pulse(f,a,b,c) { return ease(f,a,b) - ease(f,b,c) }

// 手排的姿势稿。x 为旅程偏移（图集像素）；头/肩/胯在 scene.js 原画坐标中，顺时针为正。
// 眼神：-1 看左下，0 看前，1 望门。眼睑 0~6，负数取笑眼。
//    帧   x    头x   y  角   肩x   y   胯x  y   尾根   耳   颌   睑  眼
const cues = [
  [180,  0,     0,  1,  0,    0,  0,    0, 0,   .04,  0,  0,    0, 0],
  [183,  0,     0,  2, -1,    0,  1,    0, 0,   .02, .35,-.1,   0,-.7],
  [186,  0,    -2,  3, -3,   -1,  1,    0, 0,  -.09,-.1, -.26,  0,-1],
  [192,  0,    -5,  7, -8,   -2,  3,    0, 0,  -.26, .05,-.3,   0,-1],
  [199,  0,    -5,  8, -9,   -2,  4,    1, 0,  -.18,  0, -.38,  0,-1],
  [204,  0,    -4,  6, -3,   -1,  3,    2, 1,  -.04, .16,-.17,  0,-1],
  [208,  0,    -3,  3,  5,    0,  1,    2, 1,   .08, .24, .05,  0,-1],
  [212,  0,    -4,  4,  6,   -1,  1,    1, 0,   .17, .1,  .1,   0,-1],
  [216,  1,    -2,  6,  2,    0,  4,    2, 1,   .28,-.05,-.08,  1,-1],
  [221,  5,     1, 12, -6,    1,  9,    3, 6,   .48,-.25,-.47,  2,-1],
  [225,  6,     2, 14, -7,    2, 11,    3, 8,   .47,-.25,-.48,  2,-1],
  [227,  3,     0, 11, -5,    0,  9,    2, 6,   .3, -.14,-.27,  1,-1],
  [230,-15,    -5,  0, -1,   -4, -2,    3, 1,  -.02, .06, .16,  0,-1],
  [233,-35,    -8, -1, -4,   -6, -3,    3,-4,  -.21, .24, .35,  0,-1],
  [236,-51,    -9,  5, -7,   -6,  2,    1,-6,  -.49, .12, .28,  0,-1],
  [238,-60,    -9, 10, -9,   -6,  5,    0,-4,  -.58,-.01, .02,  1,-1],
  [240,-65,   -10, 15,-11,   -6, 11,   -1,-1,  -.61,-.21,-.3,   4,-1],
  [243,-67,   -10, 19,-11,   -5, 15,   -1, 4,  -.42,-.35,-.74,  6,-1],
  [246,-66,   -10, 17,-10,   -5, 13,    0, 6,   .16,-.31,-.88,  3,-1],
  [249,-65,    -9, 16, -8,   -4, 12,    0, 5,   .29,-.18,-.8,   0,-1],
  [252,-65,    -8, 16, -7,   -4, 12,    0, 5,    .2, .1, -.74,  0, 0],
  [256,-65,    -6, 13, -3,   -3, 11,    1, 5,  -.02, .24,-.2,   0, 0],
  [260,-65,    -3, 11,  3,   -1, 10,    1, 5,  -.13, .08,  0,   0, 0],
  [264,-65,    -2, 11,  4,    0, 10,    1, 5,  -.13,  0,   0,   0, 0],
  [267,-65,    -2, 12,  5,    0, 11,    1, 6,  -.12,  0,   0,  -6, 0],
  [270,-65,    -2, 13,  5,    0, 11,    1, 6,  -.15,  0,   0,  -6, 0],
  [274,-65,    -2, 12,  5,    0, 11,    1, 6,  -.11,  0,   0,  -1, 0],
  [276,-65,    -2, 12,  5,    0, 11,    1, 6,  -.14, .45,  0,   0, 0],
  [279,-65,    -3, 12,  4,    0, 11,    1, 6,  -.28,-.22,  0,   0, 1],
  [282,-65,    -4, 11,  0,   -1, 10,    1, 6,  -.31, .12,  0,   0, 1],
  [287,-65,    -6,  8, -4,   -2,  9,    1, 6,  -.12, .21, .1,   0, 1],
  [291,-65,    -5,  6,  0,   -2,  8,    1, 6,   .17, .12, .3,   0, 1],
  [296,-65,    -3,  2,  6,   -1,  5,    1, 5,   .23, .12, .4,   0, 1],
  [302,-65,    -2, -1,  9,    0,  1,    0, 3,   .11, .09, .37,  0, 1],
  [311,-65,    -1, -5, 13,    1, -3,    0, 1,  -.06, .07, .33,  0, 1],
  [318,-65,    -1, -6, 13,    1, -4,    0, 0,   .04, .2,  .35,  0, 1],
  [324,-65,    -1, -5, 12,    1, -3,    0, 0,    .1, .12, .3,   0, 1],
  [335,-65,    -1, -5, 12,    1, -3,    0, 0,    .1, .12, .3,   0, 1],
  [338,-65,    -1, -4, 12,    1, -2,    0, 0,   .07, .17, .26,  6, 1],
  [339,-65,    -1, -4, 12,    1, -2,    0, 0,   .05, .17, .26,  6, 1],
  [343,-65,    -1, -5, 13,    1, -3,    0, 0,  -.03, .08, .33,  0, 1],
  [351,-65,    -1, -6, 13,    1, -3,    0, 0,  -.09, .08, .35,  0, 1],
  [359,-65,    -1, -6, 13,    1, -3,    0, 0,  -.08, .08, .35,  0, 1]
]

// 以相邻关键姿势的共同方向定切线；停顿和换向处速度归零。
function sample(keys, f) {
  if (f <= keys[0][0]) return keys[0].slice(1)
  if (f >= keys.at(-1)[0]) return keys.at(-1).slice(1)
  const i = keys.findIndex(k => k[0] > f)
  const a = keys[i-1], b = keys[i], dt = b[0]-a[0], u = (f-a[0])/dt
  return a.map((value, k) => {
    const v = (b[k]-value)/dt
    function tangent(x, y) {
      if (!x || !y) return 0
      const w = (y[k]-x[k])/(y[0]-x[0])
      return v*w > 0 ? 2*v*w/(v+w) : 0
    }
    const inT = tangent(keys[i-2],a), outT = tangent(b,keys[i+1])
    return value + dt * (v*u*u*(3-2*u) + u*(1-u)*(inT*(1-u)-outT*u))
  }).slice(1)
}

// 每次落脚都是一个绝对脚印。先收后足再探前掌，冲程不拿身体位移当腿的位移。
const launch = [
  [[200,-44,0,0],[205,-49,11,14],[211,-64,22,16],[214,-62,19,12],[219,-48,6,4],[222,-43,0,0],
    [226,-43,0,0],[229,-62,16,16],[232,-94,25,14],[235,-119,16,8],[238,-125,0,0],
    [287,-125,0,0],[292,-117,9,-10],[296,-109,0,0]],
  [[228,-20,0,0],[231,-33,10,8],[235,-69,17,12],[240,-89,0,0]],
  [[230,43,0,0],[233,39,9,-16],[237,17,19,-22],[241,-8,14,-12],[245,-14,0,0]],
  [[229,17,0,0],[233,5,10,-19],[237,-20,16,-14],[243,-45,0,0]]
]
function walkX(t) { return t<=70 ? 240-3*t : .075*Math.max(0,90-t)**2 }
function walkFoot(t,i) {
  const contact = [0,10,-4,6][i]
  const start = contact + 20*Math.floor((t-contact)/20)
  const step = t-start-12
  const landing = time => (time>=76 ? 0 : round(walkX(time+6))) + rest[i]
  const here = landing(start), next = landing(start+20)
  if (step<=0 || here===next) return [here,0,0]
  const amount = Math.min(1, (here-next)/30)
  return [here+(next-here)*ease(step,0,8),sin(PI*step/8)*(i<2 ? 12:9)*amount,
    -sin(PI*step/4)*(i<2 ? 14:12)*amount]
}
function poseAt(f) {
  const t=f-90
  if (f>=180) return sample(cues,f)
  const phase=PI*t/10, walk=1-ease(t,70,90)
  const press = sin(2*phase)*walk, follow = sin(2*phase-1)*walk
  const peek = pulse(t,25,43,61)
  return [walkX(t),sin(phase)*1.4*walk,1+3.2*follow-4*peek, 3.8*cos(phase)*walk+5*peek,
    -.6*cos(phase)*walk, 2.6*press, .7*cos(phase)*walk, -1.9*follow,
    .04+.18*sin(phase-.6)*walk, .12*sin(phase+.5)*walk+.18*peek,
    .09*follow+.2*peek, 6*pulse(t,49,52,56), 0]
}

// 眼眶不浮动。保留原下眼缘，虹膜贴着眶内移向绣球或门框。
function gazeLayer(art, gaze, light) {
  if (!gaze && !light) return art.gaze
  const c = createCanvas(132,48), g = c.getContext('2d')
  g.translate(-15,-36)
  g.imageSmoothingEnabled = false
  const dy = round((gaze>0 ? -1 : -4)*gaze)
  for (const [x,y,w,h,edge] of [
    [30,50,13,20,[[29,57],[31,53],[35,51],[41,52],[44,57],[44,65],[41,69],[35,69],[31,67],[29,64]]],
    [82,55,18,21,[[82,60],[87,55],[93,53],[97,54],[101,58],[102,63],[101,68],[98,72],[92,75],[86,73],[82,69]]]
  ]) {
    g.save()
    scene.polygon(g, edge, '#e1cfbc')
    g.clip()
    const px=x-(x<50 ? 2:1)-(gaze>0 ? 1:0), py=y+dy
    g.drawImage(art.gaze,x-15,y-36,w,h,px,py,w+1,h)
    if (light) {
      g.fillStyle='#ffc04c'; g.fillRect(px+3,py+h-8,4,3)
      g.fillStyle='#fff3ae'; g.fillRect(px+3,py+h-8,2,2)
    }
    g.restore()
  }
  return c
}

// 从侧身过桥到看身边人，再回到朝门的斜正面。正脸绒耳分别绕耳根转。
function face(ctx,art,p,f) {
  const opening = [2,19,10,20,11]
  const side=f<124 ? opening[round(ease(f,105,124)*4)] : null
  const front=round(8*(ease(f,254,262)-ease(f,279,288)))
  const k = side ?? scene.FACE_TURNS[front]
  const x=p.headX-.8*front, y=p.headY
  if (side===null && !front) {
    // 压肩时近耳向外翻，露出冠底；底色在耳与下颌之后，不能盖掉活动纹样。
    ctx.save()
    ctx.translate(x+49,y+71)
    ctx.rotate(p.turn)
    ctx.translate(-49,-71)
    ctx.scale(1/1.5,1/1.5)
    scene.polygon(ctx,[[16,47],[32,39],[55,25],[75,18],[103,25],[114,37],[123,61],[91,81],[30,73]],'#a9352e')
    scene.polygon(ctx,[[26,82],[93,82],[98,98],[68,96],[39,96]],'#56222a')
    ctx.restore()
    const layers=p.gaze ? {...art,gaze:gazeLayer(art,p.focus,f>=301)} : art
    scene.drawHead(ctx,layers,p)
  } else {
    ctx.save()
    ctx.translate(x+49,y+71)
    ctx.rotate(p.turn)
    ctx.translate(-49,-71)
    if (front===8) {
      // 正脸的顶冠、腮和上颌与转身末格共用位置，越过门响再回头。
      const top=2*168, sy=2*186
      scene.polygon(ctx,[[17,32],[26,21],[43,17],[51,10],[61,10],[69,17],[86,21],[95,32],[87,44],[25,44]],'#a63328')
      const ears=[[0,0,55,65,45,53],[113,0,55,65,123,53]]
      for (const [u,v,w,h,cx,cy] of ears) {
        ctx.save()
        ctx.translate(cx/1.5,cy/1.5)
        ctx.rotate(p.ear*(u ? -.5 : .5))
        ctx.drawImage(art.turns,top+u,sy+v,w,h,(u-cx)/1.5,(v-cy)/1.5,w/1.5,h/1.5)
        ctx.restore()
      }
      ctx.save()
      scene.polygon(ctx,[[0,40],[21,29],[39,21],[42,0],[70,0],[73,21],[91,29],[112,40],[112,123],[0,123]],'transparent')
      ctx.clip()
      scene.drawLayer(ctx,art.turns,0,0,0,0,0,k)
      ctx.restore()
      // 扑空后瞥向画左。眼睑仍在原铰点，瞳孔不能跟眨眼一起向上跑。
      if (f<267) {
        ctx.drawImage(art.gaze,0,48,132,48,7,24,88,32)
      }
      scene.drawEyes(ctx,art,{...p, gaze:p.listening ? 1 : 0},true)
    } else scene.drawLayer(ctx,art.turns,0,0,0,0,0,k)
    ctx.restore()
  }
  const [u,v]=side===null ? [42+14*front/8,44] : [31+11*ease(f,105,124),44]
  return [round((x+49+(u-49)*cos(p.turn)-(v-71)*sin(p.turn)-58)*SCALE),
    round((y+71+(u-49)*sin(p.turn)+(v-71)*cos(p.turn)-121)*SCALE)]
}

// 金线沿绦边，不把整个结缩放成甩尾。绦尖晚于绳结追上刹车。
function tie(ctx,art,f,x,y,swing) {
  ctx.save()
  ctx.translate(x+85,y+81)
  ctx.rotate(swing*.42)
  const wind = .5*ease(178-f,0,16) + .14*sin((f-93)/13)
  const flight = pulse(f,226,235,243) - .86*pulse(f,238,247,257)
  const lag = pulse(f,231,240,249) - .78*pulse(f,243,251,267)
  const dx = 7*wind + 10*flight, tip = 14*wind + 13*lag
  for (const side of [-1,1]) {
    const b=3*side, u=7*side+dx, v=6*side+tip, end=24+side*2-7*Math.abs(lag)-5*wind
    scene.polygon(ctx,[[b-2,2],[u-2,11],[v-3,end],[v,end-2],[v+2,end+1],[u+2,11],[b+2,2]],'#432836')
    scene.polygon(ctx,[[b-1,2],[u-1,11],[v-2,end-2],[v,end-3],[v+1,end-1],[u+1,11],[b+1,2]],side===1 ? '#24baa2':'#148574')
    scene.polygon(ctx,[[u+1,11],[v+1,end-2],[v+2,end],[u+2,11]],'#ffca55')
  }
  scene.ribbon(ctx,art,0,0,swing*.35,0,Infinity,.86)
  ctx.restore()
}

function draw(art,f) {
  const c = createCanvas((SIZE+2*BORDER)*SS,(SIZE+2*BORDER)*SS), ctx = c.getContext('2d')
  ctx.imageSmoothingEnabled = false
  const [travel,headX,headY,deg,sx,sy,hx,hy,tail,ear,jaw,lid,gaze] = poseAt(f)
  const xOffset=round(travel), turn=deg*rad
  const feet=rest.map((_,i) => f<180 ? walkFoot(f-90,i) : sample(launch[i],f))
  const trail = [tail,...[2,4,6].map(delay => poseAt(f-delay)[9])]
  const swing = -.26*(trail[0]-trail[3]) + (poseAt(f-3)[2]-headX)*-.046 +
    .44*pulse(f,237,243,249) - .26*pulse(f,243,250,260)
  const spine={tail:trail, flutter:(tail-trail[2])*1.45+swing}
  const p={x:0,y:0,headX,headY,turn,ear,jaw,swing,spine,blink:Math.abs(lid)/6, smile:lid<0,
    gaze:gaze===0 ? 0:.25, focus:gaze, listening:f>=277}
  ctx.scale(SS,SS)
  ctx.translate(BORDER+SIZE/2,BORDER+SIZE)
  ctx.scale(SCALE,SCALE)
  ctx.translate(-58,-121)
  const roots=[[32+sx,83+sy],[50+sx,83+sy],[87+hx,91+hy],[74+hx,88+hy]]
  function limb(i) {
    const [x,lift,tilt]=feet[i]
    const flipWrist = i===0 && (f>=207 && f<=214)
    // 各掌原格内的透明余白不同；支撑相按脚底而不是图格底对齐。
    const toe = [3.5,2.83,4.17,3.5][i]
    const xx=58+(round(x)-xOffset)/SCALE, yy=121+(floor[i]-lift)/SCALE-toe
    scene.leg(ctx,art,...roots[i],xx,yy,tilt*rad,flipWrist?scene.PAW_ROLL:footTypes[i],
      i<2 ? 6+2*pulse(f,238,244,256) : -6)
  }
  limb(3); limb(2); limb(1)
  scene.drawTail(ctx,art,p,hx,hy,(hy-sy)*.009)
  ctx.save()
  ctx.translate(87+hx,87+hy)
  ctx.transform(1+(hx-sx)/52,(hy-sy)/52,0,1-Math.max(0,sy,hy)*.017,0,0)
  scene.drawLayer(ctx,art.body,-87,-87,87,87,0,0,spine.flutter)
  ctx.restore()
  tie(ctx,art,f,hx,hy,swing)
  limb(0)
  const facePos = face(ctx,art,p,f)
  const image=c.data()
  // 始终在加边的台面上先画；落脚、冠顶和尾尖都不能裁到邻格。
  const lo=SS*BORDER, hi=SS*(SIZE+BORDER)
  for (let y=0; y<c.height;y++) {
    for (let x=0;x<c.width;x++) {
      if (x>=lo && x<hi && y>=lo && y<hi) continue
      if (image[(y*c.width+x)*4+3]) throw new Error(`F${f} 越界 ${x/SS-BORDER},${y/SS-BORDER}`)
    }
  }
  // Canvas 数据已乘透明度，按面积还原像素色。直接按 RGBA 缩小会给白绒加黑边。
  const raw = Buffer.alloc(SIZE*SIZE*4)
  for (let y=0; y<SIZE; y++) for (let x=0; x<SIZE; x++) {
    let a=0, r=0, g=0, b=0
    for (let v=0;v<SS;v++) {
      let i=((lo+y*SS+v)*c.width+lo+x*SS)*4
      for (let u=0;u<SS;u++,i+=4) {
        r+=image[i]; g+=image[i+1]; b+=image[i+2]; a+=image[i+3]
      }
    }
    if (a<128*SS*SS) continue
    const i=(y*SIZE+x)*4
    raw[i]=round(r*255/a); raw[i+1]=round(g*255/a); raw[i+2]=round(b*255/a); raw[i+3]=255
  }
  return {raw,xOffset,feet,facePos}
}

// 修绘局部仅在副本里进行。原左耳图格与顶球左边缘重叠，歪头时会带出一粒悬空红点。
function retouch(art) {
  function edit(name) {
    const im=art[name], c=createCanvas(im.width,im.height)
    const g=c.getContext('2d')
    g.drawImage(im,0,0)
    art[name]=c
    return g
  }
  const details=edit('details')
  const ball=details.getImageData(53,0,29,23)
  details.clearRect(53,0,29,23)
  details.putImageData(ball,58,0)
  details.clearRect(82,0,5,23)
  const face=edit('head')
  face.clearRect(51,0,26,16)
  face.clearRect(28,9,8,6)
  // 侧掌母版是悬挂的斜掌。铺开掌垫，让趾尖和掌根一起着地，不能只剩两像素受力。
  const parts=edit('parts')
  for (let col=3;col<=32;col++) {
    const x=338+col, strip=parts.getImageData(x,188,1,34)
    let end=34
    while (end && !strip.data[end*4-1]) end--
    const shift=Math.max(-2,Math.min(3,31-end))
    parts.clearRect(x,188,1,34)
    parts.putImageData(strip,x,188+shift)
  }
  // 远掌相对受光近掌降一阶，走到交叉位仍读得出前后。
  parts.globalCompositeOperation='source-atop'
  parts.fillStyle='rgba(63,26,52,.24)'
  parts.fillRect(381,188,40,32)
}

// 行走、出击、接重、回望都逐帧。歪头、呼吸段以 2~4 帧一拍；定神时停住，只眨一次眼。
function held(f) {
  if (f>=181 && f<225) return f%2===0
  if (f<=267) return false
  if (f<270) return true
  if (f<=288) return false
  if (f<=302) return f%2!==0
  return ![305,308,311,314,318,321,324,330,335,336,337,338,339,340,341,343,347,351].includes(f)
}

async function main() {
  const art = {}
  for (const name of ['parts','details','body','turns','eyes','head','gaze','festival']) {
    const root = ['body','turns'].includes(name) ? 'tools/poses/original' : 'miniprogram/assets'
    art[name] = await loadImage(path.join(mp,root,name+'.png'))
  }
  for (const keys of [cues,...launch]) {
    assert(keys.every((key,i)=>key.length===keys[0].length && (!i || keys[i-1][0]<key[0])))
  }
  retouch(art)
  const frames=Array(90).fill(null), sheets=[]
  let n=0
  const keys=[90,105,115,130,160,180,192,211,225,233,238,243,250,259,267,278,287,301,324,338,351]
  for (let f=90;f<360;f++) {
    if (held(f)) {
      // 保持姿势必须同时保持脚印，躯干仍移动的格不可省略。
      assert.equal(round(poseAt(f)[0]),frames.at(-1)[2],`F${f} 滑步`)
      frames.push(frames.at(-1))
      continue
    }
    const {raw,xOffset,feet,facePos}=draw(art,f)
    if (f>=238 && f<=287) assert.deepEqual(feet[0],[-125,0,0])
    const page=Math.floor(n/(COLS*COLS)), cell=n%(COLS*COLS)
    sheets[page] ??= []
    sheets[page].push({input:raw,raw:{width:SIZE,height:SIZE,channels:4},top:Math.floor(cell/COLS)*SIZE,left:cell%COLS*SIZE})
    frames.push([page,cell,xOffset,0]); n++
    if (keys.includes(f)) {
      console.log(f,xOffset,facePos,feet.map(([x,h],i)=>[round(x),round(floor[i]-h)]))
    }
  }
  console.log('Cells',n)
  assert.equal(sheets.length,2)
  assert.equal(frames.length,360)
  assert.deepEqual([90,180,238,324].map(f=>frames[f][2]),[240,0,-60,-65])
  for (const [i,sheet] of sheets.entries()) {
    const target=path.join(__dirname,`lion${i}.png`)
    const width=SIZE*COLS, height=SIZE*Math.ceil(sheet.length/COLS)
    assert(Math.max(width,height)<=2048)
    const info=await sharp({create:{width,height,channels:4,background:'#00000000'}})
      .composite(sheet).png({palette:true,colours:208,effort:6,dither:0,compressionLevel:9}).toFile(target)
    console.log(target,width,height,info.size)
  }
  fs.writeFileSync(path.join(__dirname,'motion.js'),`module.exports = { size: ${SIZE}, cols: ${COLS}, frames: [\n`+
    Array.from({length:36},(_,i)=>'  '+JSON.stringify(frames.slice(i*10,i*10+10)).slice(1,-1)).join(',\n')+'\n] }\n')
}
main().catch(err=>{console.error(err);process.exitCode=1})
