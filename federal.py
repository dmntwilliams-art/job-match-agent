"""Federal jobs from USAJOBS, the government's own job site.

Usage: python3 federal.py OUTPUT.json.gz
GitHub runs this once a day with a key that is locked in the repository's secrets. It saves the public postings
in one file, so the demo can read them without a key, and nobody's search is ever sent to USAJOBS.
Not run, approved, or endorsed by OPM or USAJOBS. Always check the official announcement, and apply there.
"""
import gzip
import html
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

SEARCH = "https://data.usajobs.gov/api/search"
SAVED = "https://raw.githubusercontent.com/dmntwilliams-art/job-match-agent/federal-jobs/federal.json.gz"
DAYS = 30
SCHEDULE = {"1": "Full time", "2": "Part time", "3": "Shift work", "4": "Intermittent", "5": "Job sharing", "6": "Multiple schedules"}


def plain(x):
    """Text from a field that may be a list, a string with tags, or missing."""
    x = "\n".join(map(str, x)) if isinstance(x, list) else str(x or "")
    x = html.unescape(re.sub(r"<(?:br|/p|/li|/div)[^>]*>", "\n", x))
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"<[^>]+>", " ", x)).strip()


def read(item):
    """Turn one USAJOBS posting into the same shape the other feeds use. None if it isn't in the U.S."""
    d = item["MatchedObjectDescriptor"]
    more = (d.get("UserArea") or {}).get("Details") or {}
    places, at = [], []
    for p in d.get("PositionLocation") or []:
        if p.get("CountryCode") in ("United States", "US", "USA"):
            name = re.sub(r"^Washington DC$|^Washington, District of Columbia$", "Washington, DC", (p.get("CityName") or p.get("LocationName") or "").strip())
            if name and name not in places:
                places.append(name)
                city, _, state = name.rpartition(", ")
                if p.get("Latitude") and p.get("Longitude") and state:
                    at.append([city, "DC" if state == "DC" else state, round(float(p["Latitude"]), 2), round(float(p["Longitude"]), 2)])
    remote = more.get("RemoteIndicator") is True or "remote job" in (d.get("PositionLocationDisplay") or "").lower()
    if remote:
        places, at = ["Remote"], []
    if not places:
        return None
    pay = ""
    for r in d.get("PositionRemuneration") or []:
        unit = {"PA": "per year", "PH": "per hour"}.get(r.get("RateIntervalCode")) or (r.get("Description") or "").lower()
        low, high = float(r.get("MinimumRange") or 0), float(r.get("MaximumRange") or 0)
        if ("hour" in unit and low >= 5) or ("year" in unit and low >= 10000):
            pay = f"{low}-{max(low, high)} {unit}"
            break
    clearance = more.get("SecurityClearance") or ""
    parts = [
        ("Summary", more.get("JobSummary")), ("Duties", more.get("MajorDuties")), ("Requirements", more.get("KeyRequirements") or more.get("Requirements")),
        ("Qualifications", d.get("QualificationSummary")), ("Education", more.get("Education")),
        ("Clearance", f"{clearance} clearance required" if re.search("secret|sensitive|sci|public trust", clearance, re.I) else ""),
    ]
    kinds = [x.get("Name") or SCHEDULE.get(str(x.get("Code")), "") for x in d.get("PositionSchedule") or []]
    return {
        "company": plain(d.get("OrganizationName") or d.get("DepartmentName")), "title": plain(d["PositionTitle"]), "location": "; ".join(places[:25]), "at": at[:25],
        "posted": (d.get("PublicationStartDate") or "")[:10], "closes": (d.get("ApplicationCloseDate") or "")[:10], "pay": pay, "type": ", ".join(kinds),
        "url": f"https://www.usajobs.gov/job/{int(item['MatchedObjectId'])}", "text": "\n".join(f"{name}:\n{plain(x)[:2200]}" for name, x in parts if x), "federal": True, "store": True,  # Each announcement stands alone, even with the same title and agency.
    }


def ask(page):
    query = urllib.parse.urlencode({"DatePosted": DAYS, "ResultsPerPage": 500, "Page": page, "Fields": "Full", "WhoMayApply": "Public"})
    request = urllib.request.Request(f"{SEARCH}?{query}", headers={"User-Agent": os.environ["USAJOBS_EMAIL"].strip(), "Authorization-Key": os.environ["USAJOBS_KEY"].strip()})
    with urllib.request.urlopen(request, timeout=90) as reply:
        return json.load(reply)["SearchResult"]


def save(path):
    jobs, page, pages = {}, 1, 1
    while page <= min(pages, 20):  # USAJOBS allows 20 pages of 500 for one search.
        found = ask(page)
        pages = int((found.get("UserArea") or {}).get("NumberOfPages") or 1)
        for item in found["SearchResultItems"]:
            try:
                job = read(item)
            except (KeyError, TypeError, ValueError):
                continue  # One odd posting shouldn't stop the rest.
            if job:
                jobs[job["url"]] = job
        page += 1
        time.sleep(1)
    if len(jobs) < 200:
        raise SystemExit(f"Only {len(jobs)} jobs came back, so the last good list stays up.")
    data = {"read": datetime.now(timezone.utc).date().isoformat(), "source": "USAJOBS. Not affiliated with or endorsed by OPM.", "jobs": list(jobs.values())}
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(jobs):,} federal jobs saved.")


def load(today=None):
    """Read the saved list. Returns [] if it's missing or more than 5 days old, so nobody sees stale jobs."""
    today = today or date.today()
    try:
        with urllib.request.urlopen(SAVED, timeout=60) as reply:
            data = json.load(gzip.open(io.BytesIO(reply.read()), "rt", encoding="utf-8"))
        if (today - date.fromisoformat(data["read"])).days > 5:
            return []
        return [j for j in data["jobs"] if j["url"].startswith("https://www.usajobs.gov/job/") and (j["closes"] or "9999") >= today.isoformat()]
    except Exception:  # The other employers still show.
        return []


if __name__ == "__main__":
    save(sys.argv[1])
