// file:// 下沿用原画的内联数据，避免把数十万字符的地址传给每个挂件和 CSS 后代。
function compact(src){
 if(!Uint8Array.fromBase64||!src.startsWith('data:image/webp;base64,'))return src
 const bytes=Uint8Array.fromBase64(src.slice(src.indexOf(',')+1))
 return URL.createObjectURL(new Blob([bytes],{type:'image/webp'}))
}
const loading=new Map()
function once(key,load){
 if(!loading.has(key))loading.set(key,load().catch(error=>{loading.delete(key);throw error}))
 return loading.get(key)
}
function ornaments(){
 return once('pieces',()=>new Promise((resolve,reject)=>{
  const s=el('script'),a=el('script')
  a.src='../v73/art.js'
  a.onerror=reject
  a.onload=()=>document.head.append(s)
  s.src='../v71/pieces.js'
  s.onload=()=>{window.pieces=pieces.concat(special).map(compact);resolve()}
  s.onerror=reject
  document.head.append(a)
 }))
}
async function backdrop(i){
 return once(i,async()=>{
  const src=compact(await art(i))
  sheets[i]=src
  return src
 })
}
async function decode(src){
 const img=new Image()
 img.src=src
 await img.decode()
 return img
}
