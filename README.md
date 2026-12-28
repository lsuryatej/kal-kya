# Kal Kya?

A calendar game about what India looked up. Every day a few Wikipedia pages jump into India's ten most-read. You pick which ones, tear off the page, and see if you beat a small model that only knew what was public the night before.

"Kal" means both yesterday and tomorrow in Hindi, which suits a game where you guess about yesterday and the machine guesses about tomorrow.

## How to play

You get a day and eight pages. None were in the top ten two days before. Circle three, tear the page, see the real list. Five days make a game.

```bash
cd web && npm install && npm run dev      # http://localhost:5241
```

## Where the lists come from

[Wikimedia's daily "top pages by country"](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/) for India, which is public domain. Counts are rounded up by Wikimedia, and pages with too few different readers are left out, both to protect readers. Days run on UTC, so 5:30 in the morning to 5:30 the next in India.

I leave out front pages and search pages, adult pages, betting, and piracy sites.

## The machine

Most of the top ten is the same as the day before, so guessing the whole list is easy and says little. The hard part is the newcomers, so that is all the machine is marked on.

It looks at every page outside the last known top ten and asks how it has been doing: how close it is, whether it is climbing, how it did on the same weekday last week, whether it is a film or a TV season. It also knows dates anybody could look up ahead of time, from Wikidata: releases, birthdays and anniversaries. Boosted trees turn that into a chance of making the top ten. I also tried logistic regression and a random forest, which did a little worse on the days I chose with.

**The night-before rule.** A day's list comes out some hours after the day ends. So the night before a day, the newest list out is from two days before it. The machine never sees a newer list, in training or in scoring. One soft spot: release dates are the ones on Wikidata today, and a few may have been moved after the night in question.

I chose the model on days up to 30 September 2026. The score below uses only later days, and the model is trained again every two weeks on what had happened by then. I had seen an early version's score on some of those later days, and changed nothing because of it.

<!-- score --><!-- /score -->

## The sealed guess

Scoring on old days is easy to fool yourself with. So `tools/pack.py` also writes the machine's three picks for a day that has not begun to `guesses/<day>.json`. The file is written once and never changed, and the commit shows when.

## Update it

```bash
uv sync
uv run python tools/fetch.py              # new lists, a few seconds apart because Wikimedia turns away anyone faster
uv run python tools/facts.py              # dates for pages it has not met before
uv run python tools/pack.py               # the game's days, the score above, and the next sealed guess
```

## What it can't do

- It doesn't read the news. It can see a page climbing, but not that somebody will win a match tonight.
- It can't say why people looked something up.
- Wikipedia readers in India are not all of India. Most of the list is English pages.
- The game picks its wrong answers from the same part of the list as the right ones, so the game's score and the open score above are different tests.
