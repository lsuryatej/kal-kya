"""Names the pages that will break into the top ten, from the lists that were already out the night before
and from dates anybody could look up ahead of time: birthdays, releases, anniversaries."""
import json
from bisect import bisect_right
from datetime import date
from functools import lru_cache
from pathlib import Path

import numpy as np

from .lists import back

GAP = 2  # The night before a day, the newest list out is from two days before it.
SPAN = 9  # How many lists back it looks, so the same weekday last week is in view.
KEEP = 150  # Pages lower than this in every list it can see almost never jump into the top ten.
PICKS = 3
FILM = ("film)", "_series)", "season_")


@lru_cache
def facts():
    """{page: (yearly days as {(month, day): first year}, release days)}"""
    path, out = Path(__file__).resolve().parent.parent / "data/facts.json", {}
    for k, v in (json.loads(path.read_text()) if path.exists() else {}).items():
        yearly = {(int(d[5:7]), int(d[8:10])): int(d[:4]) for kind in ("born", "on", "starts") for d in v.get(kind, []) if d[5:] != "01-01"}
        out_on = [date.fromisoformat(d) for d in v.get("out", []) if d[5:] not in ("01-01", "12-31") and "1900" < d[:4] < "2100"]
        if yearly or out_on:
            out[tuple(k.split(":", 1))] = yearly, out_on
    return out


class Past:
    """How high each page has ever been, as it stood on any given day."""

    def __init__(self, lists):
        self.rows = {}
        for d in sorted(lists):
            for i, (p, _) in enumerate(lists[d]):
                days, best, tops = self.rows.setdefault(p, ([], [], []))
                days.append(d); best.append(min(i, best[-1] if best else 999)); tops.append((tops[-1] if tops else 0) + (i < 100))

    def of(self, page, last):
        days, best, tops = self.rows.get(page, ([], [], [])); i = bisect_right(days, last)
        return (best[i - 1], tops[i - 1], (last - days[i - 1]).days) if i else (999, 0, 999)


_past = {}


def past_of(lists):
    if _past.get("of") is not lists or _past["n"] != len(lists):
        _past.update(of=lists, n=len(lists), v=Past(lists))
    return _past["v"]


def dates(page, day):
    """Does this page have a day of its own on, just before or just after this one? And how far off is its release?"""
    yearly, out = facts().get(page, ({}, []))
    near = {n: yearly.get((back(day, n).month, back(day, n).day)) for n in (-1, 0, 1)}
    gap = min(((day - o).days for o in out), key=abs, default=999)
    return [near[0] is not None, near[-1] is not None or near[1] is not None, bool(near[0]) and (day.year - near[0]) % 10 == 0, *(gap == n for n in (-1, 0, 1, 2)), -7 <= gap <= 7, gap == 999]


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
    last, old = back(day, GAP), past_of(lists)  # and any page it has met before whose day this is
    have = now | set(pages)
    pages += [p for p in facts() if p not in have and any(dates(p, day)[k] for k in (0, 3, 4, 5)) and old.of(p, last)[1] > 0]
    rows = []
    for p in pages:
        v = [np.log(d[p]) - t if p in d else f for d, t, f in zip(views, line, floor)]; here = [p in d for d in views]
        rows.append([v[0], v[1], v[2], v[0] - v[1], v[1] - v[2], max(v), v[0] - max(v), np.log1p(place[0].get(p, 400)), sum(r.get(p, 400) < 10 for r in place), sum(here), not any(here[2:]),
                     v[week], v[week] - v[week + GAP], v[week - 1], any(k in p[1] for k in FILM), "season_" in p[1], str(day.year) in p[1], p[0] != "en", day.weekday() >= 5, day.weekday() == 4, *dates(p, day), *old.of(p, last)])
    return pages, np.array(rows, float)


_made = {}


def look(lists, day):
    """features, worked out once per day for lists that do not change."""
    if _made.get("of") is not lists or _made["n"] != len(lists):
        _made.clear(); _made.update(of=lists, n=len(lists))
    if day not in _made:
        _made[day] = features(lists, day)
    return _made[day]


def newcomers(lists, day):
    return set(top(lists, day)) - set(top(lists, back(day, GAP)))


def next_in_line(lists, day):
    """The simplest guess: whoever was just outside the top ten."""
    return [p for p, _ in lists[back(day, GAP)][10:10 + PICKS]]


def biggest_climb(lists, day):
    pages, F = look(lists, day)
    return [pages[i] for i in np.argsort(-F[:, 3])[:PICKS]]


def train(lists, days, make):
    X, y = [], []
    for d in days:
        pages, F = look(lists, d); new = newcomers(lists, d); X.append(F); y += [p in new for p in pages]
    return make().fit(np.vstack(X), np.array(y))


def guess(model, lists, day):
    """Every page it considered, likeliest first, with its chance of making the top ten."""
    pages, F = look(lists, day); chance = model.predict_proba(F)[:, 1]
    return [(pages[i], float(chance[i])) for i in np.argsort(-chance)]
