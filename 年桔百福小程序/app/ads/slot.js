const {unit}=require('./config')
Component({
  options:{virtualHost:true},
  properties:{placement:String},
  data:{id:'',loaded:false,collapsed:false},
  lifetimes:{
    attached(){
      const p=this.data.placement
      if(p!=='A'&&p!=='B')return
      const id=unit(p)
      if(!id||!wx.canIUse(p==='A'?'ad-custom':'ad'))return
      this.timer=setTimeout(()=>this.collapse(),5000)
      this.setData({id})
    },
    detached(){this.stopped=true;clearTimeout(this.timer)}
  },
  methods:{
    readyAd(){
      if(this.stopped)return
      clearTimeout(this.timer)
      this.setData({loaded:true})
    },
    collapse(){
      if(this.stopped)return
      this.stopped=true
      clearTimeout(this.timer)
      this.setData({collapsed:true,loaded:false})
    }
  }
})
