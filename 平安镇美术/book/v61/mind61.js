// 片段边界仍用 V5.8 的落脚姿。每串从 stand 起，触摸可在下个接点改意。
;(() => {
  const habits = {
    // 初遇、独处、出游、睡醒和回头看人的动作。
    red: {
      trial: 'tap meet petface', wait: 'meet hello', move: 'chase',
      nap: 'settle snuggle bellyup bellyrub curlback lieback peek rise',
      front: 'petface', follow: 'meet nose'
    },
    black: {
      trial: 'tap meet right walk brake', wait: 'meet watch',
      move: 'meet right away back seek approach',
      nap: 'settle peek rise meet watch', front: 'watch', follow: 'meet hop'
    },
    gold: {
      trial: 'tap sit wash', wait: 'sit wash up',
      move: 'meet turn passby halt', nap: 'settle yawn rise sit up',
      front: 'hello', follow: 'sit'
    },
    white: {
      trial: 'tap settle nuzzle', wait: 'settle peek nuzzle rise',
      move: 'meet right walk brake', nap: 'settle snuggle siderub lieback yawn stretch',
      front: 'nose', follow: 'settle nuzzle'
    },
    jade: {
      trial: 'tap meet turn dash halt', wait: 'meet sniff',
      move: 'meet right run brake', nap: 'settle stretch meet sniff',
      front: 'hop', follow: 'meet turn dash halt'
    },
    pink: {
      trial: 'tap pet', wait: 'sit up tap', move: 'meet turn lantern passby halt',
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
        // A opens onto the bridge; C has a warm mat. Don't do two outings
        // back to back, and let a quiet interlude precede the next chase.
        if (this.steps===1 && ago('idle')===1) this.lastPlan=''
        const options=[
          ['tap','tap',this.lastPlan ? 2 : 12,'你'],
          ['wait',h.wait,this.scene==='B'?7:4,'庭院'],
          ['move',h.move,this.scene==='A'?8:this.scene==='B'?2:4,'远处'],
          ['nap',h.nap,(this.scene==='C'?5:2)+(this.rest>27?3:0),'软垫'],
          ['rest','idle',3,'窗外']
        ].filter(([id,path])=>id!==this.lastPlan && ago(path.split(' ')[0])>1 &&
          usable(path.split(' ')) && (id!=='tap' || ago('tap')>3))
        let chance=this.random()*options.reduce((sum,row)=>sum+row[2],0)
        for (const [id,path,weight,focus] of options) {
          if ((chance-=weight)>0) continue
          this.lastPlan=id
          if (id==='nap') this.rest=0
          return route(path.split(' '),focus)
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
