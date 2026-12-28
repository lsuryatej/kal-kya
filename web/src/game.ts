// What a round is and how it is marked. No page or browser in here, so it can be tested on its own.
export type Option = { page: string; was: number | null; new: boolean }
export type Day = { day: string; options: Option[]; machine: number[]; next: number[]; top: { page: string; views: number; new: boolean }[] }
export type Score = { days: number; from: string; to: string; 'new a day': number; open: { machine: number; next: number; gap: [number, number, number] }; origins: { days: number; new: number; 'outside the top fifty': number; 'own day': number; 'own day and broke in': number }; 'same eight': { days: number; machine: number; next: number; luck: number } }
export type Sealed = { day: string; 'newest list used': string; 'sealed at': string; machine: { page: string; chance: number }[]; 'next in line': string[]; hash: string }
export type Data = { score: Score; sealed: Sealed | null; pages: Record<string, { name: string; about: string }>; days: Day[] }
export type Mark = { you: number; machine: number; next: number }

export const PICKS = 3, ROUND = 5

export const right = (d: Day, picks: number[]) => picks.filter(i => d.options[i]?.new).length
export const mark = (d: Day, picks: number[]): Mark => ({ you: right(d, picks), machine: right(d, d.machine), next: right(d, d.next) })
export const sum = (all: Mark[]): Mark => all.reduce((a, b) => ({ you: a.you + b.you, machine: a.machine + b.machine, next: a.next + b.next }), { you: 0, machine: 0, next: 0 })

/** Five days in order, ones not yet seen first. When everything has been seen it starts over. */
export function deal(days: Day[], seen: string[], random: () => number = Math.random): Day[] {
  const mix = (l: Day[]) => { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j]!, a[i]!] } return a }
  const fresh = days.filter(d => !seen.includes(d.day)), old = days.filter(d => seen.includes(d.day))
  return [...mix(fresh), ...mix(old)].slice(0, ROUND).sort((a, b) => a.day < b.day ? -1 : 1)
}

export function verdict({ you, machine, next }: Mark): string {
  if (you > machine && you > next) return 'You beat the machine.'
  if (you > machine) return 'You beat the machine, but not the lazy guess.'
  if (you === machine) return 'A draw with the machine.'
  return you >= next ? 'The machine got you, but you held off the lazy guess.' : 'The machine got you this time.'
}

const f = (o: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat('en-IN', { ...o, timeZone: 'UTC' })
export const date = (day: string) => { const d = new Date(`${day}T00:00:00Z`); return { number: d.getUTCDate(), week: f({ weekday: 'long' }).format(d), month: f({ month: 'long' }).format(d), year: d.getUTCFullYear(), sunday: !d.getUTCDay() } }
export const nth = (n: number) => { const t = n % 100; return `${n}${t > 10 && t < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] ?? 'th'}` }
/** "3.7 lakh", the way people here say it. */
export const lakh = (n: number) => n >= 1e5 ? `${(n / 1e5).toFixed(1).replace('.0', '')} lakh` : n >= 1000 ? `${Math.round(n / 1000)},000` : String(n)
