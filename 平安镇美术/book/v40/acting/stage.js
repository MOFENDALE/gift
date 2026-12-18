// 一张纸 1600 × 1000。分镜位移只在这里施加一次；局部放大也使用同一变换。
(() => {
  'use strict';
  function marks(p) {
    if (Math.abs(p.yaw)>2) {
      const angle = Math.sign(p.yaw)*(4-Math.abs(p.yaw));
      return rearFeet(angle,Math.min(1,Math.max(0,(1-angle)/2)));
    }
    const feet = lionFeet(p);
    if (p.yaw<0) {
      for (const key of ['near','far','hind','back','head']) feet[key].x=1000-feet[key].x;
    }
    return feet;
  }
  function shade(g,x,y,w,h,alpha) {
    if (alpha<=0) return;
    g.save();
    g.translate(x,y);
    g.scale(w,h);
    const ink=g.createRadialGradient(0,0,0,0,0,1);
    ink.addColorStop(0,`rgba(103,53,23,${alpha})`);
    ink.addColorStop(.5,`rgba(139,70,31,${alpha*.63})`);
    ink.addColorStop(1,'rgba(166,102,49,0)');
    g.fillStyle=ink;
    g.fillRect(-1,-1,2,2);
    g.restore();
  }
  function shadow(g,feet,p) {
    const pads=[feet.far,feet.back,feet.near,feet.hind];
    const mid=pads.reduce((sum,q)=>sum+q.x,0)/4;
    const ground=pads.reduce((sum,q)=>sum+q.y,0)/4;
    shade(g,mid,ground,415,93,.12+.07*p.lie);
    for (const {x,y,lift} of pads) {
      const height=Math.min(1,Math.max(0,lift/130));
      shade(g,x,y,109+18*height,24+22*height,.16*(1-height));
      shade(g,x,y,79,10,.4*Math.max(0,1-lift/14));
    }
  }
  function render(g,p,zoom=1,focus) {
    const feet=marks(p);
    const target=focus || {
      x:p.x+(feet.head.x-500)*p.scale,
      y:p.y+(feet.head.y-920+p.nod*1.47)*p.scale
    };
    g.save();
    try {
      const {width,height}=g.canvas;
      g.setTransform(width/1600,0,0,height/1000,0,0);
      g.clearRect(0,0,1600,1000);
      if (zoom!==1) {
        g.translate(800,500);
        g.scale(zoom,zoom);
        g.translate(-target.x,-target.y);
      }
      g.translate(p.x,p.y);
      g.scale(p.scale,p.scale);
      g.translate(-500,-920);
      shadow(g,feet,p);
      drawLion(g,p);
    } finally {g.restore()}
    return target;
  }
  globalThis.LionStage={render,marks};
})();
