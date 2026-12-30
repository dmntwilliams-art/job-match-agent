"""Read open jobs from public employer job feeds and keep the relevant ones.

Usage: python3 find_jobs.py <companies.csv> <search.json> <output.csv>

companies.csv needs three columns: company, system, token.
The token is the last part of a careers link, for example:
  boards.greenhouse.io/TOKEN, jobs.lever.co/TOKEN, jobs.ashbyhq.com/TOKEN
  apply.workable.com/TOKEN, jobs.smartrecruiters.com/TOKEN

search.json can be a ready-made field file, such as fields/cloud-devops.json.

This script only reads listings. It never opens or submits an application.
"""
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone

FEEDS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{}/jobs",
    "lever": "https://api.lever.co/v0/postings/{}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{}?includeCompensation=true",
    "workable": "https://www.workable.com/api/accounts/{}?details=true",
    "smartrecruiters": "https://api.smartrecruiters.com/v1/companies/{}/postings?limit=100",
}
AT_ONCE = {"greenhouse": 4, "ashby": 3, "lever": 2}  # Requests at the same time, per system.
BUSY_WAITS = (20, 40, None)  # Seconds to wait when a site says to slow down.
FIELDS = ["company", "title", "location", "posted", "pay", "url"]


def fetch_page(url):
    request = urllib.request.Request(url, headers={"User-Agent": "job-match-agent"})
    for wait in BUSY_WAITS:
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            # 429 means "slow down," so wait before asking again, then give up.
            if error.code != 429 or wait is None:
                raise
            time.sleep(wait)


def fetch(system, token):
    url = FEEDS[system].format(token)
    data = fetch_page(url)
    # SmartRecruiters sends 100 jobs at a time. The others send everything at once.
    if system == "smartrecruiters":
        # A few chains list more than 10,000 store jobs. Read 30 pages spread across the newest ones,
        # so many cities show up and their site isn't asked for everything.
        total, start = data["totalFound"], 100
        spots = range(100, total, 100) if total <= 3000 else range(300, min(total, 9300), 300)
        for start in spots:
            time.sleep(0.5)
            page = fetch_page(f"{url}&offset={start}")["content"]
            if not page:
                break
            data["content"] += page
    return data


def read_jobs(system, data, token=""):
    """Turn each system's format into one common shape.

    "text" is the full posting. When a feed leaves it out, "detail" says where to get it.
    """
    if system == "greenhouse":
        for j in data["jobs"]:
            yield {
                "title": j["title"],
                "location": (j.get("location") or {}).get("name") or "",
                "posted": (j.get("first_published") or "")[:10],
                "pay": "",
                "url": j["absolute_url"],
                "detail": f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs/{j['id']}",
            }
    elif system == "lever":
        for j in data:
            c = j.get("categories") or {}
            places = c.get("allLocations") or [c.get("location") or ""]
            pay = j.get("salaryRange") or {}
            created = j.get("createdAt")
            yield {
                "title": j["text"],
                "location": "; ".join(places + [j.get("workplaceType") or ""]),
                "posted": datetime.fromtimestamp(created / 1000, timezone.utc).date().isoformat()
                if created
                else "",
                "pay": f"{pay['min']}-{pay['max']} {pay.get('interval', '')}"
                if pay.get("min") and pay.get("max")
                else "",
                "type": c.get("commitment") or "",
                "url": j["hostedUrl"],
                "text": " ".join(
                    [j.get("descriptionPlain") or ""]
                    + [f"{x.get('text')}: {x.get('content')}" for x in j.get("lists") or []]
                    + [j.get("additionalPlain") or ""]
                ),
            }
    elif system == "workable":
        for j in data["jobs"]:
            places = [
                ", ".join(filter(None, [p.get("city"), p.get("region"), p.get("country")]))
                for p in j.get("locations") or [j]
            ]
            if j.get("telecommuting"):
                places.append("Remote")
            yield {
                "title": j["title"],
                "location": "; ".join(places),
                "posted": (j.get("published_on") or "")[:10],
                "pay": "",
                "type": j.get("employment_type") or "",
                "url": j["url"],
                "text": j.get("description") or "",
            }
    elif system == "smartrecruiters":
        for j in data["content"]:
            place = j.get("location") or {}
            country = (place.get("country") or "").upper()
            parts = [place.get("city"), place.get("region")]
            parts.append("United States" if country == "US" else place.get("fullLocation") or country)
            if place.get("remote"):
                parts.append("Remote")
            company = j["company"]["identifier"]
            yield {
                "title": j["name"],
                "location": ", ".join(filter(None, parts)),
                "posted": (j.get("releasedDate") or "")[:10],
                "pay": "",
                "type": (j.get("typeOfEmployment") or {}).get("label") or "",
                "url": f"https://jobs.smartrecruiters.com/{company}/{j['id']}",
                "detail": f"https://api.smartrecruiters.com/v1/companies/{company}/postings/{j['id']}",
            }
    else:
        for j in data["jobs"]:
            if j.get("isListed") is False:
                continue
            places = [j.get("location") or ""]
            places += [p.get("location") or "" for p in j.get("secondaryLocations") or []]
            if j.get("isRemote"):
                places.append("Remote")
            yield {
                "title": j["title"],
                "location": "; ".join(places),
                "posted": (j.get("publishedAt") or "")[:10],
                "pay": (j.get("compensation") or {}).get("compensationTierSummary") or "",
                "type": j.get("employmentType") or "",
                "url": j["jobUrl"],
                "text": j.get("descriptionPlain") or "",
            }


def recent(job, max_age_days, today):
    """Keep only fresh postings. A job with no date can't be confirmed, so it's out."""
    if not job["posted"]:
        return False
    return (today - date.fromisoformat(job["posted"])).days <= max_age_days


def matches(job, search):
    def any_of(patterns, text):
        return any(re.search(p, text, re.I) for p in patterns)

    # Some postings say "Remote" but name the country in the title.
    places = job["location"]
    if search.get("location_never"):
        # "Toronto, CA" means Canada, not California.
        kept = [p for p in re.split(r"[;\u2022]", places) if not any_of(search["location_never"], p)]
        # "Dublin, Ireland; Remote" means remote in Ireland.
        named = [p for p in kept if p.strip().lower() not in ("", "remote", "hybrid")]
        if places and not named and any(any_of(search["location_never"], p) for p in re.split(r"[;\u2022]", places)):
            return False
        places = "; ".join(p.strip() for p in kept)
    in_us = any_of(search["location_keep"], job["location"])
    if not in_us and search.get("no_place_words"):
        # "Vilnius; Remote" names a place that isn't in the U.S. "Remote" alone doesn't, so it stays.
        if re.search(r"[^\W\d_]{3}", re.sub(search["no_place_words"], " ", job["location"], flags=re.I)):
            return False
        # Pay in euros or Canadian dollars gives it away too.
        if re.search(search["other_money"], job.get("pay") or ""):
            return False
    if search.get("check_title_for_place"):
        places += "; " + job["title"]

    return (
        any_of(search["title_include"], job["title"])
        and not any_of(search["title_exclude"], job["title"])
        and any_of(search["location_include"], job["location"])
        and not (
            any_of(search["location_exclude"], places)
            and not any_of(search["location_keep"], job["location"])
        )
    )


def load_search(path):
    """Read a search file. Field files share one location file, so it's edited once."""
    with open(path, encoding="utf-8") as f:
        search = json.load(f)
    if "locations" in search:
        shared = os.path.join(os.path.dirname(path), search["locations"])
        with open(shared, encoding="utf-8") as f:
            search = {**json.load(f), **search}
    return search


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        companies = list(csv.DictReader(f))
    search = load_search(sys.argv[2])
    found, read, feeds = {}, 0, 0

    def read_one(c):
        try:
            return list(read_jobs(c["system"], fetch(c["system"], c["token"]), c["token"]))
        finally:
            time.sleep(0.5)  # Go easy on the feeds.

    # Each hiring system gets its own small line, so none of them is hit hard.
    lines = {s: ThreadPoolExecutor(AT_ONCE.get(s, 1)) for s in {c["system"] for c in companies}}
    waiting = [(c, lines[c["system"]].submit(read_one, c)) for c in companies]
    for c, result in waiting:
        try:
            jobs = result.result()
        except urllib.error.HTTPError as error:
            problem = "busy, try again later" if error.code == 429 else "no feed found"
            print(f"{c['company']}: {problem} (HTTP {error.code})")
            continue
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as error:
            print(f"{c['company']}: could not read feed ({error})")
            continue
        kept = [
            j
            for j in jobs
            if matches(j, search) and recent(j, search["max_age_days"], date.today())
        ]
        read += len(jobs)
        feeds += 1
        print(f"{c['company']}: {len(jobs)} open, {len(kept)} relevant")
        for j in kept:
            found[j["url"]] = {"company": c["company"], **j}
    rows = sorted(found.values(), key=lambda j: j["posted"], reverse=True)
    with open(sys.argv[3], "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nRead {read} jobs from {feeds} company feeds. Kept {len(rows)}.")


if __name__ == "__main__":
    main()
