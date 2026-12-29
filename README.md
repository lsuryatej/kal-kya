# Kal Kya?

![A tear-off wall calendar page with eight names, three of them circled in blue pen](docs/kal-kya.png)

**[Play it here](https://lsuryatej.github.io/kal-kya/)**

A guessing game about what India reads on Wikipedia. You get a real date and eight pages. Three of them were in India's top 10 most-read that day, and you have to find them. A small model plays against you, knowing only what was public the night before.

"Kal" means both yesterday and tomorrow in Hindi, which suits a game where you guess about yesterday and the machine guesses about tomorrow.

## How to play

Tap the three pages you think it was, see the real top 10, go to the next day. Five days make a game. The three answers are always pages that had just jumped in: anything already in the top 10 two days earlier is left out, because it would be too easy.

```bash
cd web && npm install && npm run dev      # http://localhost:5241
```

## Where the lists come from

[Wikimedia's daily "top pages by country"](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/) for India, which is public domain. Counts are rounded up by Wikimedia, and pages with too few different readers are left out, both to protect readers. Days run on UTC, so 5:30 in the morning to 5:30 the next in India.

The one-line page descriptions are from Wikipedia, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Release dates, birthdays and anniversaries are from Wikidata, which is public domain.

I leave out front pages and search pages, adult pages, betting, and piracy sites.

## The machine

Most of the top ten is the same as the day before, so guessing the whole list is easy and says little. The hard part is the newcomers, so that is all the machine is marked on.

It looks at every page outside the last known top ten and asks how it has been doing: how close it is, whether it is climbing, how it did on the same weekday last week, whether it is a film or a TV season. It also knows dates anybody could look up ahead of time, from Wikidata: releases, birthdays and anniversaries. Boosted trees turn that into a chance of making the top ten. I also tried logistic regression and a random forest, which did a little worse on the days I chose with.

**The night-before rule.** A day's list comes out some hours after the day ends. So the night before a day, the newest list out is from two days before it. The machine never sees a newer list, in training or in scoring. One soft spot: release dates are the ones on Wikidata today, and a few may have been moved after the night in question.

I chose the model on days up to 30 September 2026. The score below uses only later days, and the model is trained again every two weeks on what had happened by then. The trees involve a little chance, so I tried five seeds: the machine's score ran from 0.81 to 0.88, and the one below is seed 0. I had seen an early version's score on some of those later days, and changed nothing because of it.

<!-- score -->
88 days, 2026-10-01 to 2026-12-27, each guessed the way it would have been the night before. On average 4.73 pages broke in each day.

| Three picks a day | Right, picking any page | Right, picking from the game's eight |
|---|---|---|
| The machine | 0.82 | 1.61 |
| Lazy guess: whoever stood highest outside the ten | 0.51 | 1.30 |
| Picking blind | | 1.12 |

On the same days the machine got +0.31 pages a day against the lazy guess (95% range +0.17 to +0.45).

**Why it is this hard.** Over 467 days, 54% of the pages that broke in were not even in the top fifty on the newest list out. That is news, and no list shows it coming. I also expected birthdays to matter. They don't: when a page that had once been in the top ten had its birthday or anniversary, it broke in 7 times out of 290.
<!-- /score -->

## The sealed guess

Scoring on old days is easy to fool yourself with. So `tools/pack.py` also writes the machine's three picks for a day that has not begun to `guesses/<day>.json`. The file is written once and never changed, and the commit shows when. The first one, for 29 December 2026, was made by an earlier version, before it knew about release dates. It stays as it is.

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

## Licence

The code is under the [MIT licence](LICENSE). The data keeps the terms given above.
