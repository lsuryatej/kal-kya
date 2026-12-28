"""Dates that are known ahead of time, from Wikidata (CC0): birthdays, film and show releases, and days that events are remembered on.

Asks about pages that have ever been in India's top hundred, two hundred at a time. Kept in data/facts.json:
{"en:Virat_Kohli": {"born": ["1988-11-05"]}, "en:Dune:_Part_Three": {"out": ["2026-12-18", ...]}}
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from kal.lists import load

KEPT = ROOT / "data/facts.json"
KINDS = {"P569": "born", "P577": "out", "P580": "starts", "P585": "on", "P837": "yearly"}
ASK = """SELECT ?a ?p ?v WHERE { VALUES ?a { %s } ?a schema:about ?i . VALUES ?p { wdt:P569 wdt:P577 wdt:P580 wdt:P585 } ?i ?p ?v . FILTER(isLiteral(?v)) }"""


def main(top=100):
    kept = json.loads(KEPT.read_text()) if KEPT.exists() else {}
    want = sorted({p for l in load().values() for p, _ in l[:top]} - {tuple(k.split(":", 1)) for k in kept})
    print(len(want), "pages to look up")
    for i in range(0, len(want), 200):
        some = want[i:i + 200]
        url = {f"https://{l}.wikipedia.org/wiki/{urllib.parse.quote(t, safe=chr(39) + '()!*,:;@/~-._')}": f"{l}:{t}" for l, t in some}
        body = urllib.parse.urlencode({"query": ASK % " ".join(f"<{u}>" for u in url), "format": "json"}).encode()
        for n in range(6):
            try:
                r = urllib.request.Request("https://query.wikidata.org/sparql", body, {"User-Agent": "daily-top-pages/1.0 (one request at a time)", "Accept": "application/sparql-results+json"})
                with urllib.request.urlopen(r, timeout=70) as f:
                    rows = json.load(f)["results"]["bindings"]
                break
            except OSError as e:
                print("waiting:", e); time.sleep(20 * 2 ** n)
        else:
            raise SystemExit("Wikidata is not answering. Run it again later; what is done is kept.")
        for k in url.values():
            kept[k] = {}
        for x in rows:
            kind, v = KINDS[x["p"]["value"].rsplit("/", 1)[1]], x["v"]["value"][:10]
            if x["a"]["value"] in url and v[4:5] == "-" and v not in kept[url[x["a"]["value"]]].setdefault(kind, []):
                kept[url[x["a"]["value"]]][kind].append(v)
        KEPT.write_text(json.dumps(kept, ensure_ascii=False, indent=0, sort_keys=True)); time.sleep(3)
    print(len(kept), "pages,", sum(bool(v) for v in kept.values()), "with a date")


if __name__ == "__main__":
    main()
