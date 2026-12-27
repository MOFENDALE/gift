// 片段边界仍用 V5.8 的落脚姿。每串从 stand 起，触摸可在下个接点改意。
;(() => {
  // 一趟只从站姿出发。转正是 meet，真正的迎面步须先走到远处的 far。
  const left='meet turn passby halt', right='meet right walk brake'
  const near='meet right away back seek approach', run='meet right run brake'
  const arrivals=['halt','brake','approach','chase']
  const habits = {
    // 招呼从右斜前起，先看人，再朝画左探身。小院每趟之间留足歇息的秒数。
    red: {
      trial: 'tap meet turn square right run brake petface', wait: 'meet hello',
      walks: [left,right,near,'chase'], garden: 'chase', pause: 15,
      nap: 'settle snuggle bellyup bellyrub curlback lieback peek rise',
      front: 'petface', follow: 'meet nose'
    },
    black: {
      trial: 'tap meet turn dash halt right away back seek approach watch', wait: 'meet watch',
      walks: [near,left,right], pause: 14,
      nap: 'settle peek rise meet watch', front: 'watch', follow: 'meet hop'
    },
    gold: {
      trial: 'tap meet turn square right away back seek approach home sit wash', wait: 'sit wash up',
      first: 'meet turn passby halt right walk brake',
      walks: [left,near,right], pause: 18, nap: 'settle yawn rise sit up',
      front: 'hello', follow: 'sit'
    },
    white: {
      trial: 'tap meet turn square right walk brake nose home settle nuzzle', wait: 'settle peek nuzzle rise',
      first: 'meet right walk brake turn passby halt',
      walks: [right,near,left], pause: 21,
      nap: 'settle snuggle siderub lieback yawn stretch',
      front: 'nose', follow: 'settle nuzzle'
    },
    jade: {
      trial: 'tap meet turn dash halt right center sniff', wait: 'meet sniff',
      walks: ['meet turn dash halt',run,near], garden: run, pause: 13,
      nap: 'settle stretch meet sniff',
      front: 'hop', follow: 'meet turn dash halt'
    },
    pink: {
      trial: 'tap meet turn square right center petface home pet', wait: 'sit up tap',
      walks: ['meet turn lantern passby halt',right,near], pause: 17,
      nap: 'settle yawn peek nuzzle rise', front: 'petface', follow: 'pet'
    }
  }
  const active = ['chase','dash','run','hop']
  const quiet = {stand:'idle', front:'quiet', down:'peek', side:'siderub', belly:'bellyrub', sit:'wash'}
  const home = {front:'home', left:'square', right:'center', west:'halt', east:'brake',
    away:'back', distant:'seek', far:'approach', down:'rise', sit:'up', side:'lieback', belly:'curlback'}

  window.Mind61 = class Mind61 extends Mind {
    constructor(lion, scene, random=Math.random) {
      super(scene, random)
      this.lion=lion
      this.position='stand'
      this.lastPlan=''
      this.untilWalk=4
    }
    done(key,seconds) {
      super.done(key,seconds)
      // 触摸截掉原出游后，陪人一会儿再走。接片和等触摸都以实际播过的时长计。
      this.untilWalk=this.nextTouch || arrivals.includes(key) ? habits[this.lion].pause : this.untilWalk-seconds
    }
    clone() {
      return Object.assign(Object.create(Mind61.prototype), this,
        {history:new Map(this.history),tour:this.tour.slice()})
    }
    trial() {
      this.tour=habits[this.lion].trial.split(' ')
      this.lastPlan='trial'
    }
    choose(available=()=>true) {
      const h=habits[this.lion], s=this.position
      const ago=k=>this.steps-(this.history.get(k)??-100)
      const fresh=active.every(k=>ago(k)>=5) && this.energy>=.35
      const fits=k=>Library[k]?.from===s && available(k)
      const usable=path=>path.every(k=>available(k) && (fresh || !active.includes(k)))
      const take=(key,focus='你')=>{ this.focus=focus; return key }
      const route=(path,focus)=>{
        const [first,...rest]=path
        this.tour=rest
        return take(first,focus)
      }

      // Gift and surprise survive the walk back. A tap or stroke uses the first
      // stable contact on its own side instead of sending a lying cub to its feet.
      const touch=this.nextTouch
      if (touch==='gift' || touch==='surprise') {
        if (s!=='stand') return fits(home[s]) ? take(home[s]) : undefined
        this.nextTouch=null
        if (touch==='gift' && fits('gift')) return take('gift','新礼')
        const path=h.follow.split(' ')
        if (usable(path)) return route(path,'你')
        if (fits('tap')) return take('tap')
      }
      if (this.nextTouch) {
        if (s==='front' && touch==='tap' && usable([h.front])) {
          this.nextTouch=null
          return take(h.front)
        }
        const key=super.choose()
        if (fits(key)) return key
      }
      if (this.tour.length) {
        const key=this.tour.shift()
        if (fits(key)) return take(key,this.focus)
        this.tour=[]
      }
      if (s==='stand') {
        // 以到达记录轮换，预读被摸头取消不算走过。缺片或还没恢复体力就先选别的路。
        // B 景的百福图仍用原来各狮的一条出游路线和权重。
        const walk=this.scene==='B' ? (h.garden??h.walks[0]).split(' ') :
          h.walks.map(path=>path.split(' ')).filter(usable)
            .sort((a,b)=>ago(b.at(-1))-ago(a.at(-1)))[0]
        if (this.scene!=='B' && walk && this.untilWalk<=0) {
          this.lastPlan='move'
          // 曜阳、霜雪第一次散步各从一端起，收住脚再换向，之后一次只走一趟。
          if (this.scene==='C' && h.first && !arrivals.some(k=>this.history.has(k))) {
            const pair=h.first.split(' ')
            if (usable(pair)) return route(pair,'庭院')
          }
          return route(walk,walk[0]==='chase'?'尾尖':'远处')
        }
        if (this.steps===1 && ago('idle')===1) this.lastPlan=''
        const eligible=[
          ['tap',['tap'],this.lastPlan ? 2 : 12,'你'],
          ['wait',h.wait.split(' '),this.scene==='B'?7:4,'庭院'],
          ['move',this.scene==='C'?null:walk,this.scene==='A'?8:2,'远处'],
          ['nap',h.nap.split(' '),(this.scene==='C'?5:2)+(this.rest>27?3:0),'软垫'],
          ['rest',['idle'],3,'窗外']
        ].filter(([id,path])=>path && id!==this.lastPlan && ago(path[0])>1 &&
          usable(path) && (id!=='tap' || ago('tap')>3))
        let chance=this.random()*eligible.reduce((sum,row)=>sum+row[2],0)
        for (const [id,path,weight,focus] of eligible) {
          if ((chance-=weight)>0) continue
          this.lastPlan=id
          if (id==='nap') this.rest=0
          return route(path,focus)
        }
      }
      if (s==='front' && ago('home')>3 && fits('home') &&
          (ago('meet')>3 || this.scene==='C' || this.random()<.42)) return take('home')
      const auto=super.choose()
      if (fits(auto)) return auto
      return [home[s],quiet[s],'tap','meet','hello'].find(fits)
    }
  }
})()
