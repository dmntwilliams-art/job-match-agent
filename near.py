"""Find jobs near a city or ZIP code. Everything is looked up in the two files in places/, so nothing is sent anywhere."""
import csv
import math
import os
import re
from functools import lru_cache

import personal_search

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = set(personal_search.STATES.values()) | {"DC"}
STATE = {n.lower(): c for n, c in personal_search.STATES.items()} | {"district of columbia": "DC", "washington dc": "DC", "washington d.c.": "DC"}
NICKNAMES = {"nyc": ("new york", "NY"), "new york city": ("new york", "NY"), "dc": ("washington", "DC"), "washington dc": ("washington", "DC"), "philly": ("philadelphia", "PA"), "la": ("los angeles", "CA")}
# Jobs in other fields that are close to a job title. Used when a title finds little.
KIN = [
    (r"babysit|nanny|sitter|dog walk|pet |groom|kennel", "Babysitting and pet care"), (r"fast food|crew member", "Food service"), (r"cashier|store|retail|merchandis|stocker", "Retail and stores"),
    (r"cook|chef|bartend|barista|server|dishwash|waiter|waitress|baker|food|host", "Food service"), (r"driv|warehouse|forklift|courier|picker|packer|deliver|truck", "Warehouse and driving"),
    (r"auto (tech|body|mech)|automotive|detailer", "Auto repair and detailing"), (r"hvac|electrician|plumb|mechanic(?!al)|weld|carpent|maintenance|painter", "Trades and maintenance"),
    (r"construction", "Construction"), (r"machinist|assembl|production|factory", "Manufacturing and production"), (r"teach|tutor|childcare|child care|daycare", "Teaching and child care"),
    (r"custodia|janitor|clean|housekeep|guard", "Cleaning and security"), (r"customer service|call center", "Customer service"), (r"receptionist|administrative|executive assistant|data entry|office|secretary", "Office and admin"),
    (r"surg|scrub|sterile|operating room", "Surgery and operating room"), (r"nurs|\brn\b|\blpn\b", "Nursing"), (r"medical assist|phlebot|dental|caregiver|patient|\bcna\b|home health", "Medical assisting and patient care"),
    (r"bill|coder|coding spec", "Medical office and billing"), (r"therap|counsel|social work", "Therapy and behavioral health"), (r"soc |cyber|security analyst|infosec", "Cybersecurity"),
    (r"help desk|desktop|system.? admin|network", "IT support and networking"), (r"account(?!.*exec)|book ?keep|payroll|financ", "Finance and accounting"), (r"recruit|\bhr\b", "HR and recruiting"),
    (r"sales|account exec", "Sales and customer success"), (r"market|social media|writer|editor", "Marketing and creative"), (r"design|\bux\b", "Design"),
]


@lru_cache(None)
def cities():
    with open(os.path.join(HERE, "places", "cities.csv"), encoding="utf-8") as f:
        rows = {(r["city"].lower(), r["state"]): (r["city"], r["state"], float(r["lat"]), float(r["lon"]), int(r["size"])) for r in csv.DictReader(f)}
    return rows


@lru_cache(None)
def biggest():
    """The largest city with each name, for postings that leave the state out."""
    best = {}
    for (name, _), row in cities().items():
        if row[4] >= 12 and row[4] > best.get(name, (0, 0, 0, 0, 0))[4]:
            best[name] = row
    return best


@lru_cache(None)
def zips():
    with open(os.path.join(HERE, "places", "zips.csv"), encoding="utf-8") as f:
        return {r["zip"]: (r["city"], r["state"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)}


def find(typed):
    """"20715", "Bowie, MD", or "bowie maryland" -> (city, state, lat, lon). None if it isn't a place it knows."""
    text = re.sub(r"\s+", " ", typed.strip().lower().replace(".", ""))
    if not text:
        return None
    if code := re.search(r"\b(\d{5})(?:-\d{4})?\b", text):
        return zips().get(code.group(1))
    if text in NICKNAMES:
        return cities().get(NICKNAMES[text], ())[:4] or None
    m = re.match(r"^(.+?)[, ]+([a-z]{2})$", text)
    if m and m.group(2).upper() in CODES:
        return cities().get((m.group(1).strip(" ,"), m.group(2).upper()), ())[:4] or None
    for name, code in sorted(STATE.items(), key=lambda x: -len(x[0])):
        if text.endswith(" " + name):
            return cities().get((text[: -len(name)].strip(" ,"), code), ())[:4] or None
    return biggest().get(text, ())[:4] or None


@lru_cache(20000)
def spots(location):
    """Every city named in a posting's location, as (lat, lon)."""
    out = []
    location = re.sub(r"\b(united states( of america)?|usa)\b", "", location, flags=re.I)
    for part in re.split(r"\s*[;|\u2022\u00b7]\s*|\s+or\s+|\s+/\s+", location):
        part = re.sub(r"washington,? d\.?c\.?", "Washington, DC", part, flags=re.I)
        hit = None
        for c, s in re.findall(r"([A-Z][\w.' -]*?),(?=\s*([A-Z]{2}\b|[A-Z][a-z]+(?: [A-Z][a-z]+)?\b))", part):
            code = s if s in CODES else STATE.get(s.lower())
            words = c.split()
            # "823 Main Street Bowie, MD" ends with the city, so try the last words first to last.
            for i in range(len(words)):
                hit = cities().get((" ".join(words[i:]).lower(), code))
                if hit:
                    break
            if hit:
                break
        if not hit and "," not in part:
            hit = biggest().get(re.sub(r"\b(remote|hybrid|onsite|in office|office|hq|metro|area|greater)\b|[()-]", " ", part, flags=re.I).strip().lower())
        if hit:
            out.append(hit[2:4])
    return tuple(out)


def miles(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 3959 * 2 * math.asin(math.sqrt(h))


def closest(job, home):
    """Miles from home to the nearest place in the posting, or None if it doesn't name a city."""
    found = [miles(home[2:4], s) for s in [a[2:4] for a in job.get("at") or []] or spots(job["location"])]
    return min(found) if found else None


def similar(title):
    """The field a job title belongs to, or ""."""
    return next((field for pattern, field in KIN if re.search(pattern, title.lower() + " ")), "")
