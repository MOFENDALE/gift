// Decisions are made at a contact pose. Rooms change interests, never anatomy.
class Mind {
  constructor(scene, random=Math.random) {
    this.scene=scene
    this.random=random
    this.focus='你'
    this.position=scene==='C'?'stand':'front'
    this.energy=.42
    this.rest=0
    this.history=new Map()
    this.steps=0
    this.nextTouch=null
    this.target=''
    this.tour=[]
    this.returning=false
  }
  touch(kind,side) {
    this.tour=[]
    this.energy=Math.min(1,this.energy+.24)
    this.focus='你'
    this.rest=0
    this.target=side
    this.nextTouch=kind
  }
  done(key,seconds) {
    this.position=Library[key].to
    this.history.set(key,this.steps++)
    this.rest+=seconds
    if(['dash','run','chase','hop'].includes(key)) this.energy=.08
    else this.energy=Math.min(1,this.energy+seconds*.034)
  }
  choose() {
    const s=this.position, a=this.scene==='A', c=this.scene==='C'
    const ago=k=>this.steps-(this.history.get(k)??-100)
    const busy=Math.min(...['run','dash','chase','hop'].map(ago))<5 || this.energy<.35
    const touch=this.nextTouch
    const take=(key,focus)=>{this.focus=focus;return key}
    if(this.tour.length){
      const [key,...rest]=this.tour
      this.tour=rest
      if(Library[key].from===s)return take(key,'桥灯')
    }
    if(this.returning){
      const exit={sit:'up',down:'rise',side:'lieback',belly:'curlback',left:'square',right:'center'}[s]
      if(exit)return take(exit,'你')
    }
    const pick=(options)=>{
      const pool=Object.entries(options).filter(([k,w])=>w>0 && ago(k)>1 && Library[k]?.from===s)
        .map(([k,w])=>[k,w*(ago(k)<4?.34:1)])
      let t=this.random()*pool.reduce((v,[,w])=>v+w,0)
      for(const [k,w] of pool)if((t-=w)<=0)return k
      return pool.at(-1)[0]
    }
    if(touch){
      const response={
        front:touch==='nose'?'nose':touch==='stroke'||(ago('halt')===1&&this.target==='right')||(ago('brake')===1&&this.target==='left')?'petface':'hello',
        stand:touch==='stroke'?'pet':'tap',
        side:'siderub',belly:'bellyrub',down:'stroke',sit:'wash'
      }[s]
      if(touch==='gift'&&s==='stand'){this.nextTouch=null;return take('gift','新礼')}
      if(response&&touch!=='gift'){this.nextTouch=null;return take(response,'你')}
    }
    if(s==='west'||s==='east')return take(s==='west'?'halt':'brake',touch?'你':'脚边')
    if(s==='away')return take('back','你')
    if(s==='distant')return take('seek','你')
    if(s==='far')return take('approach','你')
    if(s==='left'||s==='right'){
      const left=s==='left'
      if(touch||!a)return take(left?'square':'center','你')
      if(left&&ago('lantern')>10&&this.random()<.32)return take('lantern','桥灯')
      if(!left&&ago('away')>10&&this.random()<.37)return take('away','远山')
      return take(left?(busy?'passby':'dash'):(busy?'walk':'run'),'桥灯')
    }
    if(s==='belly')return take(touch||!c||ago('bellyrub')<3?'curlback':pick({bellyrub:2,curlback:3}),'掌心')
    if(s==='side')return take(touch||!c||ago('curlback')<3?'lieback':pick({bellyup:4,siderub:2,lieback:2}),'软垫')
    if(s==='down')return take(touch||!c?'rise':pick({peek:4,yawn:3,nuzzle:2,snuggle:ago('snuggle')>9?4:0,stretch:3,rise:1}),'软垫')
    if(s==='sit')return take(!touch&&c&&ago('wash')>6?'wash':'up','前掌')
    if(s==='stand'){
      if(!c)return take('meet','你')
      const key=pick({idle:4,sit:3,settle:ago("settle")<5?.6:this.rest>23?7:3,chase:busy||ago('chase')<14?0:3,meet:2})
      return take(key,key==='chase'?'尾尖':key==='settle'?'软垫':'窗外')
    }
    if(touch==='gift')return take('home','新礼')
    if(c&&ago('meet')>2)return take('home','软垫')
    const key=pick({quiet:a?3:9,watch:6,sniff:4,hello:1,hop:a&&!busy?1:0,
      right:a&&ago('right')>3?7:0,turn:a&&ago('turn')>3?7:0,home:c?3:0})
    return take(key,key==='watch'?(a?'桥灯':'远山'):key==='sniff'?'前掌':'你')
  }
}
