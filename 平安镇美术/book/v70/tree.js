window.sheets=[]
const names=['花窗暖阳','月门金枝','雪桥灯市']
const art=i=>new Promise((resolve,reject)=>{
 if(sheets[i]) return resolve(sheets[i])
 const s=document.createElement('script')
 s.src='art/'+i+'.js';s.onload=()=>resolve(sheets[i]);s.onerror=reject;document.head.append(s)
})
const icons=charms.map(c=>'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(c.svg))
// 按各画枝层手排。先让少量挂件占据伸向留白的枝梢。
const rows=[
 [[20,41,60,3],[24.6,20,72,7],[31,17,81,9],[36.8,9,90,10],[41.4,12,86,9],[47,10,91,10],[52.6,22,76,7]],
 [[23,33,51,3],[28.6,18,59,6],[34.2,14,76,9],[39.8,6,89,10],[45.4,10,94,10],[51,7,86,10],[56.6,9,61,7]],
 [[22,38,58,3],[27,22,71,7],[32,17,80,9],[36.8,8,92,10],[42.4,6,87,10],[48,11,92,10],[53.6,8,69,7]]
]
const points=rows.map((bands,t)=>{
 let pool=bands.flatMap(([y,l,r,n],k)=>Array.from({length:n},(_,i)=>[l+i*(r-l)/(n-1),y+Math.sin(i*4.5+k*4)*.95]))
 const gaps=[[[47,53],[51,47],[44,42]],[[33,56],[55,40],[52,51],[61,33]],[[46,53],[53,53],[48,48],[42,42]]][t]
 pool=pool.filter(([x,y])=>!gaps.some(([a,b])=>Math.abs(x-a)<4&&Math.abs(y-b)<3))
 const out=[]
 for(const [x,y] of [[[27,32],[76,37],[47,24],[18,48],[64,50]],[[28,34],[74,39],[47,27],[14,51],[60,54]],[[29,32],[76,39],[49,26],[14,53],[64,50]]][t]){
  pool.sort((a,b)=>Math.hypot(a[0]-x,a[1]-y)-Math.hypot(b[0]-x,b[1]-y))
  out.push(pool.shift())
 }
 const dist=p=>Math.min(...out.map(q=>Math.hypot(p[0]-q[0],(p[1]-q[1])*1.78)))
 while(out.length<50){pool.sort((a,b)=>dist(b)-dist(a));out.push(pool.shift())}
 return out
})
function geometry(theme,gifts){
 const pts=gifts.map(g=>points[theme][g.slot])
 return pts.map(([x,y],i)=>{
  let w=gifts.length<=5?10:gifts.length<=10?8.8:gifts.length<=30?6.7:5.3
  pts.forEach(([a,b],j)=>{if(i!==j)w=Math.min(w,Math.max(Math.abs(a-x),Math.abs(b-y)*1.18)*.94)})
  return {x:x-w/2,y,w}
 })
}
