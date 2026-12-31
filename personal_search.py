"""Narrow a job search by title, place, level, and age. Used by try_it.ipynb.

Nothing here is saved or sent anywhere. It only reads public job feeds.
"""
import csv
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import federal
import find_jobs
import word_search

HERE = os.path.dirname(os.path.abspath(__file__))
SENIOR = r"\b(senior|sr|staff|principal|lead|head|director|manager|chief|vp|vice president|iii|iv)\b"
STANDING_AD = r"future opportunit|evergreen|talent (network|pool|community)|general (application|interest)|resume drop"
STATES = dict(pair.split(":") for pair in (
    "Alabama:AL Alaska:AK Arizona:AZ Arkansas:AR California:CA Colorado:CO Connecticut:CT Delaware:DE "
    "Florida:FL Georgia:GA Hawaii:HI Idaho:ID Illinois:IL Indiana:IN Iowa:IA Kansas:KS Kentucky:KY "
    "Louisiana:LA Maine:ME Maryland:MD Massachusetts:MA Michigan:MI Minnesota:MN Mississippi:MS Missouri:MO "
    "Montana:MT Nebraska:NE Nevada:NV New_Hampshire:NH New_Jersey:NJ New_Mexico:NM New_York:NY "
    "North_Carolina:NC North_Dakota:ND Ohio:OH Oklahoma:OK Oregon:OR Pennsylvania:PA Rhode_Island:RI "
    "South_Carolina:SC South_Dakota:SD Tennessee:TN Texas:TX Utah:UT Vermont:VT Virginia:VA Washington:WA "
    "West_Virginia:WV Wisconsin:WI Wyoming:WY"
).split())
STATES = {name.replace("_", " "): code for name, code in STATES.items()}
# Some employers list a big city with no state.
CITIES = {
    "California": "san francisco|bay area|los angeles|san diego|palo alto|mountain view|sunnyvale",
    "Colorado": "denver|boulder", "Georgia": "atlanta", "Illinois": "chicago",
    "Massachusetts": "boston", "New York": r"nyc|\bny\b", "Texas": "austin|dallas|houston",
    "Washington": "seattle|bellevue", "Maryland": "baltimore|annapolis|fort meade",
    "Virginia": "reston|mclean|chantilly|herndon",
}
REFRESH_MINUTES = 30
DMV = "D.C., Maryland, and Virginia"
_cache = {"jobs": [], "read_at": 0}


def words(text):
    """Split on commas. A lone star would match everything, so it's ignored."""
    return [w.strip() for w in text.split(",") if w.strip(" *\"'")]


def place_pattern(state):
    if state == DMV:
        return "|".join(place_pattern(s) for s in ("Washington, D.C.", "Maryland", "Virginia"))
    if state == "Washington, D.C.":
        return r"washington,?\s*d\.?\s?c\b|district of columbia|\bd\.c\."
    name = re.escape(state)
    if state == "Washington":
        name = r"washington(?!,?\s*(d\.?\s?c\b|district))"
    if state == "Virginia":
        name = r"(?<!west )virginia"
    parts = [rf"\b{name}\b", rf"(?-i:,\s*{STATES[state]}\b)"]
    if state in CITIES:
        parts.append(CITIES[state])
    return "|".join(parts)


COMPANY_LISTS = ("companies.it.example.csv", "companies.business.example.csv", "companies.health.example.csv", "companies.everyday.example.csv")
BY_STORE = "companies.everyday.example.csv"  # Chains hire store by store, so each store's job stays separate.


def read_all(companies=COMPANY_LISTS):
    """Read every feed. Searches within 30 minutes reuse the results, then it reads again."""
    if _cache["jobs"] and time.time() - _cache["read_at"] < REFRESH_MINUTES * 60:
        return _cache["jobs"]
    print("Reading job feeds. This takes a minute or two...")
    rows = []
    for name in companies:
        with open(os.path.join(HERE, name), newline="", encoding="utf-8") as f:
            rows += [{**r, "store": name == BY_STORE} for r in csv.DictReader(f)]
    # An employer can end up on both lists. Read it once.
    rows = list({(r["system"], r["token"].lower()): r for r in reversed(rows)}.values())
    find_jobs.BUSY_WAITS = (5, None)  # Someone is waiting, so give up sooner.

    def read_one(c):
        try:
            data = find_jobs.fetch(c["system"], c["token"])
            found = [{"company": c["company"], "store": c["store"], **j} for j in find_jobs.read_jobs(c["system"], data, c["token"])]
        except Exception:  # One broken feed shouldn't stop the search.
            found = None
        time.sleep(0.3)
        return c["company"], found

    # Each hiring system gets its own small line, so none of them is hit hard.
    lines = {s: ThreadPoolExecutor(find_jobs.AT_ONCE.get(s, 1)) for s in {c["system"] for c in rows}}
    waiting = [lines[c["system"]].submit(read_one, c) for c in rows]
    jobs, skipped = [], []
    for done, result in enumerate(waiting, 1):
        company, found = result.result()
        if found is None:
            skipped.append(company)
        else:
            jobs += found
        if done % 60 == 0:
            print(f"Checked {done} of {len(rows)} employers...")
    for line in lines.values():
        line.shutdown()
    if skipped:
        shown = ", ".join(skipped[:3]) + (f" and {len(skipped) - 3} more" if len(skipped) > 3 else "")
        print(f"Couldn't reach {shown} this time. Everyone else was checked.")
    jobs += federal.load()
    _cache.update(jobs=jobs, read_at=time.time())
    return jobs


def search(jobs, field_file, titles="", state="", remote="", level="", skip="", days=14, today=None):
    today = today or date.today()
    rules = find_jobs.load_search(os.path.join(HERE, "fields", field_file + ".json"))
    wanted, skipped = word_search.parse(word_search.share_role(titles)), word_search.parse(skip)
    if wanted:
        # Their own titles replace the ready-made ones.
        rules = {**rules, "title_include": [""], "title_exclude": []}
    # One state, or several.
    states = [s for s in ([state] if isinstance(state, str) else state) if s in STATES or s in ("Washington, D.C.", DMV)]
    area = "|".join(place_pattern(s) for s in states)
    found = {}
    for job in jobs:
        title, place = job["title"], job["location"]
        is_remote = "remote" in place.lower()
        if (
            find_jobs.recent(job, days, today)
            and not re.search(STANDING_AD, title, re.I)
            and find_jobs.matches(job, rules)
            and (not wanted or wanted(title))
            and not (skipped and skipped(title))
            and not (remote == "Remote only" and not is_remote)
            and not (remote == "In person or hybrid" and is_remote)
            and not (level in ("Skip senior roles", "Entry level") and re.search(SENIOR, title, re.I))
            and not (level == "Senior roles only" and not re.search(SENIOR, title, re.I))
            and (not area or is_remote or re.search(area, place, re.I))
        ):
            # One job is often posted once per city. Show it once, with every city.
            key = (job["company"], re.sub(r"\W+", " ", title.lower()).strip(), place if job.get("store") else "")
            if key not in found:
                found[key] = {**job, "places": [place]}
            else:
                found[key]["places"].append(place)
                if job["posted"] > found[key]["posted"]:
                    found[key]["posted"] = job["posted"]
    for job in found.values():
        job["location"] = "; ".join(dict.fromkeys(job.pop("places")))
    return sorted(found.values(), key=lambda j: j["posted"], reverse=True)


def tidy(job):
    """Make pay and location easier to read."""
    pay = job["pay"]
    range_ = re.match(r"([\d.]+)-([\d.]+)\s*(.*)", pay)
    if range_:
        low, high = (f"${float(x):,.0f}" for x in range_.groups()[:2])
        unit = "an hour" if "hour" in range_.group(3) else "a year" if "year" in range_.group(3) else ""
        pay = f"{low} to {high} {unit}".strip()
    places = []
    for place in job["location"].split(";"):
        place = place.strip()
        place = {"onsite": "In person", "remote": "Remote", "hybrid": "Hybrid"}.get(place, place)
        if place and place not in places:
            places.append(place)
    if any("remote" in p.lower() and p != "Remote" for p in places) and "Remote" in places:
        places.remove("Remote")
    more = f" and {len(places) - 4} more" if len(places) > 4 else ""
    return {**job, "pay": pay, "location": "; ".join(places[:4]) + more}
