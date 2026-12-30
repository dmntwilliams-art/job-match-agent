"""Compare a posting's words with what a person says they have. Used by try_it.ipynb.

This is keyword matching. It can miss things or misread them, so it's a guide to
which postings to read first. It doesn't predict who gets an interview.
"""
import html
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import find_jobs
import industry_skills
import pay
import word_search

CLEARANCES = ["None", "Public Trust", "Secret", "Top Secret", "TS/SCI"]
# Name shown: pattern to look for. Case matters where a plain word would confuse it.
SKILLS = {
    "Splunk": "splunk", "Microsoft Sentinel": "sentinel(?!one)", "KQL": "kql|kusto", "SIEM": "siem", "SOAR": "soar",
    "EDR": "edr|xdr", "CrowdStrike": "crowdstrike", "SentinelOne": "sentinelone", "Microsoft Defender": "defender",
    "Threat hunting": "threat[- ]hunting", "Threat intelligence": "threat intel(?:ligence)?",
    "Incident response": "incident response", "Digital forensics": "forensics?", "EnCase": "encase", "FTK": "(?-i:FTK)",
    "Malware analysis": "malware", "MITRE ATT&CK": "att&ck|mitre", "Nessus": "nessus|tenable",
    "Burp Suite": "burp", "Metasploit": "metasploit", "Penetration testing": "penetration test(?:ing|s|er)?|pentest(?:ing)?",
    "Wireshark": "wireshark", "Firewalls": "firewalls?", "Insider threat": "insider (?:threat|risk)s?", "DLP": "dlp|data loss prevention",
    "NIST 800-53": "800-53", "NIST CSF": "(?:nist )?csf|cybersecurity framework", "RMF": "(?-i:RMF)|risk management framework",
    "FedRAMP": "fedramp", "SOC 2": "soc ?2", "ISO 27001": "(?:iso )?27001", "HIPAA": "hipaa", "PCI DSS": "pci(?:[- ]dss)?",
    "CMMC": "cmmc", "GRC": "(?-i:GRC)", "Risk assessment": "risk assessments?", "POA&M": "poa&ms?|plans? of action",
    "Security+": r"security\+|security plus", "CISSP": "cissp", "CISM": "cism", "CISA": "(?-i:CISA) cert\\w*", "CEH": "(?-i:CEH)",
    "OSCP": "oscp", "GIAC": "giac|gcih|gcfa|gcfe|gsec", "CCNA": "ccna", "CCNP": "ccnp", "Network+": r"network\+", "A+": r"(?-i:CompTIA A\+)",
    "Python": "python", "SQL": "sql", "PowerShell": "powershell", "Bash": "bash|shell script(?:ing|s)?", "Java": "java",
    "JavaScript": "javascript", "TypeScript": "typescript", "Go": "(?-i:Golang|Go(?=,|/| or | and (?:Python|Java|Rust|C)))", "Rust": "(?-i:Rust)",
    "C++": r"c\+\+", "C#": "c#", "Ruby": "ruby", "PHP": "php", "Scala": "(?-i:Scala)", "React": "(?-i:React)(?:\\.js)?", "Node.js": r"node\.?js",
    ".NET": r"(?-i:\.NET)", "AWS": "(?-i:AWS)|amazon web services", "Azure": "azure", "Google Cloud": "gcp|google cloud",
    "Kubernetes": "kubernetes|k8s", "Docker": "docker", "Terraform": "terraform", "Ansible": "ansible", "CI/CD": "ci/cd",
    "Jenkins": "jenkins", "Git": "(?-i:Git|GitHub|GitLab)", "Linux": "linux", "Windows": "(?-i:Windows)", "macOS": "macos",
    "Active Directory": "active directory|entra", "Microsoft 365": "microsoft 365|office 365|o365|m365", "Okta": "okta",
    "VMware": "vmware", "Networking": "tcp/ip|networking", "Cisco": "cisco", "ServiceNow": "servicenow", "Jira": "jira",
    "Machine learning": "machine learning", "AI governance": "ai governance|responsible ai", "LLMs": "llms?|large language models?",
    "PyTorch": "pytorch", "TensorFlow": "tensorflow", "Spark": "(?-i:Spark)", "Airflow": "airflow", "Snowflake": "snowflake",
    "dbt": "(?-i:dbt)", "Tableau": "tableau", "Power BI": "power ?bi", "Kafka": "kafka", "PostgreSQL": "postgres(?:ql)?",
    "Agile": "(?-i:Agile)", "Project management": "project management", "Customer support": "customer support|help ?desk|service desk",
}
GROUPS = {"it": SKILLS, **industry_skills.GROUPS}


def compiled(patterns):
    return {name: re.compile(rf"(?<![\w.])(?:{p})(?!\w)", re.I) for name, p in patterns.items()}


# Every skill in every industry. Used for resumes, and when someone types their own job title.
SKILLS = compiled({name: p for group in reversed(GROUPS.values()) for name, p in group.items()})
SKILL_SETS = {group: set(patterns) for group, patterns in GROUPS.items()}
YEARS = re.compile(r"\b(\d{1,2})\s*(?:\+|\(\d+\)|or more|plus)?\s*(?:(?:-|–|—|to)\s*(\d{1,2})\s*\+?\s*)?(?:years?|yrs?)\b", re.I)
_texts = {}
_raw = {}


def plain(text):
    text = html.unescape(html.unescape(text or ""))
    text = re.sub(r"</(p|li|h\d|div)>|<br\s*/?>", "\n", text)
    return re.sub(r"[ \t\xa0]+", " ", re.sub(r"<[^>]+>", " ", text))


def raw_posting(job):
    """The posting with its headings and bullets still marked, which the resume review needs."""
    if not job.get("text"):
        posting_text(job)
    return job.get("text") or _raw.get(job["url"], "")


def posting_text(job):
    if job.get("text"):
        return plain(job["text"])
    if job["url"] not in _texts and job.get("detail"):
        try:
            d = find_jobs.fetch_page(job["detail"])
        except Exception:
            return ""
        raw = d.get("content") or "\n".join(
            s.get("text") or "" for s in ((d.get("jobAd") or {}).get("sections") or {}).values()
        )
        _raw[job["url"]] = raw
        _texts[job["url"]] = plain(raw)
    return _texts.get(job["url"], "")


def years_asked(text):
    """Every years-of-experience number in the posting, smallest to largest."""
    found = set()
    for line in re.split(r"\n|(?<=[.;])\s", text):
        if not re.search(r"experience|background|expertise|working (?:in|with)", line, re.I):
            continue
        if re.search(r"\b(?:we|our|company|firm)\b[^.]{0,40}\b(?:have|has|over|for|with)\b", line, re.I):
            continue
        found.update(int(m.group(1)) for m in YEARS.finditer(line) if 0 < int(m.group(1)) <= 20)
    return sorted(found)


def clearance_asked(text):
    """The lowest clearance that the posting ties to the word clearance, and if it can come later."""
    levels, later = [], False
    for m in re.finditer(r"clearance|public trust", text, re.I):
        near = text[max(0, m.start() - 110): m.end() + 80]
        if re.search(r"TS\s*/\s*SCI|\bSCI\b", near):
            levels.append(4)
        elif re.search(r"Top[- ]Secret|\bTS\b", near, re.I):
            levels.append(3)
        elif re.search(r"\bSecret\b", near):
            levels.append(2)
        elif re.search(r"public trust", near, re.I):
            levels.append(1)
        else:
            continue
        later = later or bool(re.search(r"obtain|eligib|sponsor", near, re.I))
    return (max(levels), later) if levels else (0, False)


def degree_asked(text):
    line = next((x for x in re.split(r"\n|(?<=[.;])\s", text) if re.search(r"bachelor|\bB\.?[SA]\.?\b (?:in|degree)", x, re.I)), "")
    if not line:
        return ""
    either = re.search(r"equivalent|or (?:relevant|related|comparable|\d+)|in lieu|substitut|prefer|plus", line, re.I)
    return "Bachelor's (some flexibility)" if either else "Bachelor's"


def compare(text, skills=(), years=None, clearance="", skill_set=""):
    """Say what the posting asks for, what the person has, and how close it looks."""
    if not text.strip():
        return {"match": "Couldn't read", "asks": "", "have": [], "missing": []}
    joined = re.sub(r"\s+", " ", text)
    names = SKILL_SETS.get(skill_set) or set(SKILLS)
    wanted = {name for name, p in SKILLS.items() if name in names and p.search(joined)}
    mine = set()
    have = []
    for s in skills:
        spellings = [s, *word_search.SHORT_FORMS.get(s.lower(), [])]
        known = {
            name for name, p in SKILLS.items()
            if any(p.fullmatch(x) or word_search.found(x, name) and "*" in x or name.lower() == x.lower() for x in spellings)
        }
        mine |= known
        if known & wanted or word_search.term_found(s, joined):
            have.append(s)
    missing = sorted(wanted - mine)
    asked = years_asked(text)
    level, later = clearance_asked(text)
    degree = degree_asked(text)
    asks = []
    if asked:
        asks.append(f"{asked[-1]}+ years" + (f" ({asked[0]}+ for some parts)" if len(asked) > 1 else ""))
    if degree:
        asks.append(degree)
    if level:
        asks.append(CLEARANCES[level] + (" clearance (may be able to get it later)" if later else " clearance"))

    if not skills and years is None:
        return {"match": "", "asks": asks, "have": have, "missing": missing}
    held = CLEARANCES.index(clearance) if clearance in CLEARANCES else None
    concerns = []
    if years is not None and asked and years < asked[0]:
        concerns.append("fewer years than it asks for")
    if held is not None and level > held and not later:
        concerns.append("higher clearance than yours")
    # Clearances that can come later are worth a note, not a "Stretch."
    notes = ["may need a higher clearance"] if held is not None and level > held and later else []
    enough_years = not (years is not None and asked and years < asked[-1])
    # A long list, like a whole resume, overlaps with almost anything, so ask for more.
    hits_needed = 3 if len(skills) <= 8 else 5
    share = len(have) / (len(have) + len(missing)) if have or missing else 0
    if concerns:
        match = "Stretch"
    elif enough_years and not notes and (
        (len(have) >= 2 and share >= 0.4) or (len(have) >= hits_needed and share >= 0.15)
    ):
        match = "Strong"
    elif not skills or len(have) >= (2 if len(skills) >= 5 else 1) or (not have and not missing):
        match = "Possible"
    else:
        match = "Stretch"
        concerns.append("mentions few of your skills")
    return {"match": match, "asks": asks, "have": have, "missing": missing, "concerns": concerns + notes}


def add_matches(jobs, skills=(), years=None, clearance="", limit=80, skill_set=""):
    """Read up to 80 postings and add the comparison to each job."""
    with ThreadPoolExecutor(4) as pool:
        texts = list(pool.map(posting_text, jobs[:limit]))
    texts += [""] * (len(jobs) - len(texts))
    results = []
    for j, t in zip(jobs, texts):
        group = skill_set or j.get("group") or ("health" if re.search(industry_skills.HEALTH_TITLE, j["title"], re.I) else "")
        results.append({**j, **compare(t, skills, years, clearance, group), **extras(j, t, group)})
    return results


ENTRY = r"\b(entry|junior|jr|trainee|apprentice|new grad|graduate|early career|assistant|coordinator|i)\b"


LICENSES = compiled(industry_skills.HEALTH_LICENSES)
SHIFTS = {
    "nights": r"night shift|\bnights?\b|overnight", "evenings": r"evening shift|\bevenings?\b", "days": r"day shift|\bdays\b(?! (?:a|per|of|off|after|prior|from|before|within))|\bday\b(?=\s*$)",
    "weekends": r"\bweekends?\b", "on call": r"\bon[- ]call\b|\btake call\b|\bcall (?:rotation|coverage)\b",
}
NOT_NEEDED = r"\b(?:no|without|never|free)\b[^.;\n]{0,25}$"


def shifts(title, text):
    """Work hours. The title wins, because a posting's text often describes the whole department."""
    found = [name for name, p in SHIFTS.items() if name != "on call" and re.search(p, title, re.I)]
    if re.search(r"\bD/[NE]\b", title):
        found = ["days", "nights" if "D/N" in title else "evenings"]
    if not found:
        line = next((x for x in re.split(r"\n|(?<=[.;])\s", text) if re.search(r"\bshifts?\b|schedule|\bhours\b", x, re.I)
                     and any(re.search(p, x, re.I) for p in SHIFTS.values())), "")[:220]
        found = [n for n, p in SHIFTS.items() for m in [re.search(p, line, re.I)] if m and not re.search(NOT_NEEDED, line[:m.start()], re.I)]
    call = re.search(SHIFTS["on call"], text, re.I)
    if call and "on call" not in found and not re.search(NOT_NEEDED, text[max(0, call.start() - 30): call.start()], re.I):
        found.append("on call")
    return found


def licenses(title, text):
    """Certifications a posting asks for. "Reports to the RN" doesn't count."""
    lines = [title] + [x for x in re.split(r"\n|(?<=[.;])\s", text) if re.search(r"certif|licen[cs]|registr|credential|required|prefer|current|valid|must|\bBLS\b", x, re.I)]
    lines = [re.sub(r"\s+", " ", x) for x in lines if not re.search(r"supervis|reports? to|direction of|collaborat|assists? (?:the )?(?:RN|nurs)", x, re.I)]
    return [name for name, p in LICENSES.items() if any(p.search(x) for x in lines)]


def group_is_oral(title, text):
    """"Surgical assistant" is a hospital job or an oral surgery office job. They need different training."""
    return bool(re.search(r"surg|assist", title, re.I) and re.search(r"oral (?:surg|(?:and|&) maxillofacial)|\bOMFS\b|\bdentist|dental", f"{title} {text}", re.I)
                and not re.search(r"\bCSFA\b|\bhospital-based\b|perioperative", text, re.I) and len(re.findall(r"oral surg|maxillofacial|OMFS|dentist|dental (?!(?:insurance|coverage|plan|benefit|and vision|, vision|,))", text, re.I)) >= 2)


def extras(job, text, skill_set=""):
    """Pay, job type, and whether it's a starter job, from the posting itself."""
    listed = re.sub(r"^([\d.]+)-([\d.]+)", r"$\1 - $\2", job["pay"])  # Lever leaves out the dollar signs.
    found = pay.find(listed) or pay.find(text)
    asked = years_asked(text)
    kind = f"{job['title']} {job.get('type', '')}"
    if re.search(r"\bprn\b|per[- ]diem|as needed|\bpool\b", kind, re.I):
        kind = "As needed (PRN)"
    elif re.search(r"part[- ]?time|\bPT\b(?!.*(?:therap|rehab))", kind) or re.search(r"part[- ]?time", kind, re.I):
        kind = "Part time"
    elif re.search(r"contract\b|contractor|\btravel\b(?= )|temporary|\btemp\b|fixed[- ]term|seasonal", kind, re.I):
        kind = "Contract or temporary"
    else:
        kind = "Full time" if re.search(r"full[- ]?time|permanent|regular|\bFT\b", kind, re.I) else ""
    return {
        "pay": pay.words(found) if found else job["pay"],
        "pay_varies": bool(found) and len({r[:2] for r in pay.ranges(text) if r[2] == found[2]}) > 1,
        "top_pay": pay.most(found) if found else None,
        "kind": kind,
        "licenses": licenses(job["title"], text) if skill_set == "health" else [],
        "oral": group_is_oral(job["title"], text) if skill_set == "health" else False,
        "shifts": shifts(job["title"], text) if skill_set == "health" else [],
        "entry": asked[-1] <= 2 if asked else bool(re.search(ENTRY, job["title"], re.I)),
    }


class SeenJobs:
    """Remember which jobs were already shown, so new ones stand out."""

    def __init__(self):
        self.seen, self.path = {}, None

    def use_file(self, path):
        self.path = path
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.seen = {**json.load(f), **self.seen}

    def mark(self, jobs, limit=None, today=None):
        """Flag jobs not shown before, put them first, and keep up to the limit.

        The first search has nothing to compare with, so it flags nothing.
        """
        today = today or date.today()
        first = not self.seen
        jobs = [{**j, "new": not first and j["url"] not in self.seen} for j in jobs]
        unseen = [j for j in jobs if j["url"] not in self.seen]
        jobs = (unseen + [j for j in jobs if j["url"] in self.seen])[:limit]
        for j in jobs:
            self.seen.setdefault(j["url"], today.isoformat())
        cutoff = (today - timedelta(days=365)).isoformat()
        self.seen = {u: d for u, d in self.seen.items() if d >= cutoff}
        if self.path:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.seen, f)
        return first, jobs
