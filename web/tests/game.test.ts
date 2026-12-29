import assert from 'node:assert/strict'
import { test } from 'node:test'
import { existsSync, readFileSync } from 'node:fs'
import { date, deal, lakh, mark, PICKS, ROUND, sum, verdict, type Data, type Day } from '../src/game.ts'

const day = (d: string): Day => ({ day: d, options: Array.from({ length: 8 }, (_, i) => ({ page: `en:${i}`, new: i < 3 })), machine: [0, 1, 7], top: [] })
test('marks everyone on the same day', () => assert.deepEqual(mark(day('2026-12-01'), [0, 1, 2]), { you: 3, machine: 2 }))
test('adds up a round', () => assert.deepEqual(sum([{ you: 1, machine: 2 }, { you: 2, machine: 0 }]), { you: 3, machine: 2 }))
test('deals unseen days first, in order, with no repeats', () => {
  const all = Array.from({ length: 12 }, (_, i) => day(`2026-12-${String(i + 1).padStart(2, '0')}`)), seen = all.slice(0, 9).map(d => d.day), got = deal(all, seen)
  assert.equal(got.length, ROUND); assert.equal(new Set(got.map(d => d.day)).size, ROUND)
  for (const d of all.slice(9)) assert.ok(got.includes(d)); assert.deepEqual(got.map(d => d.day), got.map(d => d.day).sort())
})
test('verdicts', () => { assert.match(verdict({ you: 5, machine: 4 }), /You beat/); assert.match(verdict({ you: 4, machine: 4 }), /tie/); assert.match(verdict({ you: 1, machine: 4 }), /computer won/) })
test('dates and numbers', () => { assert.deepEqual(date('2026-12-27'), { number: 27, week: 'Sunday', month: 'December', year: 2026, sunday: true }); assert.equal(lakh(370300), '3.7 lakh'); assert.equal(lakh(18800), '19,000') })
test('every day in the pack can be played', () => {
  const file = new URL('../public/days.json', import.meta.url); if (!existsSync(file)) return
  const data = JSON.parse(readFileSync(file, 'utf8')) as Data
  assert.ok(data.days.length >= ROUND)
  for (const d of data.days) {
    assert.equal(d.options.length, 8, d.day); assert.equal(d.top.length, 10, d.day); assert.equal(new Set(d.options.map(o => o.page)).size, 8, d.day)
    assert.equal(d.machine.length, PICKS); assert.equal(d.options.filter(o => o.new).length, PICKS, `${d.day} has three answers`)
    const real = new Map(d.top.map(t => [t.page, t.new]))
    for (const o of d.options) { assert.equal(o.new, real.get(o.page) === true, `${d.day} ${o.page}`); assert.ok(o.new || !real.has(o.page)); assert.ok(data.pages[o.page]?.name) }
  }
})
