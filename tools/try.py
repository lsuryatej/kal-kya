"""Compares ways of naming three pages that will break in. Every day is guessed by a model that only saw earlier days.

    python tools/try.py 2026-09-30        # the days settings are chosen on; the README's score uses only later ones
"""
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from kal.guess import GAP, PICKS, biggest_climb, guess, newcomers, next_in_line, ready, train
from kal.lists import load

line = lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
forest = lambda leaf: RandomForestClassifier(200, min_samples_leaf=leaf, n_jobs=2, random_state=0)
MAKE = {"line": line, "trees": lambda: HistGradientBoostingClassifier(max_iter=80, learning_rate=0.06, max_leaf_nodes=8, min_samples_leaf=40, l2_regularization=5, random_state=0),
        "forest, 8 a leaf": lambda: forest(8), }

if __name__ == "__main__":
    lists = load(); last = sys.argv[1] if len(sys.argv) > 1 else "9999"
    days = [d for d in sorted(lists) if ready(lists, d) and str(d) <= last]; days = [d for d in days if d >= days[-1] - timedelta(days=440)]
    cut = len(days) // 2; score = {k: [] for k in ("next in line", "biggest climb", *MAKE)}
    for a in range(cut, len(days), 21):  # trained again every three weeks
        models = {k: train(lists, [d for d in days[:a] if d <= days[a] - timedelta(days=GAP)], m) for k, m in MAKE.items()}
        for d in days[a:a + 21]:
            new = newcomers(lists, d); picks = {"next in line": next_in_line(lists, d), "biggest climb": biggest_climb(lists, d), **{k: [p for p, _ in guess(m, lists, d)[:PICKS]] for k, m in models.items()}}
            for k, p in picks.items(): score[k].append(len(new & set(p)))
    print(len(days), "days, marked on", len(days) - cut, "from", days[cut], "to", days[-1], "| new pages a day", round(np.mean([len(newcomers(lists, d)) for d in days[cut:]]), 2))
    for k, s in score.items(): print(f"{k:18} right out of {PICKS} a day: {np.mean(s):.2f}")
