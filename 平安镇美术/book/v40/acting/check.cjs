// 在完整画册内运行：只验动作谱和落点，不需要浏览器或 npm 包。
const assert=require('node:assert/strict');
require('../body/draw.js');
require('../rear/draw.js');
require('./score.js');
require('./stage.js');
const {clips,at,pose,fps,total,randomize}=LionActs;
const legs=['near','far','hind','back'];
const unit=['blink','smile','mouth','sit','lie','stretch','crouch','paw','run','phase','ribbon'];
assert.equal(fps,30);
assert.equal(clips.length,12);
assert.equal(total,60*fps);
for (const c of clips) {
  for (const [name,keys] of Object.entries(c.keys)) {
    assert.equal(keys.length%2,0,name);
    for (let i=0;i<keys.length;i+=2) {
      assert(i ? keys[i]>keys[i-2] : keys[i]===0,`${c.title} ${name} @${keys[i]}`);
      assert(keys[i]<c.frames && Number.isFinite(keys[i+1]));
    }
  }
}
let n=0, maxSlide=0, maxPivot=0, braced=0, maxRear=0;
for (let j=0;j<clips.length;j++) {
  let last;
  for (let f=0;f<clips[j].frames;f++) {
    const p=at(n++), tag=`${j+1}:F${f}`;
    assert.equal(p.frame,f);
    assert.equal(p.index,j);
    for (const k of unit) assert(p[k]>=0 && p[k]<=1,`${tag} ${k}`);
    for (const k of ['lookX','lookY','ear','ear2','breath']) assert(Math.abs(p[k])<=1,`${tag} ${k}`);
    for (const k of ['x','y','scale','nod','tilt','bounce']) assert(Number.isFinite(p[k]),`${tag} ${k}`);
    assert(Math.abs(p.headYaw-p.yaw)<=.45 && p.yaw*p.headYaw>=0,tag);
    if (j<9) assert.equal(p.ribbon,0,tag);
    if (j>9 || (j===9 && f>=52)) assert.equal(p.ribbon,1,tag);
    if (j===11) assert.equal(p.headYaw,0,tag);
    const marks=LionStage.marks(p), pos={};
    for (const k of [...legs,'head']) {
      const {x,y,lift}=marks[k];
      assert(Number.isFinite(x+y),`${tag} ${k}`);
      if (k==='head') continue;
      assert(Number.isFinite(lift) && lift>=-1e-8,`${tag} ${k}`);
      if ((j===7 || j===10) && lift<1e-8) {
        const X=p.x+p.scale*(x-500), Y=p.y+p.scale*(y-920);
        pos[k]={X,Y};
        if (last?.[k]) {
          const d=Math.hypot(X-last[k].X,Y-last[k].Y);
          if (j===7) {braced++; maxSlide=Math.max(maxSlide,d)}
          else if (f>30 && f<=86) maxRear=Math.max(maxRear,d);
          else maxPivot=Math.max(maxPivot,d);
        }
      }
    }
    // 转过正背，左右的物理脚互换近远名称，不是瞬移。
    last=j===10 && f===57 ? {near:pos.far,far:pos.near,hind:pos.back,back:pos.hind} : pos;
  }
}
assert(braced>160 && maxPivot<4,`支撑样本 ${braced}、转身前半面最大位移 ${maxPivot}`);
assert(maxRear<1e-6,`后身连续支撑漂移 ${maxRear}`);
assert(maxSlide<1e-6,`支撑漂移 ${maxSlide}`);
for(const k of ['ear','ear2','yaw','lookY','mouth','tilt','nod','lie','blink','scale','x','y']) {
  assert.equal(pose(5,149)[k],pose(6,0)[k],`趴下接伸展：${k}`);
}
const start=k=>Array.from({length:120},(_,f)=>pose(1,f)[k]).findIndex(x=>x!==pose(1,0)[k]);
assert(start('ear2')<start('lookX') && start('lookX')<start('headYaw') && start('headYaw')<start('yaw'));
assert.equal(pose(9,129).ribbon,1);
assert.equal(pose(9,149).ribbon,1);
assert.deepEqual([30,57,86].map(f=>pose(10,f).yaw),[2,4,-2]);
// 同一侧身在前、背两套足谱中的地面必须重合。
for (const f of [30,86]) {
  const p=pose(10,f), front=LionStage.marks(p), rear=rearFeet(p.yaw,f===30?0:1);
  for (const k of legs) {
    assert(Math.hypot(front[k].x-rear[k].x,front[k].y-rear[k].y)<1e-6,`侧背脚点 ${f}:${k}`);
    assert.equal(rear[k].lift,0);
  }
}
randomize(123); const eye=pose(0,48).lookX;
randomize(124); assert.notEqual(eye,pose(0,48).lookX);
randomize(123); assert.equal(eye,pose(0,48).lookX);
console.log(`十二段 ${n} 帧；第八段连续支撑最大位移 ${maxSlide.toPrecision(3)}，第十一段正侧面 ${maxPivot.toFixed(2)}，过背 ${maxRear}。`);
