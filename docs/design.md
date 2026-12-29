# Kal Kya: what will India look up tomorrow?

A wall calendar you tear pages off. Each page is a day. You get eight Wikipedia pages, find the three that were in India's top 10 most-read that day, and see the real list.

## Who it is for

Anyone with a phone and one minute. The pages are films, cricketers, festivals and news.

## Decisions

- **Only newcomers count.** My first version asked for the whole top ten. Copying the last list got more than half of it right, and no model clearly beat that. The question worth asking is who breaks in.
- **Three picks from eight.** Three of the eight are always right, so the rules fit in one line. It used to be two to four, which took a paragraph to explain. The wrong ones come from the same part of the list as the right ones, so their old place gives nothing away. An earlier version used the machine's own favourite mistakes as the wrong ones, which made the machine score worse than chance at its own game.
- **The night-before rule.** Lists come out hours after a day ends, so a guess for a day may only use lists from two days before or earlier. A test turns every newer list upside down and checks the guess does not change.
- **Settings are chosen on earlier days**, up to 30 September 2026. The score shown comes from later ones.
- **A sealed guess.** Written before the day begins, never edited, dated by its commit.
- **Something lazy to beat.** Whoever stood just outside the ten. If the machine can't beat that, the page says so.

## Left out

- A language model reading the news. It would probably help more than anything else here, but it could not be tested fairly on past days, because it may already know what happened.
- Pages about killings, attacks and disasters are never put in a question. They stay on the real lists.
- Any claim about why a page was read. Accounts, prizes, reading anyone's own history.
