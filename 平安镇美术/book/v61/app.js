// 原画路径相对 V6.0，金绣仍取 V5.1 原稿。产品和审片共用同一组小像。
for(const lion of Object.values(window.Family)){
  if(lion.art.startsWith('art/'))lion.art='../v60/'+lion.art
  lion.thumb='../v60/'+lion.thumb
}
