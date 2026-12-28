import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import pack
from kal.guess import GAP, features, newcomers, next_in_line, ready
from kal.lists import adult, back, betting, clean

START = date(2026, 1, 1)


def fake(n=40, pages=60, seed=1):
    dice, out = np.random.default_rng(seed), {}
    for d in range(n):
        views = np.sort(dice.integers(1000, 90000, pages))[::-1]
        out[START + timedelta(days=d)] = [(("en", f"Page_{p}"), int(v)) for p, v in zip(dice.permutation(pages), views)]
    return out


def test_a_guess_never_sees_a_list_that_is_not_out():
    lists = fake(); day = START + timedelta(days=30); pages, F = features(lists, day)
    changed = {d: (l if d <= back(day, GAP) else l[::-1]) for d, l in lists.items()}  # everything newer is turned upside down
    again, G = features(changed, day)
    assert pages == again and np.array_equal(F, G) and next_in_line(lists, day) == next_in_line(changed, day)


def test_the_page_two_days_back_does_matter():
    lists = fake(); day = START + timedelta(days=30); _, F = features(lists, day)
    changed = lists | {back(day, GAP): lists[back(day, GAP)][::-1]}
    assert not np.array_equal(F, features(changed, day)[1])


def test_newcomers_were_not_in_the_last_known_ten():
    lists = fake(); day = START + timedelta(days=20)
    assert not newcomers(lists, day) & {p for p, _ in lists[back(day, GAP)][:10]}


def test_days_without_enough_history_are_not_used():
    lists = fake(); assert not ready(lists, START + timedelta(days=3)); assert ready(lists, START + timedelta(days=20))


def test_cleaning():
    row = lambda a, p="en.wikipedia": {"project": p, "article": a, "views_ceil": 100}
    got = clean([row("Main_Page"), row("Special:Search"), row("Virat_Kohli"), row("मटका", "hi.wikipedia"), row("Satta_Matka"), row("Berlin", "de.wikipedia"), row("Alphabet_Inc."), row("Elizabeth_II")])
    assert [p[1] for p, _ in got] == ["Virat_Kohli", "Alphabet_Inc.", "Elizabeth_II"]
    assert adult("Sex_position") and not adult("Essex") and betting("1xBet") and not betting("Tibet")


def test_a_question_marks_the_right_pages():
    lists = fake(); day = START + timedelta(days=25); pages, _ = features(lists, day)
    q = pack.question(lists, day, [(p, 1 / (i + 2)) for i, p in enumerate(pages)]); new = {pack.key(p) for p in newcomers(lists, day)}
    assert len(q["options"]) == 8 and len({o["page"] for o in q["options"]}) == 8 and 2 <= sum(o["new"] for o in q["options"]) <= 4
    assert all(o["new"] == (o["page"] in new) for o in q["options"]) and len(q["machine"]) == len(q["next"]) == 3


@pytest.mark.parametrize("path", sorted((ROOT / "guesses").glob("*.json")), ids=lambda p: p.stem)
def test_sealed_guesses_were_made_before_the_day(path):
    g = json.loads(path.read_text())
    assert g["day"] == path.stem and g["sealed at"][:10] < g["day"] and g["newest list used"] <= str(back(date.fromisoformat(g["day"]), GAP))


def test_a_page_with_its_own_day_is_only_known_if_it_was_met_before(monkeypatch):
    import kal.guess as g
    lists, day, stranger = fake(), START + timedelta(days=30), ("en", "Stranger")
    monkeypatch.setattr(g, "facts", lambda: {stranger: ({(day.month, day.day): 1980}, [])})
    assert stranger not in g.features(lists, day)[0]
    seen = lists | {back(day, 20): [*lists[back(day, 20)], (stranger, 900)]}
    assert stranger in g.features(seen, day)[0]
    late = lists | {back(day, 1): [*lists[back(day, 1)], (stranger, 900)]}  # that list was not out yet
    assert stranger not in g.features(late, day)[0]


def test_release_days(monkeypatch):
    import kal.guess as g
    film = ("en", "Film"); monkeypatch.setattr(g, "facts", lambda: {film: ({}, [date(2026, 5, 1)])})
    assert g.dates(film, date(2026, 5, 1))[3:7] == [False, True, False, False] and g.dates(film, date(2026, 4, 30))[3] and not any(g.dates(film, date(2026, 7, 1))[3:8])
