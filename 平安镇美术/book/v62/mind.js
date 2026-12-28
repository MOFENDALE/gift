// 只有真正接上下一掌才提交位置和记忆。每次预读在副本上决策。
;(()=>{
  const archive=Before62.LionFilms
  const motion={...window.Motion62, ...window.Rest62}
  window.LionFilms={
    has(id,key){return !!motion[key] || archive.has(id,key)},
    get(id,key){
      const clip=motion[key]
      return clip ? {...clip,src:'../v62/films/'+id+'/'+key+'.webm'} : archive.get(id,key)
    }
  }
  const home={front:'home',left:'square',right:'center',east:'brake',west:'halt',down:'rise',sit:'up',
    side:'lieback',belly:'curlback'}
  const trait={
    red: {play:.62,rest:50,like:'knead',pet:'petface'},
    black:{play:.48,rest:61,like:'watch',pet:'hello'},
    gold:{play:.27,rest:46,like:'wash',pet:'hello'},
    white:{play:.22,rest:34,like:'doze',pet:'nose'},
    jade:{play:.85,rest:55,like:'listen',pet:'hop'},
    pink:{play:.54,rest:42,like:'scent',pet:'petface'}
  }
  window.Mind62=class {
    constructor(id,scene,random=Math.random) {
      this.id=id
      this.scene=scene
      this.roll=random
      this.position='stand'
      this.x=0
      this.time=0
      this.energy=.73
      this.lastSeen={}
      this.focus='窗外'
      this.trust=0
      this.still=0
      this.direction=0
      this.goal=0
      this.after=0
    }
    clone() {
      return Object.assign(Object.create(Mind62.prototype),this,{lastSeen:{...this.lastSeen}})
    }
    touch(kind,side) {
      this.goal=0
      this.after=0
      this.focus='手心'
      this.want=kind
      this.hand=side
      this.trust=Math.min(1,this.trust+.28)
    }
    arrive(key,clip,seconds){
      this.position=clip.to
      this.x+=clip.move||0
      this.time+=seconds
      this.lastSeen[key]=this.time
      if(clip.from==='down')this.lastSeen[this.previous+'/'+this.last+'/'+key]=this.time
      this.previous=this.last
      this.last=key
      const lying=['down','belly','side'].includes(clip.to)
      this.energy=Math.min(1,Math.max(0,this.energy+(lying?.052:-.009)*seconds-
        (['run','dash','hop'].includes(key)?.18:0)))
      this.trust=Math.max(0,this.trust-seconds*.017)
      this.still=lying?0:this.still+seconds
      if(clip.move) this.after=this.time+38+this.roll()*32
      if(key==='pet'||key==='stroke')this.reach=this.time+5
    }
    choose(){
      const s=this.position,h=trait[this.id],r=this.roll,book=this.scene==='B'
      const ago=k=>this.time-(this.lastSeen[k]??-100)
      const see=(k,target)=>{this.focus=target;return k}
      const left=s==='left',side=left||s==='right'
      const glance=left?'glanceL':'glanceR'
      const tired=this.energy<.32||this.still>h.rest
      if(this.want){
        const ask=this.want, gift=ask==='gift'||ask==='surprise'
        if(gift && s!=='stand')return home[s]
        if(s==='east'||s==='west')return home[s]
        if(side)return home[s]
        this.want=null
        if(gift)return see(ask==='gift'?'gift':'tap','新礼')
        const rub=ask==='stroke'
        return see(({stand:rub?'pet':'scent',front:rub?'petface':h.pet,
          down:rub?'stroke':'nuzzle',sit:'wash',side:'siderub',belly:'bellyrub'})[s],'手心')
      }
      if(s==='east'||s==='west'){
        this.goal=0
        return see(home[s],'你')
      }
      if(side){
        const distance=left?-96:96
        if(!this.goal||Math.abs(this.x+distance)>96) return see(home[s],'你')
        if(Math.min(ago('glanceL'),ago('glanceR'))>62 && r()<.45)return see(glance,'蝶')
        // 目送一会儿，偶尔只看不追。
        if(r()<.17){this.goal=0;this.after=this.time+13;return see(home[s],'窗外')}
        return see(r()<h.play?(left?'dash':'run'):(left?'passby':'walk'),'蝶')
      }
      if(s==='sit')return this.last==='sit'||ago('wash')>15?see('wash','前掌'):see('up','你')
      if(s==='belly')return this.last==='bellyup'?see('bellyrub','掌心'):see('curlback','软垫')
      if(s==='side'){
        if(this.last==='snuggle'&&ago('bellyup')>65&&r()<(this.id==='red'?.72:.36))return see('bellyup','掌心')
        if(this.last==='snuggle'&&r()<.64)return see('siderub','掌心')
        return see('lieback','软垫')
      }
      if(this.reach>=this.time && this.trust>.18 && r()<.65){
        this.reach=0
        return see(s==='down'?'nuzzle':s==='front'?'nose':'scent','手心')
      }
      if(s==='down'){
        // 同一小段时间内，第二次踩完垫子伏下，允许它换个打算。
        const fresh=(k,gap)=>ago(k)>gap && ago(this.previous+'/'+this.last+'/'+k)>90
        if(this.last==='doze'&&fresh('stretch',55)&&r()<.55)return see('stretch','窗外')
        if(this.last==='settle'&&fresh('hesitation',34)&&r()<.52)return see('hesitation','窗外')
        // 刚睡醒的哈欠不再强制重播整次入睡。休息足够时先看人或舒展。
        if(fresh('doze',32) && (this.last==='hesitation'||this.last==='yawn'&&this.energy<.76))
          return see('doze','软垫')
        if(this.last==='settle'&&fresh('snuggle',64)&&r()<.37)return see('snuggle','软垫')
        if(fresh('doze',32)&&r()<(h.like==='doze'?.89:.54))return see('doze','软垫')
        if(fresh('peek',14)&&r()<.69)return see('peek','你')
        if(fresh('yawn',42)&&r()<.45)return see('yawn','软垫')
        return see(fresh('stretch',55)&&r()<.47?'stretch':'rise','窗外')
      }
      const canHunt=!book && !tired && this.time>=this.after && ago('sniff')>41
      if(s==='front'){
        if(this.goal && this.last==='sniff')return see(this.goal<0?'turn':'right','蝶')
        if(['brake','halt'].includes(this.last)&&r()<.42)return see('home','软垫')
        if(tired||['quiet','watch','hello','hop'].includes(this.last)&&r()<.58)return see('home','软垫')
        if(canHunt && r()<(this.goal?1:.55)){
          this.goal=this.x?-Math.sign(this.x):r()<.5?-1:1
          return see('sniff','蝶')
        }
        if(ago('watch')>22&&r()<(h.like==='watch'?.92:.5))return see('watch','窗外')
        if(ago('quiet')>38)return see('quiet','你')
        return see('home','你')
      }
      if(book)return see('meet','你')
      if(tired || (this.x && this.last==='home' && r()<.7) || this.last==='knead'&&r()<.65)
        return see('settle','软垫')
      if(canHunt && r()<(this.last==='intro'?.66:h.play)){
        this.goal=this.x?-Math.sign(this.x):r()<.5?-1:1
        return see('meet','窗外')
      }
      const choices=[['listen','萤火',48],['knead','软垫',38],['sit','前掌',48],['meet','你',11],['settle','软垫',26]]
      if(this.trust>.14||h.like==='scent')choices.push(['scent','手心',23])
      const fresh=choices.filter(([key,,gap])=>ago(key)>gap)
      const preferred=fresh.find(([key])=>key===(h.like==='wash'?'sit':h.like))
      const choice=preferred && r()<.62?preferred:fresh[Math.floor(r()*fresh.length)]
      return choice?see(...choice):see('meet','你')
    }
  }
})()
