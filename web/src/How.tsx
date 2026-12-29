import { useEffect, useRef, type ReactNode } from 'react'
import { date, type Data } from './game.ts'

export function How({ data, close, icon }: { data: Data; close(): void; icon: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null), { score } = data, a = date(score.from), b = date(score.to), [, low, high] = score.open.gap
  useEffect(() => { ref.current?.showModal() }, [])
  const shut = () => ref.current?.close()
  return <dialog ref={ref} onClose={close} aria-labelledby="how"><div className="page">
    <button className="shut" onClick={shut} aria-label="Close">{icon}</button>
    <h2 id="how">How to play</h2>
    <ol><li>You see a real date and eight Wikipedia pages.</li><li>Three of them were in India's top 10 most-read pages that day. Tap the three you think it was.</li><li>See the answers, then go to the next day. A game is five days.</li></ol>
    <p>You don't need to know the answer. Think about what would make lots of people look something up: a film that just came out, a cricketer after a big match, a name in the news.</p>
    <h3>Where do the answers come from?</h3>
    <p>Wikipedia counts how often each page is opened, and publishes the most-opened ones in India for every day. These are those lists. Nothing is made up.</p>
    <p>The three answers are always pages that had just jumped into the top 10. Ones that were already there two days earlier are left out, because they'd be too easy.</p>
    <h3>Who is the computer?</h3>
    <p>A small program that learned from older lists. For each day, it only sees what anyone could have known the night before: how pages were doing until then, and dates like film releases. It can't read the news and you can, so use that.</p>
    <h3>Is the computer any good?</h3>
    <p>{low > 0 ? 'A little.' : high < 0 ? 'No. A very simple trick does better.' : "It's too close to say."} In a harder test it had to pick three pages itself, without the eight choices. It got {score.open.machine.toFixed(2)} of 3 right on an average day. Just picking the three pages right below the top 10 gets {score.open.next.toFixed(2)}. That was over {score.days} days, {a.number} {a.month} to {b.number} {b.month} {b.year}.</p>
    <p>It's hard because news comes out of nowhere. {score.origins['outside the top fifty']}% of the pages that jumped into the top 10 weren't even in the top 50 two days earlier.</p>
    <h3>What does Kal Kya mean?</h3>
    <p>"Kya" is Hindi for "what", and "kal" means both yesterday and tomorrow. You guess about days that are over. The computer also makes a guess for a day that hasn't started, and you'll see it at the end of a game.</p>
    <h3>The small print</h3>
    <p className="quiet">The counts are from <a href="https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/">Wikimedia</a>, which rounds them up. A day runs from 5:30 am to 5:30 am. Adult, betting and piracy pages are left out. Page descriptions are from Wikipedia, under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, and dates like film releases are from Wikidata. Your guesses stay in your browser. This game isn't made by Wikipedia. Software <a href="./licences.md">licences</a>.</p>
    <p><button className="big" onClick={shut}>Got it</button></p>
  </div></dialog>
}
