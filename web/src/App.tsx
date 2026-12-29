import { QuestionIcon, XIcon } from '@phosphor-icons/react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { date, deal, lakh, mark, PICKS, sum, verdict, type Data, type Day, type Mark } from './game.ts'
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
  return <dl className="scores">{([['You', m.you], ['Computer', m.machine]] as const).map(([who, n]) => <div key={who}><dt>{who}</dt><dd>{n}<small> of {of}</small></dd></div>)}</dl>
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
    const t = sum(marks), text = `I found ${t.you} of the ${marks.length * PICKS} Wikipedia pages India was busy reading. A computer found ${t.machine}. Your turn:`, url = location.href.split('#')[0]!
    try { if (navigator.share) await navigator.share({ text, url }); else { await navigator.clipboard.writeText(`${text} ${url}`); setCopied('Copied. Paste it anywhere.') } } catch (e) { if ((e as Error).name !== 'AbortError') setCopied('Could not copy it. Try again.') }
  }

  function front(): ReactNode {
    if (broken) return <><h1 tabIndex={-1}>The game didn't load</h1><p>Check your connection, then try again.</p><button className="big" onClick={get}>Try again</button></>
    if (step === 'cover' || !data) return <div className="cover">
      <p className="kal" lang="hi" aria-hidden="true">कल क्या?</p>
      <h1 tabIndex={-1}>Guess what India was reading on Wikipedia</h1>
      <p>You get a real date and eight Wikipedia pages. Three of them were in India's top 10 most-read that day. Find those three.</p>
      <p>A computer guesses too. Try to beat it.</p>
      <div className="row"><button className="big" disabled={!data} onClick={() => tear(start)}>{data ? 'Start playing' : 'Loading the game'}</button><button className="plain" onClick={() => setHow(true)}>How to play</button></div>
    </div>
    if (step === 'end') { const t = sum(marks), s = data.sealed; return <div className="end">
      <h2 tabIndex={-1}>{verdict(t)}</h2><Scores m={t} of={marks.length * PICKS} />
      {s && <section><h3>The computer's guess for {date(s.day).week}, {date(s.day).number} {date(s.day).month}</h3>
        <p>It thinks these three pages will jump into India's top 10:</p>
        <ol className="sealed">{s.machine.map((g, i) => <li key={g.page}><span><Ring n={i} />{name(g.page)}</span></li>)}</ol>
        <p className="quiet">It locked this in on {new Intl.DateTimeFormat('en-IN', { hour: 'numeric', minute: '2-digit', day: 'numeric', month: 'long', timeZone: 'Asia/Kolkata' }).format(new Date(s['sealed at']))}, before Wikipedia started counting for that day.</p></section>}
      <div className="row"><button className="big" onClick={() => tear(start)}>Play again</button><button className="plain" onClick={share}>Share my score</button></div>{copied && <p role="status">{copied}</p>}
    </div> }
    if (step === 'list') { const m = marks.at(-1)!, most = day!.top[0]!.views, mine = new Set(picks.map(i => day!.options[i]!.page)), answers = new Set(day!.options.filter(o => o.new).map(o => o.page)), missed = picks.filter(i => !day!.options[i]!.new); return <div className="list">
      <Head day={day!.day} small /><h2 tabIndex={-1}>{m.you === PICKS ? 'You found all three!' : m.you ? `You found ${m.you} of the ${PICKS}` : 'None right this time'}</h2>
      <Scores m={m} of={PICKS} />
      <div className="caption"><h3>India's top 10 that day</h3><p className="quiet">Times opened</p></div>
      <ol className="top">{day!.top.map((t, i) => <li key={t.page} className={!answers.has(t.page) ? '' : mine.has(t.page) ? 'got' : 'missed'}>
        <span className="bar" style={{ transform: `scaleX(${Math.max(0.02, t.views / most)})`, animationDelay: `${300 + i * 45}ms` }} aria-hidden="true" />
        <span className="name"><span className="who">{mine.has(t.page) && <Ring n={i} />}{name(t.page)}</span>{answers.has(t.page) && <em>{mine.has(t.page) ? 'You got it' : 'You missed this'}</em>}</span><span className="views">{lakh(t.views)}</span></li>)}</ol>
      {missed.length > 0 && <p className="quiet">Your wrong {missed.length > 1 ? 'guesses' : 'guess'}: {missed.map(i => name(day!.options[i]!.page)).join(', ')}.</p>}
      <button className="big" onClick={() => tear(on)}>{at + 1 < round.length ? 'Next day' : 'See your final score'}</button>
    </div> }
    const left = PICKS - picks.length
    return <div className="pick">
      <Head day={day!.day} />
      <div className="ask"><h2 tabIndex={-1}>Which three was India reading that day?</h2><p className="quiet">Three of these Wikipedia pages were in India's top 10 most-read. Tap your three.</p>
        <ul>{day!.options.map((o, i) => { const on = picks.includes(i), p = data.pages[o.page]; return <li key={o.page}><button aria-pressed={on} disabled={!on && !left} onClick={() => pick(i)}>
          <span className="name"><b>{on && <Ring n={i} />}{name(o.page)}</b>{p?.about && <small>{p.about}</small>}</span></button></li> })}</ul>
        <button className="big" disabled={left > 0} onClick={() => tear(show)}>{left ? `Pick ${left} more` : 'Show the answers'}</button></div>
    </div>
  }

  return <main>
    <header>{step !== 'cover' ? <button className="home" onClick={() => setStep('cover')}>Kal Kya?</button> : <span />}{step === 'pick' || step === 'list' ? <p>Day {at + 1} of {round.length}</p> : <span />}<button className="link" onClick={() => setHow(true)}><QuestionIcon size={20} weight="bold" />How to play</button></header>
    <div className="calendar">
      <div className="binding" aria-hidden="true"><i /><i /></div>
      <article className="sheet" ref={sheet} key={`${step}${at}`}>{front()}</article>
      {falling && <div className="sheet falling" aria-hidden="true" inert onAnimationEnd={e => { if (e.target === e.currentTarget) setFalling(null) }}>{falling}</div>}
      <div className="under" aria-hidden="true" />
    </div>
    {how && data && <How data={data} close={() => setHow(false)} icon={<XIcon size={22} weight="bold" />} />}
  </main>
}
