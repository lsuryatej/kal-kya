"""India's most-read lists, cleaned: only pages that are about something, and nothing adult."""
import json
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw"
# Pages of the site itself: anything in a namespace ("Special:Search"), and front pages in any language.
SITE = re.compile(r"^(special|wikipedia|file|portal|help|category|template|user|talk|user_talk|mediawiki|draft|module|विशेष|विकिपीडिया|चित्र|सदस्य|साँचा|श्रेणी|वर्ग|సహాయం|ప్రత్యేక|சிறப்பு)(_talk)?:", re.I)
SKIP = set((ROOT / "data/skip.txt").read_text().split("\n")) if (ROOT / "data/skip.txt").exists() else set()


INDIA = {"en", "hi", "bn", "te", "mr", "ta", "gu", "ur", "kn", "ml", "or", "pa", "as", "sa", "ne", "mai", "bho", "sat", "kok", "ks", "sd", "mni", "dty", "new", "awa", "tcy", "gom", "bh"}
FRONT = {"Main_Page", "मुखपृष्ठ", "मुखपृष्ठम्", "మొదటి_పేజీ", "முதற்_பக்கம்", "প্রধান_পাতা", "પ્રધાન_પૃષ્ઠ", "મુખપૃષ્ઠ", "ಮುಖ್ಯ_ಪುಟ", "പ്രധാന_താൾ", "ਮੁੱਖ_ਸਫ਼ਾ", "صفحہ_اول", "ମୁଖ୍ୟ_ପୃଷ୍ଠା", "-"}


def adult(title):
    """Judged by title alone. It drops a few innocent pages, such as the film "XXX", which is the right way round for a public page."""
    return bool(re.search(r"x{3}|xnxx|xvideos|xhamster|porn|\bsex|sexual|\bnude|naked|hentai|erotic|brothel|onlyfans|playboy|kama_?sutra|masturbat|\bpenis|vagina|clitoris|breast|orgasm|stripchat|chaturbate|brazzers", title.replace("_", " ").replace("kama sutra", "kama_sutra"), re.I))


def betting(title):
    return bool(re.search(r"1xbet|\bbet(ting|way|365|fair)?\b|parimatch|dafabet|casino|satta|\bmatka\b|मटका|सट्टा|aviator_\(game", title, re.I))


def clean(rows):
    """(title, views) in order, from English and Hindi Wikipedia and the other Indian languages alike."""
    return [((r["project"].split(".")[0], r["article"]), r["views_ceil"]) for r in rows
            if r["project"].endswith(".wikipedia") and r["project"].split(".")[0] in INDIA and r["article"] not in FRONT and not SITE.match(r["article"]) and r["article"] not in SKIP and f"{r['project']}:{r['article']}" not in SKIP and not adult(r["article"]) and not betting(r["article"])]


def load(folder=RAW):
    return {date.fromisoformat(p.stem): clean(json.loads(p.read_text())) for p in sorted(folder.glob("*.json"))}


def back(day, n):
    return day - timedelta(days=n)
