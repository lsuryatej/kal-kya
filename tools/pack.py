"""Builds the game's days and tonight's sealed guess.

    python tools/pack.py

Writes web/public/days.json. A guess for a day that has not begun is also written to guesses/<day>.json, once, and never changed.
"""
import hashlib
import json
import random
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import numpy as np
from sklearn.ensemble import RandomForestClassifier

from kal.guess import GAP, PICKS, guess, newcomers, next_in_line, ready, top, train
from kal.lists import back, load

SHOWN, OPTIONS, EVERY = 42, 8, 14
MODEL = lambda: RandomForestClassifier(200, min_samples_leaf=8, n_jobs=2, random_state=0)
key = lambda p: f"{p[0]}:{p[1]}"


def question(lists, day, ranked):
    """Eight pages: up to four that broke in, and others like them that did not. All were on a list that was already out."""
    new, chance, dice = newcomers(lists, day), dict(ranked), random.Random(str(day))
    place = {p: i + 1 for i, (p, _) in enumerate(lists[back(day, GAP)])}
    right = [p for p in top(lists, day) if p in new and p in chance][:4]
    if len(right) < 2:
        return None
    # A wrong page comes from the same stretch of the list as one of the right ones, so its old place gives nothing away.
    stretch = lambda p: next(i for i, end in enumerate((20, 40, 100, 9999)) if place.get(p, 9998) <= end)
    others, wrong = [p for p in chance if p not in new], []
    while len(wrong) < OPTIONS - len(right):
        like = stretch(right[len(wrong) % len(right)])
        pool = [p for p in others if p not in wrong and stretch(p) == like] or [p for p in others if p not in wrong]
        wrong.append(dice.choice(pool))
    options = right + wrong; dice.shuffle(options)
    return {"options": [{"page": key(p), "was": place.get(p), "new": p in new} for p in options],
            "machine": sorted(range(len(options)), key=lambda i: -chance[options[i]])[:PICKS],
            "next": sorted(range(len(options)), key=lambda i: place.get(options[i], 999))[:PICKS]}


def main(describe=True):
    lists = load(); days = [d for d in sorted(lists) if ready(lists, d)]; marked = days[-120:] if len(days) > 300 else days[len(days) // 2:]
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
            out.append({"day": str(d), **q, "top": [{"page": key(p), "views": n, "new": p in new} for p, n in lists[d][:10]]})
    out = out[-SHOWN:]
    now, last = datetime.now(UTC), max(lists); target = last + timedelta(days=GAP); sealed = None
    if datetime(target.year, target.month, target.day, tzinfo=UTC) > now:
        path = ROOT / "guesses" / f"{target}.json"
        if not path.exists():
            ranked = guess(train(lists, [d for d in days if d <= last], MODEL), lists | {target: []}, target)
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps({"day": str(target), "newest list used": str(last), "sealed at": now.isoformat(timespec="seconds"), "machine": [{"page": key(p), "chance": round(c, 3)} for p, c in ranked[:PICKS]], "next in line": [key(p) for p, _ in lists[last][10:10 + PICKS]]}, ensure_ascii=False, indent=1))
    for path in sorted((ROOT / "guesses").glob("*.json"))[-1:]:
        sealed = json.loads(path.read_text()) | {"hash": hashlib.sha256(path.read_bytes()).hexdigest()}
    pages = {tuple(x["page"].split(":", 1)) for d in out for x in d["options"] + d["top"]} | ({tuple(g["page"].split(":", 1)) for g in sealed["machine"]} if sealed else set())
    kept = {}
    if describe:
        from describe import about
        kept = about(sorted(pages))
    names = {key(p): kept.get(key(p), {"name": p[1].replace("_", " "), "about": ""}) for p in sorted(pages)}
    mean = lambda x: round(float(np.mean(x)), 2)
    score = {"days": len(marked), "from": str(marked[0]), "to": str(marked[-1]), "new a day": mean([len(newcomers(lists, d)) for d in marked]), "open": {k: mean(v) for k, v in open_hits.items()},
             "same eight": {"days": len(same_hits["machine"]), **{k: mean(v) for k, v in same_hits.items()}}}
    (ROOT / "web/public").mkdir(parents=True, exist_ok=True)
    (ROOT / "web/public/days.json").write_text(json.dumps({"score": score, "sealed": sealed, "pages": names, "days": out}, ensure_ascii=False, separators=(",", ":")))
    print(json.dumps(score, indent=1)); print("sealed:", sealed and (sealed["day"], [g["page"] for g in sealed["machine"]]))


if __name__ == "__main__":
    main("--no-text" not in sys.argv)
