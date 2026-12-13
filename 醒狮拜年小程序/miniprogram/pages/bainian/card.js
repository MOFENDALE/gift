const STORAGE_KEY = 'bainian-local-card-v1'
const FRIENDS = [
  { id: 'mei', name: '阿梅' },
  { id: 'zhou', name: '阿舟' }
]
const DEFAULT_NAME = '小林'
const { days: programs } = require('./festival')

function clean(value, length) {
  return typeof value === 'string' ? Array.from(value.trim()).slice(0, length).join('') : ''
}

function restore(value, day, guestId) {
  const card = value && typeof value === 'object' ? value : {}
  if (!Number.isInteger(day) || !programs[day]) day = Number.isInteger(card.day) && programs[card.day] ? card.day : 1
  const selected = guestId || card.guestId
  const guest = FRIENDS.find(item => item.id === selected) || FRIENDS[0]
  const ribbons = Array.isArray(card.ribbons) ? card.ribbons : []
  const blessings = {}
  const guests = {}
  const signed = {}
  for (const friend of FRIENDS) {
    const messages = card.blessings && card.blessings[friend.id]
    const saved = messages || (friend === FRIENDS[0] && !card.blessings ? { 1: card.blessing } : {})
    blessings[friend.id] = {}
    programs.forEach((show, index) => {
      const text = clean(saved[index], 40)
      if (text) blessings[friend.id][index] = text
    })
    if (ribbons.includes(friend.id)) signed[friend.id] = clean(card.signed && card.signed[friend.id], 12) || friend.name
    guests[friend.id] = clean(card.guests && card.guests[friend.id], 12) || friend.name
  }
  return {
    guests, blessings, signed, day, guestId: guest.id,
    name: clean(card.name, 12) || DEFAULT_NAME,
    blessing: blessings[guest.id][day] || programs[day].blessing,
    ribbons: FRIENDS.map(friend => friend.id).filter(id => ribbons.includes(id))
  }
}

function edit(card, name, blessing, guestId, recipient) {
  const newName = clean(name, 12)
  const newBlessing = clean(blessing, 40)
  if (!newName || !newBlessing) return null
  const guests = { ...card.guests }
  if (guestId) {
    const guest = clean(recipient, 12)
    if (!guest || !FRIENDS.some(friend => friend.id === guestId)) return null
    guests[guestId] = guest
  }
  const id = guestId || card.guestId
  const messages = { ...card.blessings[id], [card.day]: newBlessing }
  return { ...card, guests, guestId: id, name: newName, blessing: newBlessing,
    blessings: { ...card.blessings, [id]: messages } }
}

function giveRibbon(card, id) {
  if (card.ribbons.includes(id) || !FRIENDS.some(friend => friend.id === id)) return card
  return { ...card, ribbons: [...card.ribbons, id], signed: { ...card.signed, [id]: card.guests[id] } }
}

module.exports = { STORAGE_KEY, FRIENDS, restore, edit, giveRibbon }
