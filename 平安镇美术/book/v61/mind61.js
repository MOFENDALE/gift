// 在已经落稳的姿势上选下一件事。预读只改副本，手指可以打断尚未动身的计划。
;(() => {
  // 各自偏好的小事、玩兴、两次远行间隔和见到礼物后的回答。
  const habits = {
    red:   {like:'knead',  play:5, pause:26, front:'petface', follow:'meet nose'},
    black: {like:'watch',  play:4, pause:28, front:'watch',   follow:'meet hop'},
    gold:  {like:'wash',   play:2, pause:41, front:'hello',   follow:'sit'},
    white: {like:'doze',   play:1, pause:48, front:'nose',    follow:'settle nuzzle'},
    jade:  {like:'listen', play:7, pause:24, front:'hop',     follow:'meet sniff'},
    pink:  {like:'scent',  play:4, pause:32, front:'petface', follow:'pet'}
  }
  const home = {front:'home', left:'square', right:'center', west:'halt', east:'brake',
    away:'back', distant:'seek', far:'approach', down:'rise', sit:'up', side:'lieback', belly:'curlback'}
  const calm = {stand:'idle', front:'quiet', down:'peek', side:'siderub', belly:'bellyrub', sit:'wash'}
  const arrival = ['halt','brake','approach','chase','hop']
  // 补绘过的旧转面可能只有覆盖字段，起落姿仍在原片表。
  const shot = (id,key) => Library[key] || window.Daily61?.[id]?.[key]

  window.Mind61 = class Mind61 extends Mind {
    constructor(lion,scene,random=Math.random) {
      super(scene,random)
      this.lion=lion
      this.position='stand'
      this.cooldown=9
      this.bond=0
      this.moth=0
      this.elapsed=0
      this.lastSeen=new Map()
    }
    clone() {
      return Object.assign(Object.create(Mind61.prototype),this,
        {history:new Map(this.history),lastSeen:new Map(this.lastSeen),tour:this.tour.slice()})
    }
    trial(welcome=false) {
      // 进镇时它正忙着看萤火；点选另一只才会招呼人。
      this.tour=[welcome?'listen':'tap']
      this.focus=welcome?'萤火':'你'
    }
    touch(kind,side) {
      super.touch(kind,side)
      this.bond=16
    }
    done(key,seconds) {
      // 四个新片首尾同姿，沿用原站姿或伏姿的能量、计时和接点规则。
      if (Library[key]) super.done(key,seconds)
      else {
        this.position=shot(this.lion,key).to
        this.history.set(key,this.steps++)
        this.rest+=seconds
        this.energy=Math.min(1,this.energy+seconds*.034)
      }
      if(key==='doze') this.rest=0
      this.elapsed+=seconds
      this.lastSeen.set(key,this.elapsed)
      this.bond=this.nextTouch ? 16 : Math.max(0,this.bond-seconds)
      this.cooldown=arrival.includes(key) ? habits[this.lion].pause : this.cooldown-seconds
      this.last=key
    }
    choose(available=()=>true) {
      const h=habits[this.lion], s=this.position, last=this.last
      const ago=k=>this.steps-(this.history.get(k)??-100)
      // 坐下、洗脸、站起就占了三段。按真实动作时长留出空隙，别把三次转场当成长休息。
      const rested=(k,seconds)=>this.elapsed-(this.lastSeen.get(k)??-Infinity)>=seconds
      const fits=k=>k && shot(this.lion,k)?.from===s && available(k)
      const take=(key,focus='你')=>{ this.focus=focus; return key }
      const path=(keys,focus)=>{
        const [first,...more]=keys.split(' ')
        this.tour=more
        return take(first,focus)
      }
      const usable=keys=>fits(keys.split(' ')[0]) && keys.split(' ').every(available)
      const touch=this.nextTouch
      if(touch) {
        this.moth=0
        if(touch==='gift'||touch==='surprise'){
          if(s!=='stand') return fits(home[s]) ? take(home[s]) : undefined
          this.nextTouch=null
          if(touch==='gift'&&fits('gift'))return take('gift','新礼')
          if(usable(h.follow))return path(h.follow,'新礼')
        } else if(s==='stand' && (touch==='nose'||touch==='tap'&&this.target==='left') && fits('scent')) {
          this.nextTouch=null
          return take('scent','手心')
        } else if(s==='front'&&touch==='tap'&&fits(h.front)){
          this.nextTouch=null
          return take(h.front)
        } else {
          const key=super.choose()
          if(fits(key))return key
        }
      }
      if(this.tour.length){
        const k=this.tour.shift()
        if(fits(k))return k
        this.tour=[]
      }
      this.moth=0
      const yard=this.scene==='C', book=this.scene==='B'
      const play=!book && !this.bond && this.cooldown<=0 && this.energy>=.35
      const tired=yard && (this.rest>45 || this.energy<.3)
      const options=[]
      function offer(keys,weight,focus) {
        if(weight<=0 || !usable(keys))return
        const first=keys.split(' ')[0]
        if(ago(first)===1)return
        options.push({keys,weight:weight*(ago(first)<4?.28:1),focus})
      }

      // 一段行动留给一个目标。只在真有落脚点时出发，收步后停下看，绝不立刻折返。
      if(s==='stand'){
        const first=this.steps<=1
        const cuddle=this.bond>0 || first
        if(!first || book)offer('idle',book?8:4,'窗外')
        if(!book && rested('listen',h.like==='listen'?45:60))offer('listen',h.like==='listen'?11:5,'萤火')
        if(!book && cuddle && ago('scent')>4)offer('scent',h.like==='scent'?10:4,'手心')
        if(yard && rested('knead',45))offer('knead',this.bond||h.like==='knead'?10:4,'软垫')
        if(!book && rested('wash',50))offer('sit wash',h.like==='wash'?10:3,'前掌')
        if(yard && last!=='rise' && last!=='stretch')
          offer('settle',tired?16:last==='knead'||h.like==='doze'?9:3,'软垫')
        if(play && !tired && ago('chase')>13)offer('chase',this.lion==='red'?5:2,'尾尖')
        if(last!=='home')offer('meet',book?16:h.like==='watch'||play?8:3,'你')
      } else if(s==='front'){
        if(last==='halt'||last==='brake'||last==='approach'){
          offer('watch',5,'远处')
          offer('quiet',5,'你')
          if(last==='approach')offer('hello',6,'你')
        } else {
          if(last!=='meet')offer('home',tired?9:3,'身边')
          offer('quiet',book?10:4,'你')
          if(ago('watch')>3)offer('watch',h.like==='watch'?9:3,'窗外')
          if(ago('sniff')>5)offer('sniff',book?1:3,'前掌')
          if(!book && this.bond)offer('hello',3,'你')
          if(play && !tired){
            if(ago('sniff')>3) {
              const fast=this.random()<h.play/9
              offer(fast?'sniff turn dash halt':'sniff turn passby halt',h.play,'左蝶')
              offer(fast?'sniff right run brake':'sniff right walk brake',h.play,'右蝶')
            }
            if(!yard && ago('lantern')>10)offer('turn lantern square',3,'桥灯')
            if(ago('approach')>18)offer('right away back seek approach',yard?1:3,'远处')
            if(ago('hop')>9 && last==='sniff')offer('hop',h.play,'脚边')
          }
        }
      } else if(s==='down'){
        if(yard && rested('doze',35))offer('doze',last==='yawn'||h.like==='doze'?12:6,'软垫')
        if(this.bond && ago('nuzzle')>2)offer('nuzzle',9,'掌心')
        offer('peek',last==='doze'?5:2,'窗外')
        if(yard && ago('yawn')>7)offer('yawn',tired?6:2,'软垫')
        if(yard && ago('snuggle')>9)offer('snuggle',this.lion==='red'?5:3,'软垫')
        if(last!=='settle'){
          offer('stretch',last==='doze'||last==='yawn'?8:3,'软垫')
          offer('rise',2,'窗外')
        }
      } else if(s==='side'){
        if(ago('bellyup')>8)offer('bellyup',this.lion==='red'?7:3,'软垫')
        offer('siderub',this.bond?6:1,'软垫')
        offer('lieback',last==='snuggle'?1:5,'软垫')
      } else if(s==='belly'){
        offer('bellyrub',this.bond?7:2,'软垫')
        offer('curlback',4,'软垫')
      } else if(s==='sit' && rested('wash',50))offer('wash',3,'前掌')
      let pick=this.random()*options.reduce((sum,item)=>sum+item.weight,0)
      for(const item of options){
        if((pick-=item.weight)>0)continue
        this.moth=item.focus==='左蝶'?-1:item.focus==='右蝶'?1:0
        return path(item.keys,item.focus)
      }
      return [home[s],calm[s],'tap','meet','hello'].find(fits)
    }
  }
})()
