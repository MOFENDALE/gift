// Load after daily/data.js. Only change the film route. The original tracks and lengths stay put.
;(() => {
  const daily = window.Daily61 ??= {}
  for (const id of ['black', 'gold', 'white', 'jade', 'pink']) {
    const films = daily[id] ??= {}
    for (const key of ['turn', 'square', 'halt', 'watch']) films[key] ??= {}
    if (id === 'black') films.chase ??= {}
  }
})()
