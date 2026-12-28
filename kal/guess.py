"""Names the pages that will break into the top ten, from the lists that were already out the night before."""
import numpy as np

from .lists import back

GAP = 2  # The night before a day, the newest list out is from two days before it.
SPAN = 9  # How many lists back it looks, so the same weekday last week is in view.
KEEP = 150  # Pages lower than this in every list it can see almost never jump into the top ten.
PICKS = 3
FILM = ("film)", "_series)", "season_")


def known(lists, day):
    """The lists that are out, newest first. A day with no list counts as empty."""
    return [lists.get(back(day, GAP + i), []) for i in range(SPAN)]


def ready(lists, day):
    return all(back(day, GAP + i) in lists for i in range(3)) and back(day, 7) in lists


def top(lists, day, n=10):
    return [p for p, _ in lists[day][:n]]


def features(lists, day):
    """Every page outside the last known top ten that is worth a thought, and how it has been doing.
    Views are logs, measured against the tenth page of the same day: 0 is just good enough, -1 is about a third of the way."""
    past = known(lists, day); line = [np.log(l[9][1]) if len(l) > 9 else 0 for l in past]
    views, place = [dict(l) for l in past], [{p: i for i, (p, _) in enumerate(l)} for l in past]
    floor = [(np.log(l[-1][1]) - 0.3 if l else 0) - t for l, t in zip(past, line)]
    now = set(top({day: past[0]}, day)); week = 7 - GAP  # past[week] is the same weekday, a week earlier
    pages = [p for p in dict.fromkeys(p for l in (*past[:4], past[week], past[week - 1]) for p, _ in l[:KEEP]) if p not in now]
    rows = []
    for p in pages:
        v = [np.log(d[p]) - t if p in d else f for d, t, f in zip(views, line, floor)]; here = [p in d for d in views]
        rows.append([v[0], v[1], v[2], v[0] - v[1], v[1] - v[2], max(v), v[0] - max(v), np.log1p(place[0].get(p, 400)), sum(r.get(p, 400) < 10 for r in place), sum(here), not any(here[2:]),
                     v[week], v[week] - v[week + GAP], v[week - 1], any(k in p[1] for k in FILM), "season_" in p[1], str(day.year) in p[1], p[0] != "en", day.weekday() >= 5, day.weekday() == 4])
    return pages, np.array(rows, float)


def newcomers(lists, day):
    return set(top(lists, day)) - set(top(lists, back(day, GAP)))


def next_in_line(lists, day):
    """The simplest guess: whoever was just outside the top ten."""
    return [p for p, _ in lists[back(day, GAP)][10:10 + PICKS]]


def biggest_climb(lists, day):
    pages, F = features(lists, day)
    return [pages[i] for i in np.argsort(-F[:, 3])[:PICKS]]


def train(lists, days, make):
    X, y = [], []
    for d in days:
        pages, F = features(lists, d); new = newcomers(lists, d); X.append(F); y += [p in new for p in pages]
    return make().fit(np.vstack(X), np.array(y))


def guess(model, lists, day):
    """Every page it considered, likeliest first, with its chance of making the top ten."""
    pages, F = features(lists, day); chance = model.predict_proba(F)[:, 1]
    return [(pages[i], float(chance[i])) for i in np.argsort(-chance)]
