// 题签顺序也是迎请时的展出顺序。小名可由主人另取，题签留在年册。
window.Family = {
  red:   {id:'red',   title:'经典红金·关公狮', name:'金绣', trait:'爱凑热闹，也爱把头靠在你手心', art:'../v51/art/01.png'},
  black: {id:'black', title:'霸气黑金·张飞狮', name:'玄雷', trait:'一听见鼓点，四只爪子都坐不住', art:'art/black.png'},
  gold:  {id:'gold',  title:'皇家黄金·刘备狮', name:'曜阳', trait:'走得稳当，见谁都要郑重行个礼', art:'art/gold.png'},
  white: {id:'white', title:'圣洁白金·马超狮', name:'霜雪', trait:'喜欢雪夜，也认得你回家的脚步', art:'art/white.png'},
  jade:  {id:'jade',  title:'翡翠青绿·赵云狮', name:'青岚', trait:'跑起来轻快，总爱追着风去探路', art:'art/jade.png'},
  pink:  {id:'pink',  title:'浪漫粉金·桃花狮', name:'桃夭', trait:'一见花开就歪头，等你来摸摸它', art:'art/pink.png'}
}
for (const lion of Object.values(window.Family)) lion.thumb = 'art/thumb/' + lion.id + '.webp'
