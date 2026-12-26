// V6.0 仅限本地虚拟演示。角色切换不是鉴权，页面只能取得当前角色的投影。
;(() => {
  'use strict'

  const people = Object.freeze({ning:'阿宁', mei:'阿梅', xia:'小夏'})
  const prices = Object.freeze({single:688, all:1988})
  const lions = ['red','black','gold','white','jade','pink']
  const defaults = Object.fromEntries(lions.map(id => [id, window.Family[id].name]))
  const phases = {
    before:[2027,'before'], eve:[2027,'eve'], lantern:[2027,'lantern'],
    next:[2028,'before'], nextEve:[2028,'eve'], nextLantern:[2028,'lantern']
  }
  const validPhase = id => typeof id === 'string' && Object.hasOwn(phases,id)
  const prefix = 'pingan.v60:'
  const damaged = '本机的演示记录有误，已保留原记录。'
  const changed = '另一页已修改记录，请刷新确认。'
  const missing = '当前身份无法查看这份记录。'
  const currentOnly = '往届只供回看，请使用本届的邀请或年信。'
  const person = id => typeof id === 'string' && Object.hasOwn(people, id)
  const style = i => Number.isInteger(i) && i >= 0 && i <= 7
  const triple = a => Array.isArray(a) && a.length === 3
  const isToken = id => typeof id === 'string' && /^[0-9a-f]{32}$/.test(id)
  const recordId = id => typeof id === 'string' && /^\d{13}-[0-9a-f]{32}$/.test(id)
  const nonce = () => Array.from(window.crypto.getRandomValues(new Uint8Array(16)),
    b => b.toString(16).padStart(2,'0')).join('')

  function check(ok, message = damaged) {
    if (!ok) throw new Error(message)
  }
  function text(value, label, limit = 12, optional = false, editing = false) {
    check(typeof value === 'string', '请填写' + label + '。')
    const raw = value.replace(/\r\n?/g, '\n')
    if (limit === 12) check(!/[\t\n\u2028\u2029]/.test(raw), label + '请写在一行。')
    check(!/[\x00-\x08\x0b-\x1f\x7f\u202a-\u202e\u2066-\u2069]/.test(raw), label + '中有不可显示的字符。')
    const s = editing ? raw : raw.trim()
    check([...s].length <= limit, label + '最多写' + limit + '个字。')
    if (!editing && !s.replace(/[\s\u200b-\u200f]/g,'')) {
      check(optional, '请填写' + label + '。')
      return ''
    }
    return s
  }

  // 首次就无法使用存储时整页留在内存。已读到本机记录后写失败必须报告。
  let disk, me = 'ning'
  const memory = new Map()
  try {
    const data = window.localStorage
    data.getItem(prefix + 'phase')
    disk = data
  } catch {}
  try {
    const user = window.sessionStorage.getItem(prefix + 'me')
    if (person(user)) me = user
  } catch {}

  function access(fn) {
    try { return fn() }
    catch (error) {
      if (error.name === 'QuotaExceededError') throw new Error('本机空间不足，这次没有保存。')
      throw new Error('本机存储不可用，请检查浏览器设置。')
    }
  }
  function read(key) {
    const raw = access(() => disk ? disk.getItem(prefix + key) : memory.get(key) ?? null)
    if (raw === null) return null
    try {
      const value = JSON.parse(raw)
      if (value !== null) return value
    } catch {}
    throw new Error(damaged)
  }
  function write(key, value, expected = null, verify = check) {
    verify(JSON.stringify(read(key)) === JSON.stringify(expected), changed)
    const raw = JSON.stringify(value)
    access(() => {
      if (value === null) return disk ? disk.removeItem(prefix + key) : memory.delete(key)
      if (disk) disk.setItem(prefix + key, raw)
      else memory.set(key, raw)
    })
    verify(JSON.stringify(read(key)) === raw, changed)
  }
  function as(id) {
    check(person(id), '请选择一位模拟人物。')
    me = id
    try { window.sessionStorage.setItem(prefix + 'me', id) } catch {}
    return state()
  }
  function calendar(phase) {
    check(validPhase(phase), '请选择节令。')
    write('phase', phase, read('phase'))
    return state()
  }

  function clock() {
    const phase = read('phase') ?? 'before'
    check(validPhase(phase))
    const [year,season] = phases[phase]
    return {phase,year,season}
  }
  // 草稿会在每次输入时保存。另一标签切年后，旧编辑器不能继续往新一届写入。
  const token = () => clock().year + '.' + me + '.' + nonce()
  function requestKey(key, year, user) {
    const scope = year + '.' + user + '.'
    // 首次联调已写的草稿和收据仅有随机尾码。
    return isToken(key) || (typeof key === 'string' && key.startsWith(scope) && isToken(key.slice(scope.length)))
  }

  // 每封信、每份礼独立追加。错页重试按发起人和 token 合并，同信并发回礼只认最早一份。
  function book() {
    const time = clock()
    const keys = access(() => disk ? Array.from({length:disk.length}, (_,i) => disk.key(i))
      .filter(key => key?.startsWith(prefix)).map(key => key.slice(prefix.length)) : [...memory.keys()])
    const ids = keys.filter(recordId).sort()
    const requests = new Map(), replies = new Map(), letters = new Map(), gifts = new Map()
    for (const id of ids) {
      const r = read(id)
      check(r?.id === id && [2027,2028].includes(r.year) && person(r.actor) &&
        person(r.other) && r.actor !== r.other && requestKey(r.token, r.year, r.actor))
      const request = r.actor + '/' + r.token
      if (requests.has(request)) continue
      if (r.kind === 'gift') {
        check(style(r.index) && typeof r.sealed === 'boolean')
        if (r.letter !== null) {
          const l = letters.get(r.letter)
          check(l && l.year === r.year && l.actor === r.other && l.other === r.actor)
          if (replies.has(l.id)) continue
          replies.set(l.id, r)
        }
        gifts.set(id, r)
      } else {
        check(r.kind === 'letter' && lions.includes(r.lion) &&
          triple(r.wear) && r.wear.every(x => x === -1 || style(x)))
        letters.set(id, r)
      }
      requests.set(request, r)
    }
    return {...time, requests, replies, letters, gifts, last:ids.at(-1)}
  }

  function append(b, data, extra) {
    const key = me + '/' + data.token
    const old = b.requests.get(key)
    if (old) {
      check(Object.keys(data).every(k => old[k] === data[k]), '这次操作已确认，改动内容请另发一份。')
      return old
    }
    const time = Math.max(Date.now(), Number(b.last?.slice(0,13) ?? 0) + 1)
    const id = time + '-' + nonce()
    check(clock().phase === b.phase, changed)
    write(id, {...data, ...extra, actor:me, id})
    const result = book().requests.get(key)
    check(result?.id === id, changed)
    return result
  }

  const spaceKey = (year, user) => 'space/' + year + '/' + user
  function space(b, year = b.year, owner = me) {
    const value = read(spaceKey(year, owner))
    if (value === null) return null
    const {card, lion, owned, all, names, slots, locks} = value
    check(isToken(card) && Array.isArray(owned) && owned.includes('red') &&
      owned.every(id => lions.includes(id)) && owned.includes(lion) && typeof all === 'boolean' &&
      (!all || owned.length === lions.length) && triple(slots) && triple(locks))
    for (const key of lions) text(names?.[key], '狮名')
    slots.forEach((id, i) => {
      const gift = b.gifts.get(id)
      check(typeof locks[i] === 'boolean' && (id === null ? !locks[i] :
        gift?.other === owner && gift.year === year && slots.indexOf(id) === i))
    })
    return value
  }
  function outfit(b, home) {
    return home.slots.map(id => id ? b.gifts.get(id).index : -1)
  }
  function requireHome(b) {
    const home = space(b)
    check(home, '请先选一头醒狮带回家。')
    return home
  }
  function update(fn, first = false) {
    const b = book(), old = space(b)
    check(old || first, '请先选一头醒狮带回家。')
    const home = old ? JSON.parse(JSON.stringify(old)) : {
      card:nonce(), lion:'red', names:{...defaults}, owned:['red'], all:false,
      slots:[null,null,null], locks:[false,false,false]
    }
    fn(home, b)
    check(clock().phase === b.phase, changed)
    write(spaceKey(b.year, me), home, old)
    return state()
  }
  function trial(lion) {
    check(lions.includes(lion), '请选择醒狮。')
    const s = state()
    return {lion, name:s.names[lion], wear:s.wear}
  }
  function choose(lion, plan = 'owned') {
    check(lions.includes(lion), '请选择醒狮。')
    check(['owned','single','all'].includes(plan), '请选择试选方案。')
    return update(home => {
      if (plan === 'all') {
        home.owned = [...lions]
        home.all = true
      } else if (plan === 'single' && !home.owned.includes(lion)) {
        home.owned = lions.filter(id => id === lion || home.owned.includes(id))
      }
      check(home.owned.includes(lion), '请先确认当届试选，或免费请金绣。')
      home.lion = lion
    }, true)
  }
  function rename(name) {
    return update(home => { home.names[home.lion] = text(name, '醒狮名字') })
  }
  function wear(slot, id) {
    check([0,1,2].includes(slot), '请选择佩戴位置。')
    return update((home,b) => {
      const {slots,locks} = home
      if (id !== null) {
        const gift = b.gifts.get(id)
        check(gift?.other === me && gift.year === b.year, missing)
      }
      if (slots[slot] === id) return
      const from = id === null ? -1 : slots.indexOf(id)
      check(!locks[slot] && !locks[from], '这件心意已固定，请先解除固定。')
      if (from >= 0) slots[from] = null
      slots[slot] = id
    })
  }
  function lock(slot, on) {
    check([0,1,2].includes(slot) && typeof on === 'boolean', '请选择佩戴位置和固定状态。')
    return update(home => {
      check(home.slots[slot], '请先佩戴一件挂饰。')
      home.locks[slot] = on
    })
  }

  function visibleYear(b, year) {
    check(year === b.year || year === 2027, '这个年份尚未开放。')
  }
  function giftView(b, g) {
    check(g && g.year <= b.year && (me === g.other || me === g.actor), missing)
    const hidden = me === g.other && g.sealed && g.year === b.year && b.season === 'before'
    return {id:g.id, year:g.year, index:g.index, from:text(g.from, '署名'),
      msg:hidden ? '' : text(g.msg, '留言', 100, true), sealed:g.sealed, hidden,
      seen:!hidden && read('seen/' + g.id) === true, letter:g.letter}
  }
  function seen(id) {
    const b = book(), gift = b.gifts.get(id)
    check(gift?.other === me, missing)
    const view = giftView(b, gift)
    check(!view.hidden, '这句话等到除夕再打开。')
    if (!view.seen) write('seen/' + id, true)
    return giftView(b, gift)
  }
  function card(b, id) {
    check(isToken(id), missing)
    for (const year of new Set([b.year,2027])) {
      for (const owner of Object.keys(people)) {
        const h = space(b, year, owner)
        if (h?.card !== id) continue
        const mine = [...b.gifts.values()].reverse().filter(g =>
          g.actor === me && g.other === owner && g.year === year && !g.letter)
        return {id, owner, year, lion:h.lion, name:h.names[h.lion], wear:outfit(b,h),
          mine:mine.map(g => giftView(b,g))}
      }
    }
    throw new Error(missing)
  }
  function invite() {
    const b = book()
    return card(b, requireHome(b).card)
  }
  function visit(id) {
    return card(book(), id)
  }
  function present(b, other, data, letter = null) {
    const {index, from, msg = '', sealed = false, token:key = token()} = data ?? {}
    check(me !== other, '请切换到受邀的朋友。')
    check(style(index), '请选择一件挂饰。')
    check(requestKey(key,b.year,me) && typeof sealed === 'boolean', '请重新确认这份心意。')
    const words = text(msg, '留言', 100, true)
    if (letter) {
      const previous = b.replies.get(letter)
      check(!previous || previous.token === key, '这封信已经回过礼，原来的心意已保留。')
      check(!sealed, '年信回礼请直接留言。')
    }
    const gift = append(b, {kind:'gift', year:b.year, other, letter, index,
      from:text(from,'署名'), msg:words, sealed:!!words && sealed, token:key})
    return giftView(b, gift)
  }
  function give(id, data) {
    const b = book(), c = card(b, id)
    check(c.year === b.year, currentOnly)
    return present(b, c.owner, data)
  }

  function letterView(b, l) {
    check(l && l.year <= b.year && (me === l.actor || me === l.other), missing)
    const opened = read('open/' + l.id) === true
    const r = b.replies.get(l.id)
    const view = {id:l.id, year:l.year, sender:l.actor, to:l.other, from:text(l.from,'落款'),
      address:text(l.address,'称呼'), lion:l.lion, name:text(l.name,'醒狮名字'), wear:[...l.wear],
      opened, reply:r ? giftView(b,r) : null}
    if (me === l.actor || opened) view.body = text(l.body, '年信', 300)
    return view
  }
  function letter(id) {
    const b = book()
    return letterView(b, b.letters.get(id))
  }
  function open(id) {
    const b = book(), l = b.letters.get(id)
    check(l?.other === me, missing)
    const view = letterView(b, l)
    if (!view.opened) write('open/' + id, true)
    return letterView(b, l)
  }
  function reply(id, data) {
    const b = book(), l = b.letters.get(id)
    check(l?.other === me, missing)
    check(letterView(b, l).opened, '请先拆开年信。')
    check(l.year === b.year, currentOnly)
    return present(b, l.actor, data, id)
  }

  const draftKey = (year, to) => 'draft/' + year + '/' + me + '/' + to
  function message(year, to, data, key, editing) {
    check(person(to) && to !== me, '请选择一位收信的朋友。')
    check(data && typeof data === 'object' && !Array.isArray(data), '请确认年信草稿。')
    check(requestKey(key,year,me) && (data.year === undefined || data.year === year) && (data.sender === undefined || data.sender === me)
      && (data.to === undefined || data.to === to), '这份草稿的年份或收发人已改变，请重新打开。')
    const {from = people[me], address = people[to], body = ''} = data
    return {to, body:text(body,'年信',300,false,editing), from:text(from,'落款',12,false,editing),
      address:text(address,'称呼',12,false,editing), token:key}
  }
  function checkDraft(ok) {
    if (!ok) throw Object.assign(new Error('另一页已改过草稿，请重新载入。'), {code:'DRAFT_CHANGED'})
  }
  function draftView(b, year, to, raw, expected) {
    // 已送出的收据隐藏原稿。token 在同一封信内不变，须核对上次读取的完整内容。
    let current = null
    if (raw !== null && !b.requests.has(me + '/' + raw.token)) {
      check(raw.to === to)
      current = {year, sender:me, ...message(year,to,raw,raw.token,true)}
    }
    if (expected !== undefined) checkDraft(current === null ? expected === null :
      Object.keys(current).every(k => current[k] === expected?.[k]))
    return current
  }
  function draft(to, data, expected) {
    check(person(to) && to !== me, '请选择一位收信的朋友。')
    const b = book(), key = draftKey(b.year, to)
    const old = read(key)
    const current = draftView(b,b.year,to,old,expected)
    let value = null
    if (data !== null) {
      value = {year:b.year, sender:me, ...message(b.year,to,data,data?.token ?? current?.token ?? token(),true)}
      check(!b.requests.has(me + '/' + value.token), '这份草稿已经送出，请另写一封。')
    }
    check(clock().phase === b.phase, changed)
    write(key, value, old, checkDraft)
    return value
  }
  function send(data, expected) {
    const b = book(), home = requireHome(b)
    const {to, ...fields} = message(b.year, data?.to, data, data?.token ?? expected?.token ?? token(), false)
    if (expected !== undefined && !b.requests.has(me + '/' + fields.token)) {
      const current = draftView(b,b.year,to,read(draftKey(b.year,to)),expected)
      if (current) checkDraft(current.token === fields.token &&
        ['from','address','body'].every(k => current[k].trim() === fields[k]))
    }
    const l = append(b, {kind:'letter', year:b.year, other:to, ...fields},
      {lion:home.lion, name:home.names[home.lion], wear:outfit(b,home), slots:home.slots})
    return letterView(b, l)
  }

  function state(year) {
    const b = book()
    if (year === undefined) year = b.year
    visibleYear(b,year)
    const h = space(b,year)
    const gifts = [...b.gifts.values()].reverse().filter(g => g.other === me || g.actor === me)
    const letters = [...b.letters.values()].reverse().filter(l => l.actor === me || l.other === me)
    const years = [...new Set([b.year,2027])].filter(y => space(b,y) ||
      letters.some(l => l.year === y) || gifts.some(g => g.year === y) ||
      Object.keys(people).some(to => to !== me && read(draftKey(y,to))))
    const drafts = {}
    for (const to of Object.keys(people)) {
      if (to === me) continue
      const d = draftView(b,year,to,read(draftKey(year,to)))
      if (d) drafts[to] = d
    }
    const list = key => letters.filter(l => l.year === year && l[key] === me).map(l => letterView(b,l))
    return {me, year, phase:b.phase, season:year < b.year ? 'lantern' : b.season, archived:year < b.year, local:!!disk,
      lion:h?.lion ?? null, name:h ? h.names[h.lion] : '', names:{...defaults,...h?.names},
      owned:h?.owned ?? ['red'], all:h?.all ?? false,
      wear:h ? outfit(b,h) : [-1,-1,-1], slots:h?.slots ?? [null,null,null], locks:h?.locks ?? [false,false,false],
      gifts:gifts.filter(g => g.year === year && g.other === me).map(g => giftView(b,g)),
      given:gifts.filter(g => g.year === year && g.actor === me).map(g => ({
        ...giftView(b,g), owner:g.other, card:g.letter ? null : space(b,year,g.other).card
      })),
      sent:list('actor'), inbox:list('other'), drafts, years}
  }
  function publicView(year) {
    const b = book()
    if (year === undefined) year = b.year
    visibleYear(b,year)
    const home = space(b,year)
    const items = [...b.gifts.values()].reverse().filter(g => g.other === me && g.year === year).map(g => g.index)
    return {year, lion:home?.lion ?? null, wear:home ? outfit(b,home) : [-1,-1,-1], items}
  }

  window.TownStore = Object.freeze({people, prices, token, as, calendar, state, trial, choose, rename,
    invite, visit, give, seen, wear, lock, draft, send, letter, open, reply, publicView})
})()
