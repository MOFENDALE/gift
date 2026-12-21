// 从仓根加载 V44/start.ps1 后运行 node 平安镇美术/book/v54/letters.cjs。
// 独立 Edge 测试上下文只读本地脚本，不使用画册或个人浏览器资料。
'use strict'
const assert = require('node:assert/strict')
const {resolve} = require('node:path')
const {pathToFileURL} = require('node:url')
const {chromium} = require('playwright')

async function check(browser) {
  const context = await browser.newContext({offline: true})
  const path = resolve(__dirname, 'letters.js')
  const url = pathToFileURL(path).href
  const owner = await context.newPage()
  const guest = await context.newPage()
  async function load(page) {
    await page.goto(url)
    await page.addScriptTag({path})
    return (method, ...args) => page.evaluate(([k, a]) => window.Letters[k](...a), [method, args])
  }
  const a = await load(owner)
  const b = await load(guest)
  const note = {to: '阿梅', from: '小林', body: '回来那天，\n我去接你。'}
  const gift = {from: '阿梅', body: '初三的早班车，记得带上围巾。'}
  assert.deepEqual(await a('state'), {name: '金绣', letters: []})
  await owner.evaluate(() => localStorage.setItem('pingan.eve.2027.v34', '旧年册'))
  for (const s of ['', '   ', '甲'.repeat(13), '换\n行']) await assert.rejects(a('rename', s), /醒狮/)
  for (const [key, s] of [['to', ''], ['from', '甲'.repeat(13)], ['body', '  '], ['body', '字'.repeat(181)]]) {
    await assert.rejects(a('send', {...note, [key]: s}), /收信人|落款|正文/)
  }
  const first = await a('send', note)
  assert.deepEqual(first, {...note, id: first.id, name: '金绣', worn: false, opened: false, reply: null})
  assert.deepEqual(await b('get', first.id), first)
  await assert.rejects(b('reply', first.id, gift), /拆开/)
  await assert.rejects(a('seen', first.id), /还没有/)
  await assert.rejects(b('get', first.id + '/open'), /找不到/)
  await assert.rejects(a('open', 'name'), /找不到/)
  await a('rename', ' 阿穗 ')
  const second = await b('send', {...note, body: '🦁'.repeat(180)})
  assert.equal(second.name, '阿穗')
  assert.notEqual(second.id, first.id)
  assert.equal((await b('open', first.id)).opened, true)
  assert.equal((await a('open', first.id)).reply, null)
  await assert.rejects(a('reply', first.id, {...gift, body: '字'.repeat(101)}), /100/)
  await assert.rejects(b('reply', first.id, {...gift, from: ' '}), /署名/)
  assert.deepEqual((await b('reply', first.id, gift)).reply, {...gift, seen: false})
  await assert.rejects(a('reply', first.id, {from: '旧页面'}), /已保留/)
  assert.deepEqual((await a('seen', first.id)).reply, {...gift, seen: true})
  assert.deepEqual((await b('open', first.id)).reply, {...gift, seen: true})
  await b('open', second.id)
  assert.deepEqual((await b('reply', second.id, {from: '阿梅'})).reply, {from: '阿梅', body: '', seen: false})
  const third = await a('send', {...note, to: '阿舟'})
  assert.equal(third.worn, true)
  assert.equal((await b('send', {...note, worn: false})).worn, false)
  const saved = await a('state')
  assert.equal(saved.name, '阿穗')
  assert.deepEqual(saved.letters.slice(1).map(l => l.id), [third.id, second.id, first.id])
  assert.deepEqual(saved.letters[3], {...first, opened: true, reply: {...gift, seen: true}})
  assert.equal(saved.letters[2].reply.seen, false)
  await guest.reload()
  await guest.addScriptTag({path})
  assert.deepEqual(await b('state'), saved)
  assert.equal(await guest.evaluate(() => localStorage.getItem('pingan.eve.2027.v34')), '旧年册')

  const people = ['阿梅', '奶奶', '爸妈', '王老师', '同事们', '小朋友', '']
  const drafts = await owner.evaluate(names => names.map(to =>
    Array.from({length: 4}, (_, i) => Letters.suggest(to, i))), people)
  for (const [j, group] of drafts.entries()) {
    assert.equal(new Set(group).size, 4)
    for (const s of group) {
      assert(s.length && [...s].length <= 180 && !s.includes('——'))
      if (people[j]) assert(!s.includes(people[j]))
    }
  }
  assert.equal(new Set(drafts.slice(0, -1).map(group => group[0])).size, people.length - 1)
  assert.deepEqual(await a('state'), saved)

  // 两页同时写不同的信，随后同时回同一封；回读只出现一份回礼。
  const pair = await Promise.all([a('send', note), b('send', note)])
  assert.notEqual(pair[0].id, pair[1].id)
  const target = pair[0].id
  await a('open', target)
  const results = await Promise.allSettled([
    a('reply', target, {from: '甲', body: '甲'.repeat(100)}),
    b('reply', target, {from: '乙', body: '乙'.repeat(100)})
  ])
  assert(results.some(r => r.status === 'fulfilled'))
  const choice = await b('get', target)
  assert.deepEqual(await a('get', target), choice)
  assert.equal(choice.reply.body, choice.reply.from.repeat(100))
  assert.equal((await a('get', pair[1].id)).reply, null)
  await assert.rejects(b('reply', target, gift), /已保留/)
  const beforeError = await a('state')
  assert.equal(beforeError.letters.length, saved.letters.length + 2)

  await guest.evaluate(() => {
    Storage.prototype.setItem = () => {throw new DOMException('', 'QuotaExceededError')}
  })
  await assert.rejects(b('send', note), /空间不足/)
  assert.deepEqual(await a('state'), beforeError)
  await guest.evaluate(() => {
    Object.defineProperty(window, 'localStorage', {get() {throw new DOMException('', 'SecurityError')}})
  })
  await assert.rejects(b('state'), /本机存储不可用/)
  await assert.rejects(b('rename', '新名字'), /本机存储不可用/)
  assert.equal(await b('suggest', '阿梅', 0), drafts[0][0])
  // 即使存储中某封信被错放，也不能读出另一人的正文或写回覆盖原记录。
  await owner.evaluate(([one, two]) => {
    const prefix = 'pingan.eve.v54:'
    localStorage.setItem(prefix + one, localStorage.getItem(prefix + two))
  }, [target, first.id])
  await assert.rejects(a('get', target), /记录有误/)
  await assert.rejects(a('open', target), /记录有误/)
  assert.deepEqual(await a('get', first.id), saved.letters[3])
  await context.close()
}

;(async () => {
  const browser = await chromium.launch({channel: 'msedge'})
  try {
    await check(browser)
    console.log('本地年信两页、刷新、回礼、字数、草稿和存储受限检查通过。')
  } finally {
    await browser.close()
  }
})().catch(e => {console.error(e); process.exitCode = 1})
