import { useEffect, useRef, type ReactNode } from 'react'
import { date, type Data } from './game.ts'

export function How({ data, close, icon }: { data: Data; close(): void; icon: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null), { score } = data, a = date(score.from), b = date(score.to), [, low, high] = score.open.gap
  useEffect(() => { ref.current?.showModal() }, [])
  const shut = () => ref.current?.close()
  return <dialog ref={ref} onClose={close} aria-labelledby="how"><div className="page">
    <button className="shut" onClick={shut} aria-label="Close">{icon}</button>
    <h2 id="how">A guessing game made from real reading</h2>
    <p>Wikipedia publishes which pages were read most in India each day. Most of the top ten stays put. The fun part is the few that jump in: a film on its Friday, a cricketer after a big night, a law everyone is suddenly arguing about.</p>
    <h3>How to play</h3>
    <ul><li>You get a day and eight pages. None were in the top ten two days before.</li><li>Circle the three you think broke in. Sometimes two did, sometimes four.</li><li>Tear off the page to see the real list. Five days make a game.</li></ul>
    <h3>Who you're up against</h3>
    <p><b>The machine</b> is a small model that has studied how pages climb and fall. It sees the lists that were already out the night before, and dates anyone could look up, like a film's release. It doesn't read the news, so you have an edge.</p>
    <p><b>The lazy guess</b> takes whichever three stood highest. If the machine can't beat that, it isn't worth much.</p>
    <h3>Is the machine any good?</h3>
    <p>{low > 0 ? 'A little.' : high < 0 ? 'No, the lazy guess is better.' : "Too close to call so far."} Left to pick any page at all, not just from eight, it got {score.open.machine.toFixed(2)} of 3 right a day. The lazy guess got {score.open.next.toFixed(2)}. That's over {score.days} days, {a.number} {a.month} to {b.number} {b.month} {b.year}, and each day was guessed using only earlier ones.</p>
    <p>It's hard for a reason. Over {score.origins.days} days, {score.origins['outside the top fifty']}% of the pages that broke in weren't even in the top fifty two days before. That's news, and no list shows it coming. Birthdays don't help either: {score.origins['own day']} times, a page that had once been in the top ten had its own day, and {score.origins['own day and broke in'] === 1 ? 'it broke back in once' : `it broke back in ${score.origins['own day and broke in']} times`}.</p>
    <p>It also saves a guess for a day that hasn't started yet. That is the real test, and it has only just begun.</p>
    <h3>Good to know</h3>
    <p>Counts come from <a href="https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/">Wikimedia</a>, which rounds them up. The one-line descriptions are from Wikipedia, under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, and release dates are from Wikidata. Days run from 5:30 in the morning to 5:30 the next. Adult pages, betting and piracy sites are left out. A page being read a lot doesn't say why. Nothing you do here is sent anywhere; your browser remembers which days you've played. The game isn't connected to Wikipedia. Software <a href="./licences.md">licences</a>.</p>
    <p><button className="big" onClick={shut}>Back to the calendar</button></p>
  </div></dialog>
}
