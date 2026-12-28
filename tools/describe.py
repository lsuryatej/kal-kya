"""Fetches the one-line description of each page the game shows ("2026 Indian film"). Fifty pages a request, kept on disk."""
import json
import time
import urllib.parse
from pathlib import Path

from fetch import ask

KEPT = Path(__file__).resolve().parent.parent / "data/about.json"


def about(pages):
    kept = json.loads(KEPT.read_text()) if KEPT.exists() else {}
    for lang in sorted({l for l, _ in pages}):
        want = [t for l, t in pages if l == lang and f"{l}:{t}" not in kept]
        for i in range(0, len(want), 50):
            some = want[i:i + 50]
            q = urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, "prop": "description", "titles": "|".join(some), "redirects": 1, "maxlag": 5})
            got = ask(f"https://{lang}.wikipedia.org/w/api.php?{q}")["query"]
            to = {x["from"]: x["to"] for k in ("normalized", "redirects") for x in got.get(k, [])}
            text = {p["title"]: p.get("description", "") for p in got["pages"]}
            for t in some:
                end = to.get(t, t.replace("_", " ")); end = to.get(end, end)
                kept[f"{lang}:{t}"] = {"name": end, "about": text.get(end, "")}
            KEPT.write_text(json.dumps(kept, ensure_ascii=False, indent=0, sort_keys=True)); time.sleep(3)
    return kept
