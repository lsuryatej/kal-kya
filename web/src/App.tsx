import { QuestionIcon, XIcon } from '@phosphor-icons/react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { date, deal, lakh, mark, nth, PICKS, sum, verdict, type Data, type Day, type Mark } from './game.ts'
import { How } from './How.tsx'

type Step = 'cover' | 'pick' | 'list' | 'end'
const SEEN = 'kal-kya-seen'
const seen = (): string[] => { try { return JSON.parse(localStorage.getItem(SEEN) ?? '[]') as string[] } catch { return [] } }
const remember = (d: string) => { try { localStorage.setItem(SEEN, JSON.stringify([...new Set([...seen(), d])])) } catch { /* private window */ } }

/** A ring drawn round a name with a pen, a little different each time. */
function Ring({ n }: { n: number }) {
  const a = [2, 5, 3, 6][n % 4]!, b = [94, 97, 95, 92][n % 4]!
  return <svg className="ring" viewBox="0 0 200 100" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d={`M ${20 + a * 4} ${12 + a} C 90 ${a - 4}, 190 ${a}, 196 48 S 120 ${b + 2}, 60 ${b} S -4 70, 6 40 S 70 ${a + 3}, ${130 + a * 3} ${a + 8}`} /></svg>
}

function Head({ day, small }: { day: string; small?: boolean }) {
  const d = date(day)
  return <div className={`head${small ? ' small' : ''}${d.sunday ? ' sunday' : ''}`}><b className="number">{d.number}</b><p><span className="week">{d.week}</span><span>{d.month} {d.year}</span></p></div>
}

function Scores({ m, of }: { m: Mark; of: number }) {
  return <dl className="scores">{([['You', m.you], ['Machine', m.machine], ['Lazy guess', m.next]] as const).map(([who, n]) => <div key={who}><dt>{who}</dt><dd>{n}<small> of {of}</small></dd></div>)}</dl>
}

export function App() {
  const [data, setData] = useState<Data | null>(null), [broken, setBroken] = useState(false), [step, setStep] = useState<Step>('cover'), [round, setRound] = useState<Day[]>([]), [at, setAt] = useState(0)
  const [picks, setPicks] = useState<number[]>([]), [marks, setMarks] = useState<Mark[]>([]), [how, setHow] = useState(false), [falling, setFalling] = useState<ReactNode>(null), [copied, setCopied] = useState(''), sheet = useRef<HTMLElement>(null)
  const get = () => { setBroken(false); fetch('./days.json').then(r => r.ok ? r.json() : Promise.reject(new Error())).then(setData, () => setBroken(true)) }
  useEffect(get, [])
  // Whoever uses a keyboard or a screen reader lands on the new sheet's heading.
  const first = useRef(true)
  useEffect(() => { if (first.current) { first.current = false; return } sheet.current?.querySelector<HTMLElement>('h1,h2')?.focus({ preventScroll: true }); scrollTo({ top: 0 }) }, [step, at])

  const day = round[at], name = (p: string) => data!.pages[p]?.name ?? p.split(':')[1]!.replaceAll('_', ' ')
  /** Leaves a copy of the sheet on top for a moment, so it can fall away from what is under it. */
  const tear = (then: () => void) => { setFalling(front()); then(); try { navigator.vibrate?.(25) } catch { /* not every phone */ } }
  const start = () => { setRound(deal(data!.days, seen())); setAt(0); setPicks([]); setMarks([]); setCopied(''); setStep('pick') }
  const show = () => { setMarks([...marks, mark(day!, picks)]); remember(day!.day); setStep('list') }
  const on = () => { if (at + 1 < round.length) { setAt(at + 1); setPicks([]); setStep('pick') } else setStep('end') }
  const pick = (i: number) => setPicks(p => p.includes(i) ? p.filter(x => x !== i) : p.length < PICKS ? [...p, i] : p)
  const share = async () => {
    const t = sum(marks), text = `Kal Kya? I got ${t.you} of ${marks.length * PICKS} guessing what India looked up. The machine got ${t.machine}.`, url = location.href.split('#')[0]!
    try { if (navigator.share) await navigator.share({ text, url }); else { await navigator.clipboard.writeText(`${text} ${url}`); setCopied('Copied. Paste it anywhere.') } } catch (e) { if ((e as Error).name !== 'AbortError') setCopied('Could not copy it. Try again.') }
  }

  function front(): ReactNode {
    if (broken) return <><h1 tabIndex={-1}>The lists didn't load</h1><p>Check your connection, then try again.</p><button className="big" onClick={get}>Try again</button></>
    if (step === 'cover' || !data) return <div className="cover">
      <p className="kal" lang="hi" aria-hidden="true">कल क्या?</p>
      <h1 tabIndex={-1}>What did India look up?</h1>
      <p>Every day a few pages shoot into India's ten most-read on Wikipedia. Pick which ones, tear off the page, and see if you beat a machine at it.</p>
      <div className="row"><button className="big" disabled={!data} onClick={() => tear(start)}>{data ? 'Play five days' : 'Loading the lists'}</button><button className="plain" onClick={() => setHow(true)}>What is this?</button></div>
    </div>
    if (step === 'end') { const t = sum(marks), s = data.sealed; return <div className="end">
      <h2 tabIndex={-1}>{verdict(t)}</h2><Scores m={t} of={marks.length * PICKS} />
      {s && <section><h3>The machine has already picked for {date(s.day).week}, {date(s.day).number} {date(s.day).month}</h3>
        <ol className="sealed">{s.machine.map((g, i) => <li key={g.page}><span><Ring n={i} />{name(g.page)}</span></li>)}</ol>
        <p className="quiet">Saved at {new Intl.DateTimeFormat('en-IN', { hour: 'numeric', minute: '2-digit', day: 'numeric', month: 'long', timeZone: 'Asia/Kolkata' }).format(new Date(s['sealed at']))}, before that day's count began.</p></section>}
      <div className="row"><button className="big" onClick={() => tear(start)}>Play five more</button><button className="plain" onClick={share}>Share my score</button></div>{copied && <p role="status">{copied}</p>}
    </div> }
    if (step === 'list') { const m = marks.at(-1)!, most = day!.top[0]!.views, mine = new Set(picks.map(i => day!.options[i]!.page)), missed = picks.filter(i => !day!.options[i]!.new); return <div className="list">
      <Head day={day!.day} small /><h2 tabIndex={-1}>{m.you === PICKS ? 'All three!' : m.you ? `You got ${m.you} of ${PICKS}` : 'None this time'}</h2>
      <Scores m={m} of={PICKS} />
      <ol className="top">{day!.top.map((t, i) => <li key={t.page} className={t.new ? 'new' : ''}>
        <span className="bar" style={{ transform: `scaleX(${Math.max(0.02, t.views / most)})`, animationDelay: `${300 + i * 45}ms` }} aria-hidden="true" />
        <span className="name"><span className="who">{mine.has(t.page) && <Ring n={i} />}{name(t.page)}</span>{t.new && <em>new</em>}{mine.has(t.page) && <span className="sr"> your pick</span>}</span><span className="views">{lakh(t.views)}</span></li>)}</ol>
      {missed.length > 0 && <p className="quiet">Not in the ten: {missed.map(i => name(day!.options[i]!.page)).join(', ')}.</p>}
      <button className="big" onClick={() => tear(on)}>{at + 1 < round.length ? 'Next day' : 'See how you did'}</button>
    </div> }
    const left = PICKS - picks.length
    return <div className="pick">
      <Head day={day!.day} />
      <div className="ask"><h2 tabIndex={-1}>Which three broke into the top ten?</h2><p className="quiet">None were in it two days before. The number is where they stood then.</p>
        <ul>{day!.options.map((o, i) => { const on = picks.includes(i), p = data.pages[o.page]; return <li key={o.page}><button aria-pressed={on} disabled={!on && !left} onClick={() => pick(i)}>
          <span className="name"><b>{on && <Ring n={i} />}{name(o.page)}</b>{p?.about && <small>{p.about}</small>}</span><span className="was">{o.was ? nth(o.was) : <span title="Not on that list">off list</span>}</span></button></li> })}</ul>
        <button className="big" disabled={left > 0} onClick={() => tear(show)}>{left ? `Circle ${left} more` : 'Tear off the page'}</button></div>
    </div>
  }

  return <main className={step}>
    <header>{step !== 'cover' ? <button className="home" onClick={() => setStep('cover')}>Kal Kya?</button> : <span />}{step === 'pick' || step === 'list' ? <p>Day {at + 1} of {round.length}</p> : <span />}<button className="link" onClick={() => setHow(true)}><QuestionIcon size={20} weight="bold" />What is this?</button></header>
    <div className="calendar">
      <div className="binding" aria-hidden="true"><i /><i /></div>
      <article className="sheet" ref={sheet} key={`${step}${at}`}>{front()}</article>
      {falling && <div className="sheet falling" aria-hidden="true" inert onAnimationEnd={e => { if (e.target === e.currentTarget) setFalling(null) }}>{falling}</div>}
      <div className="under" aria-hidden="true" />
    </div>
    {how && data && <How data={data} close={() => setHow(false)} icon={<XIcon size={22} weight="bold" />} />}
  </main>
}
