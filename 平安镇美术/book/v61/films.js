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
      if (!film) return old
      const src = 'films/' + id + '/' + key
      return { ...old, ...film, src: src + '.webm', poster: key === 'greet' ? src + '.webp' : undefined }
    }
  }
})()
