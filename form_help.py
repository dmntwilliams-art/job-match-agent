"""Understand what people type in the Step 1 boxes, even if it's short or misspelled."""
import difflib
import re

import personal_search

# Other names people use for each field.
OTHER_NAMES = {
    "Cybersecurity": "cyber, cyber security, information security, infosec, security",
    "Penetration testing": "pentesting, pen testing, pentest, red team",
    "Software engineering": "software, software development, programming, coding, developer, web development",
    "Cloud and DevOps": "cloud, devops, sre, site reliability",
    "Architecture": "it architecture, enterprise architecture",
    "Data and AI": "data, ai, artificial intelligence, data science, machine learning, analytics",
    "IT support and networking": "it, information technology, it support, tech support, technical support, help desk and networking, networking, tech",
    "Sales and customer success": "sales, customer success, business development, account management",
    "Marketing and creative": "marketing, creative, advertising, communications, design, social media, public relations",
    "Finance and accounting": "finance, accounting, bookkeeping, tax, audit",
    "HR and recruiting": "hr, human resources, recruiting, recruitment, people operations, talent acquisition",
}
# Suggested in the list, next to the fields.
JOB_TITLES = [
    "Account executive", "Accountant", "Customer success manager", "Data analyst", "Financial analyst", "Graphic designer",
    "Help desk", "HR generalist", "Marketing manager", "Payroll", "Recruiter", "Recruiting coordinator", "Sales associate",
    "Sales development representative", "SOC analyst", "Social media manager", "Software engineer", "Systems administrator",
]
ANYWHERE = "Anywhere in the U.S."


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text.lower().replace("&", " and "))).strip()


def closest(text, choices):
    """The choice someone most likely meant, or None. Short words must match exactly."""
    if len(text) < 5:
        return None
    found = difflib.get_close_matches(text, choices, n=1, cutoff=0.86)
    return found[0] if found else None


def job(typed):
    """Return (field, job title, message). One of the first two is empty."""
    typed = typed.strip()
    if not typed:
        return "", "", "Type a job or pick one from the list, then press play again."
    names = {plain(f): f for f in OTHER_NAMES}
    names.update({plain(n): f for f, others in OTHER_NAMES.items() for n in others.split(",")})
    words = re.sub(r" (jobs?|roles?|positions?|careers?)$", "", plain(typed))
    if words in names:
        field = names[words]
        same = plain(field) == words
        return field, "", "" if same else f"Showing everything in {field}. For fewer, type a job title, like {hint(field)}."
    if re.search(r'["()*|,]|\b(?:AND|OR|NOT)\b', typed):
        return "", typed, ""  # A detailed search. Leave it as typed.
    titles = {plain(t): t for t in JOB_TITLES}
    if words in titles:
        return "", titles[words], ""
    guess = closest(words, [*names, *titles])
    if guess in names:
        return names[guess], "", f'Showing {names[guess]}, the closest match to "{typed}".'
    if guess:
        return "", titles[guess], f'Showing {titles[guess]}, the closest match to "{typed}".'
    return "", re.sub(r"\s+(jobs?|roles?|positions?)$", "", typed, flags=re.I), ""


def hint(field):
    return {
        "Sales and customer success": "account executive", "Marketing and creative": "social media manager",
        "Finance and accounting": "accountant", "HR and recruiting": "recruiter", "Cybersecurity": "SOC analyst",
        "IT support and networking": "help desk", "Data and AI": "data analyst",
    }.get(field, "senior engineer")


def state(typed):
    """Return (state, message). Takes a name, a two-letter code, or a small misspelling."""
    words = plain(typed)
    if words in ("", "any", "anywhere", "all", "us", "usa", "u s", "united states", "anywhere in the u s", "remote"):
        return ANYWHERE, ""
    if words in ("dc", "d c", "washington dc", "washington d c", "district of columbia"):
        return "Washington, D.C.", ""
    names = {plain(n): n for n in personal_search.STATES}
    codes = {c.lower(): n for n, c in personal_search.STATES.items()}
    # "Baltimore, MD" has the state at the end.
    last = plain(typed.split(",")[-1]) if "," in typed else words
    found = names.get(words) or codes.get(words) or names.get(last) or codes.get(last)
    if found:
        return found, "" if words in names or words in codes else f"Showing all of {found}. It can't search by city yet."
    for name, cities in personal_search.CITIES.items():
        if re.fullmatch(cities, words, re.I):
            return name, f"Showing all of {name}. It can't search by city yet."
    guess = closest(words, names)
    if guess:
        return names[guess], f'Showing {names[guess]}, the closest match to "{typed.strip()}".'
    return ANYWHERE, f'"{typed.strip()}" isn\'t a state I know, so this covers the whole U.S. Try a state name, like Maryland.'
