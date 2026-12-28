"""Downloads India's most-read Wikipedia pages, one day at a time, one request at a time.

    python3 tools/fetch.py 2025-01-01 [last day]

Newest first, a few seconds apart, because Wikimedia turns away anyone who asks faster. Days already on disk are skipped. A day Wikimedia has not published yet is left for next time.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path

PAUSE = 4
RAW = Path(__file__).resolve().parent.parent / "data/raw"
URL = "https://wikimedia.org/api/rest_v1/metrics/pageviews/top-per-country/IN/all-access/{:%Y/%m/%d}"


def ask(url, tries=7):
    """One request. If Wikimedia says slow down, it waits as long as it is told to, and longer each time."""
    for i in range(tries):
        wait = 15 * 2 ** i
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "daily-top-pages/1.0 (one request at a time)"}), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            told = e.headers.get("Retry-After") or ""
            wait = max(int(told), 5) if told.isdigit() else wait
        except (OSError, ValueError):
            pass
        time.sleep(min(wait, 300))
    raise SystemExit("Wikimedia is not answering. Run it again later; what is done is kept.")


def main(first, last=None):
    d, last, got, missing = date.fromisoformat(first), date.fromisoformat(last) if last else date.today(), 0, []
    RAW.mkdir(parents=True, exist_ok=True)
    for n in range((last - d).days, -1, -1):
        now = d + timedelta(days=n)
        out = RAW / f"{now}.json"
        if not out.exists():
            got = ask(URL.format(now))
            if got is None:
                missing.append(str(now))
            else:
                out.write_text(json.dumps(got["items"][0]["articles"], ensure_ascii=False)); got += 1
            time.sleep(PAUSE)
    print(f"{got} new days, {len(missing)} not published: {', '.join(missing[-5:])}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
