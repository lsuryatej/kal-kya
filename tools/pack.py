"""Builds the game's days and tonight's sealed guess.

    python tools/pack.py

Writes web/public/days.json. A guess for a day that has not begun is also written to guesses/<day>.json, once, and never changed.
"""
import hashlib
import json
import random
import re
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from kal.guess import GAP, PICKS, dates, facts, guess, newcomers, next_in_line, past_of, ready, top, train
from kal.lists import back, load

SHOWN, OPTIONS, EVERY = 42, 8, 14
SCORED_FROM = date(2026, 10, 1)  # everything was chosen on days before this one, with tools/try.py
MODEL = lambda: HistGradientBoostingClassifier(max_iter=80, learning_rate=0.06, max_leaf_nodes=8, min_samples_leaf=40, l2_regularization=5, random_state=0)
key = lambda p: f"{p[0]}:{p[1]}"
# Real and on the lists, but not something to make a guessing game of.
GRIM = re.compile(r"\brape|murder|killing|suicide|massacre|attacks?\b|bombing|\bcrash|stampede|lynching|death_of|terror", re.I)


def question(lists, day, ranked):
    """Eight pages: three that broke in, always three so the rules fit in one line, and five like them that did not. All were on a list that was already out."""
    new, chance, dice = newcomers(lists, day), dict(ranked), random.Random(str(day))
    place = {p: i + 1 for i, (p, _) in enumerate(lists[back(day, GAP)])}
    right = [p for p in top(lists, day) if p in new and p in chance and not GRIM.search(p[1])][:PICKS]
    if len(right) < PICKS:
        return None
    # A wrong page comes from the same stretch of the list as one of the right ones, so its old place gives nothing away.
    stretch = lambda p: next(i for i, end in enumerate((20, 40, 100, 9999)) if place.get(p, 9998) <= end)
    others, wrong = [p for p in chance if p not in new and not GRIM.search(p[1])], []
    while len(wrong) < OPTIONS - len(right):
        like = stretch(right[len(wrong) % len(right)])
        pool = [p for p in others if p not in wrong and stretch(p) == like] or [p for p in others if p not in wrong]
        wrong.append(dice.choice(pool))
    options = right + wrong; dice.shuffle(options)
    return {"options": [{"page": key(p), "new": p in new} for p in options],
            "machine": sorted(range(len(options)), key=lambda i: -chance[options[i]])[:PICKS],
            "next": sorted(range(len(options)), key=lambda i: place.get(options[i], 999))[:PICKS]}


def write_score(s):
    """The README's numbers come from here, so they cannot drift from the code."""
    path, o, e, g = ROOT / "README.md", s["open"], s["same eight"], s["origins"]
    text = f"""
{s['days']} days, {s['from']} to {s['to']}, each guessed the way it would have been the night before. On average {s['new a day']} pages broke in each day.

| Three picks a day | Right, picking any page | Right, picking from the game's eight |
|---|---|---|
| The machine | {o['machine']:.2f} | {e['machine']:.2f} |
| Lazy guess: whoever stood highest outside the ten | {o['next']:.2f} | {e['next']:.2f} |
| Picking blind | | {e['luck']:.2f} |

On the same days the machine got {o['gap'][0]:+.2f} pages a day against the lazy guess (95% range {o['gap'][1]:+.2f} to {o['gap'][2]:+.2f}).

**Why it is this hard.** Over {g['days']} days, {g['outside the top fifty']}% of the pages that broke in were not even in the top fifty on the newest list out. That is news, and no list shows it coming. I also expected birthdays to matter. They don't: when a page that had once been in the top ten had its birthday or anniversary, it broke in {g['own day and broke in']} times out of {g['own day']}.
"""
    path.write_text(re.sub(r"<!-- score -->.*?<!-- /score -->", lambda _: f"<!-- score -->{text}<!-- /score -->", path.read_text(), flags=re.S))


def gap(a, b):
    """The mean difference, and its range when the days are drawn again in runs of seven, since neighbouring days are alike."""
    d, dice = np.array(a, float) - np.array(b, float), np.random.default_rng(0)
    starts = dice.integers(0, len(d) - 6, (4000, len(d) // 7 + 1)); draws = d[(starts[:, :, None] + np.arange(7)).reshape(4000, -1)[:, :len(d)]].mean(1)
    return [round(float(x), 2) for x in (d.mean(), *np.percentile(draws, [2.5, 97.5]))]


def origins(lists, days):
    """Where the pages that broke in had been, on the newest list out the night before."""
    far, all_, own, own_hit = 0, 0, 0, 0; past = past_of(lists)
    for d in days:
        last = back(d, GAP); place = {p: i for i, (p, _) in enumerate(lists[last])}; new = newcomers(lists, d)
        all_ += len(new); far += sum(place.get(p, 9999) >= 50 for p in new)
        day_of = [p for p in facts() if dates(p, d)[0] and place.get(p, 9999) >= 10 and past.of(p, last)[0] < 10]; own += len(day_of); own_hit += sum(p in new for p in day_of)
    return {"days": len(days), "new": all_, "outside the top fifty": round(100 * far / all_), "own day": own, "own day and broke in": own_hit}


def main(describe=True):
    lists = load(); days = [d for d in sorted(lists) if ready(lists, d)]; marked = [d for d in days if d >= SCORED_FROM]
    out, open_hits, same_hits = [], {"machine": [], "next": []}, {"machine": [], "next": [], "luck": []}
    for a in range(0, len(marked), EVERY):
        model = train(lists, [d for d in days if d <= marked[a] - timedelta(days=GAP)], MODEL)
        for d in marked[a:a + EVERY]:
            ranked, new = guess(model, lists, d), newcomers(lists, d)
            open_hits["machine"].append(len(new & {p for p, _ in ranked[:PICKS]})); open_hits["next"].append(len(new & set(next_in_line(lists, d))))
            q = question(lists, d, ranked)
            if not q:
                continue
            for who in ("machine", "next"):
                same_hits[who].append(sum(q["options"][i]["new"] for i in q[who]))
            same_hits["luck"].append(PICKS * sum(o["new"] for o in q["options"]) / OPTIONS)
            out.append({"day": str(d), "options": q["options"], "machine": q["machine"], "top": [{"page": key(p), "views": n, "new": p in new} for p, n in lists[d][:10]]})
    out = out[-SHOWN:]
    now, last = datetime.now(UTC), max(lists); target = last + timedelta(days=GAP); sealed = None
    if datetime(target.year, target.month, target.day, tzinfo=UTC) > now:
        path = ROOT / "guesses" / f"{target}.json"
        if not path.exists():
            ranked = guess(train(lists, [d for d in days if d <= last], MODEL), lists | {target: []}, target)
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps({"day": str(target), "newest list used": str(last), "made by": "boosted trees with release dates", "sealed at": now.isoformat(timespec="seconds"), "machine": [{"page": key(p), "chance": round(c, 3)} for p, c in ranked[:PICKS]], "next in line": [key(p) for p, _ in lists[last][10:10 + PICKS]]}, ensure_ascii=False, indent=1))
    for path in sorted((ROOT / "guesses").glob("*.json"))[-1:]:
        sealed = json.loads(path.read_text()) | {"hash": hashlib.sha256(path.read_bytes()).hexdigest()}
    pages = {tuple(x["page"].split(":", 1)) for d in out for x in d["options"] + d["top"]} | ({tuple(g["page"].split(":", 1)) for g in sealed["machine"]} if sealed else set())
    kept = {}
    if describe:
        from describe import about
        kept = about(sorted(pages))
    names = {key(p): kept.get(key(p), {"name": p[1].replace("_", " "), "about": ""}) for p in sorted(pages)}
    mean = lambda x: round(float(np.mean(x)), 2)
    score = {"days": len(marked), "from": str(marked[0]), "to": str(marked[-1]), "new a day": mean([len(newcomers(lists, d)) for d in marked]), "open": {**{k: mean(v) for k, v in open_hits.items()}, "gap": gap(open_hits["machine"], open_hits["next"])},
             "origins": origins(lists, days), "same eight": {"days": len(same_hits["machine"]), **{k: mean(v) for k, v in same_hits.items()}}}
    (ROOT / "web/public").mkdir(parents=True, exist_ok=True)
    (ROOT / "web/public/days.json").write_text(json.dumps({"score": score, "sealed": sealed, "pages": names, "days": out}, ensure_ascii=False, separators=(",", ":")))
    write_score(score)
    print(json.dumps(score, indent=1)); print("sealed:", sealed and (sealed["day"], [g["page"] for g in sealed["machine"]]))


if __name__ == "__main__":
    main("--no-text" not in sys.argv)
