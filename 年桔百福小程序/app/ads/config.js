// 仅在管理员取得对应广告位并授权后填写。关闭优先在公众平台停用该单元。
const slots={
  A:{enabled:false,unitId:''}, // 册底原生模板
  B:{enabled:false,unitId:''}, // 公开图生成后的 Banner
  C:{enabled:false,unitId:''}  // 自愿激励
}
function unit(key){
  const slot=slots[key]
  return slot&&slot.enabled===true&&typeof slot.unitId==='string'&&/^adunit-[a-zA-Z0-9]+$/.test(slot.unitId)?slot.unitId:''
}
module.exports={unit}
