"""Prints the odd facts quoted about the lists, so they can be checked again.

    python tools/odd.py
"""
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kal.lists import load

lists = load(); tens = {d: [p for p, _ in l[:10]] for d, l in lists.items()}
chrome = [d for d in tens if ("en", "Google_Chrome") in tens[d]]
print(f"{len(tens)} lists, {min(tens)} to {max(tens)}")
print(f"Google Chrome was in the top ten on {len(chrome)} of them, {min(chrome)} to {max(chrome)}, first on {sum(tens[d][0] == ('en', 'Google_Chrome') for d in chrome)}")
# A stay is a run of days in a row in the ten. Only ones whose day before and day after are both on file can be measured.
one, stays, day = 0, 0, timedelta(days=1)
for d in tens:
    for p in tens[d]:
        if d - day in tens and p not in tens[d - day]:
            end = d
            while end in tens and p in tens[end]:
                end += day
            if end in tens:
                stays += 1; one += end == d + day
print(f"{one} of {stays} stays in the top ten lasted a single day ({100 * one / stays:.0f}%)")
films = [d for d in tens if tens[d][0] == ("en", "Dhurandhar")]
print(f"Dhurandhar came first on {len(films)} days")
