# Kal Kya: what will India look up tomorrow?

Every night a small forecaster seals its guess at the ten Wikipedia pages people in India will read most the next day. You can play against it. When the real list comes out, everyone gets marked, including someone who only copied the last list.

## Who it is for

Anyone with a phone and one minute. No Wikipedia knowledge needed: the pages are films, cricketers, festivals and news.

## What a round is

1. Twelve pages. Some were in the last known top ten, some were climbing, some were not there at all.
2. Pick the five you think made the top ten on the day in question.
3. See the real list, your hits, the forecaster's hits and the copycat's hits.

Past days can be played at once. Tonight's sealed guess can be played too, and is marked when the day is over.

## What counts

- **Newcomers.** Most of the top ten is the same as last time, so copying looks clever. The score that matters is how many pages that were not in the last known top ten get called in advance.
- **Copycat.** The last known list, handed in unchanged. The forecaster has to beat it or the page says it did not.
- **No peeking.** A guess for a day may only use lists that were published before that day began. Wikimedia publishes a day's list many hours after the day ends, so there is a gap, and the tests keep the same gap.
- Settings are chosen on earlier days. The score shown comes from later days, run once.

## The forecaster

A small model that ranks pages by how they moved in the last known lists: rank, views, how fast they are climbing, how long they have been around, weekday. No language model writes the list. An agent that also reads the news calendar is a later step and has to earn its place against this one.

## Data

Wikimedia's daily most-read lists for India (CC0), one polite request at a time. Views are rounded up by Wikimedia. Adult pages, search pages and pages that are clearly not topics are left out by a written list, kept in the repo.

## Not doing

Reading anyone's own history, accounts, prizes or money, any claim about why a page was read.
