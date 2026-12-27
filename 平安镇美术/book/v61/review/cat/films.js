// 在新日常加入前取旧片表。给 3b6c3b9 的目录脚本独立作用域，不替换产品片表。
window.BeforeCat = {
  Mind61: window.Mind61,
  LionFilms: window.LionFilms,
  Daily61: Object.fromEntries(Object.entries(window.Daily61).map(([id,clips])=>[id,{...clips}]))
}
delete window.Mind61
;((window)=>{
// Keep the V6.0 catalogue immutable. V6.1 only replaces a shot when both its film and its tracks are available.
;(() => {
  const base = window.LionFilms
  window.OldFilms = {
    has: base.has,
    get(id, key) {
      const film = base.get(id, key)
      for (const prop of ['src', 'poster']) {
        if (film[prop]?.startsWith('films/')) film[prop] = '../v60/' + film[prop]
      }
      return film
    }
  }
  window.LionFilms = {
    has(id, key) {
      return base.has(id, key) || Object.hasOwn(window.Daily61?.[id] ?? {}, key)
    },
    get(id, key) {
      const film = key === 'greet' ? window.Shows61?.[id] : window.Daily61?.[id]?.[key]
      const old = film && !base.has(id, key) ? {} : window.OldFilms.get(id, key)
      const src = 'films/' + id + '/' + key
      // 进院、走跑沿用原脚印、触摸区和挂点，只换腰腹与尾毛的画面。
      if (['intro','walk','passby','run','dash'].includes(key)) {
        return { ...old, src: src + '.webm', title: key === 'intro' ? '进院 · 眨眼回望' : old.title }
      }
      if (!film) return old
      return { ...old, ...film, src: src + '.webm', poster: key === 'greet' ? src + '.webp' : undefined }
    }
  }
})()
  const {get}=window.LionFilms
  window.LionFilms.get=(id,key)=>{
    const clip=get(id,key)
    if(['intro','tap','gift','run','dash','walk','passby'].includes(key))
      clip.src='review/cat/'+id+'/'+key+'.webm'
    return clip
  }
})(window.BeforeCat)
