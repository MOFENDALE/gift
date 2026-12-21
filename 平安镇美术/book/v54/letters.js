// V5.4 单机演示。每次按 ID 查本机记录，不把旧页上的整册写回。
;(function () {
  'use strict'
  const prefix = 'pingan.eve.v54:'
  const idPattern = /^\d{13}-[0-9a-f]{32}$/
  const missing = '这台设备上找不到这封年信。'
  const damaged = '本机年信记录有误，已保留原记录。'
  const answered = '这封信已经回过礼了，原来的彩带和留言已保留。'

  function text(value, label, limit = 12, optional = false) {
    if (typeof value !== 'string') throw new Error('请填写' + label + '。')
    const s = value.replace(/\r\n?/g, '\n').trim()
    if (!optional && !s) throw new Error('请填写' + label + '。')
    if (limit === 12 && /[\n\u2028\u2029]/.test(s)) throw new Error(label + '请写在一行。')
    if ([...s].length > limit) throw new Error(label + '最多写' + limit + '个字。')
    return s
  }

  function storage(action) {
    try {
      return action(window.localStorage)
    } catch (e) {
      if (e.name === 'QuotaExceededError') throw new Error('本机存储空间不足，这次没有保存。')
      throw new Error('本机存储不可用，请允许浏览器保存网站数据后重试。')
    }
  }
  const read = key => storage(s => s.getItem(prefix + key))
  function write(key, value) {
    storage(s => s.setItem(prefix + key, value))
    if (read(key) !== value) throw new Error('本机未能确认保存结果，请刷新后查看。')
  }

  function id(after = '') {
    const time = Math.max(Date.now(), Number(after.slice(0, 13)) + 1)
    const bytes = window.crypto.getRandomValues(new Uint8Array(16))
    return String(time).padStart(13, '0') + '-' + Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('')
  }

  // 同步存储没有跨页事务。分别追加，撞在同一毫秒的回礼按随机尾码选定一份。
  function index() {
    const ids = []
    const replies = new Map()
    const keys = storage(s => Array.from({length: s.length}, (_, i) => s.key(i)))
    for (const key of keys) {
      if (!key?.startsWith(prefix)) continue
      const suffix = key.slice(prefix.length)
      if (idPattern.test(suffix)) ids.push(suffix)
      const [letter, reply, extra] = suffix.split('/')
      if (extra === undefined && idPattern.test(reply) && idPattern.test(letter)) {
        if (!replies.has(letter) || reply < replies.get(letter)) replies.set(letter, reply)
      }
    }
    return {ids: ids.sort().reverse(), replies}
  }

  function parse(raw) {
    try {
      return JSON.parse(raw)
    } catch {
      throw new Error(damaged)
    }
  }
  function get(id, replies = index().replies) {
    if (typeof id !== 'string' || !idPattern.test(id)) throw new Error(missing)
    const raw = read(id)
    if (raw === null) throw new Error(missing)
    const l = parse(raw)
    if (l?.id !== id || typeof l.worn !== 'boolean') throw new Error(damaged)
    const opened = read(id + '/open') === '1'
    let reply = null
    if (replies.has(id)) {
      const key = id + '/' + replies.get(id)
      const r = parse(read(key))
      if (!opened || r?.id !== id) throw new Error(damaged)
      reply = {from: text(r.from, '回礼署名'), body: text(r.body, '留言', 100, true), seen: read(key + '/seen') === '1'}
    }
    return {id, to: text(l.to, '收信人'), from: text(l.from, '落款'), body: text(l.body, '正文', 180),
      name: text(l.name, '醒狮名字'), worn: l.worn, reply, opened}
  }

  function state() {
    const {ids, replies} = index()
    return {name: text(read('name') ?? '金绣', '醒狮名字'), letters: ids.map(key => get(key, replies))}
  }
  function rename(name) {
    const value = text(name, '醒狮名字')
    write('name', value)
    return value
  }
  function send(data) {
    const {name, letters} = state()
    const {to, from, body, worn = letters.some(l => l.reply)} = data ?? {}
    if (typeof worn !== 'boolean') throw new Error('请确认彩带是否已系上。')
    const key = id(letters[0]?.id)
    const letter = {id: key, to: text(to, '收信人'), from: text(from, '落款'), body: text(body, '正文', 180), name, worn}
    write(key, JSON.stringify(letter))
    return {...letter, reply: null, opened: false}
  }
  function open(key) {
    const letter = get(key)
    if (!letter.opened) write(key + '/open', '1')
    return get(key)
  }
  function reply(key, data) {
    const letter = get(key)
    if (!letter.opened) throw new Error('请先拆开年信。')
    if (letter.reply) throw new Error(answered)
    const from = text(data?.from, '回礼署名')
    const body = text(data?.body ?? '', '留言', 100, true)
    const rid = id()
    write(key + '/' + rid, JSON.stringify({id: key, from, body}))
    const replies = index().replies
    if (replies.get(key) !== rid) throw new Error(answered)
    return get(key, replies)
  }
  function seen(key) {
    const replies = index().replies
    const letter = get(key, replies)
    if (!letter.reply) throw new Error('这封信还没有收到回礼。')
    if (!letter.reply.seen) write(key + '/' + replies.get(key) + '/seen', '1')
    return get(key)
  }

  // 草稿不取用历史私信。称呼和落款由信纸另排。
  function suggest(to = '', i = 0) {
    const who = text(to, '收信人', 12, true)
    const family = /爸妈|爸爸妈妈|父母|爷爷奶奶|外公外婆|姥姥姥爷|全家|一家|家人/.test(who)
    const teacher = /老师|先生|师父|师傅/.test(who)
    const elder = /爸爸|妈妈|父亲|母亲|爷爷|奶奶|外公|外婆|姥姥|姥爷|伯伯|叔叔|阿姨|舅舅|姑姑|^[爸妈]$/.test(who)
    const you = family || /大家|们$/.test(who) ? '你们' : teacher || elder ? '您' : '你'
    let first = `除夕的灯一盏盏亮起来，就想给${you}捎句话。新的一年，咱们别总说改天了，挑个日子见一面吧。`
    if (family || elder) {
      first = `除夕了，最想听${you}说一句“开饭啦”。这一年辛苦了，新的一年，愿${you}吃得香、睡得好，咱们多坐下来聊聊天。`
    } else if (teacher) {
      first = `除夕夜想跟${you}说声谢谢。${you}教过我的那些事，越往后越觉得受用。新的一年，愿${you}身体好，闲下来的时间也多一些。`
    } else if (/同事|搭档|工友/.test(who)) {
      first = `这一年能跟${you}一起忙活，真好。除夕了，把手头的事放一放，好好吃顿年夜饭。新的一年，愿咱们都能常常准点回家。`
    } else if (/宝贝|宝宝|小朋友|儿子|女儿/.test(who)) {
      first = `除夕快乐！托小狮子给${you}送来一口袋勇气。新的一年，想试的事就大胆去试，回来讲给我听呀。`
    } else if (/梅/.test(who)) {
      first = '每年看到梅花开，就会想起你。除夕夜，托小狮子给你捎一点春意。新的一年，盼着咱们能一起去看花。'
    } else if (/哥|姐|弟|妹/.test(who)) {
      first = '一到除夕，就特别想跟你挤在一张桌上，边吃边聊，笑到菜都凉了。新的一年，咱们多聚几回吧。'
    }
    const drafts = [
      first,
      `今晚守岁，想把第一声新年好留给${you}。愿新的一年，${you}惦记的事都有好消息，小小的欢喜也常来敲门。`,
      `趁着年夜饭的热气还没散，托小狮子给${you}拜个年。等咱们见了面，找个暖和的地方，慢慢聊聊这一年。`,
      `除夕夜，给${you}留一盏灯。愿${you}出门一路平安，回家一推门，就有人笑着接过手里的东西。`
    ]
    if (!Number.isSafeInteger(i)) throw new Error('请选择一份年信草稿。')
    return drafts[((i % drafts.length) + drafts.length) % drafts.length]
  }

  window.Letters = {state, rename, send, get: key => get(key), open, reply, seen, suggest}
})()
