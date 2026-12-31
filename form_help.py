"""Understand what people type in the Step 1 boxes, even if it's short or misspelled."""
import difflib
import re

import personal_search
import word_search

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
    "Marketing and creative": "marketing, creative, advertising, communications, social media, public relations",
    "Finance and accounting": "finance, accounting, bookkeeping, tax, audit",
    "HR and recruiting": "hr, human resources, recruiting, recruitment, people operations, talent acquisition",
    "Surgery and operating room": "surgery, surgical, operating room, or, scrub, perioperative",
    "Nursing": "nurse, rn, registered nurse, nurses",
    "Medical assisting and patient care": "medical, patient care, health, healthcare, health care, hospital, medical assisting",
    "Therapy and behavioral health": "therapy, therapist, mental health, behavioral health, counseling",
    "Medical office and billing": "medical office, medical billing, billing and coding, medical coding",
    "Retail and stores": "retail, store, stores, shop, retail sales",
    "Food service": "food, restaurant, restaurants, kitchen, cooking, food services",
    "Warehouse and driving": "warehouse, driving, delivery, shipping",
    "Trades and maintenance": "trades, trade, maintenance, skilled trades, factory",
    "Customer service": "customer support, customer care, call center, service rep",
    "Office and admin": "office, admin, administrative, clerical, secretary",
    "Teaching and child care": "teaching, education, child care, childcare, daycare, school",
    "Cleaning and security": "cleaning, janitorial, housekeeping, custodial",
    "Product management": "product, product manager, product owner",
    "Project and program management": "project management, program management, project manager, scrum master, pmo",
    "Operations and supply chain": "operations, supply chain, procurement, purchasing, buyer",
    "Engineering": "engineer, mechanical engineering, electrical engineering, civil engineering, manufacturing engineering",
    "Manufacturing and production": "production, assembly, machine operator, machinist",
    "Auto repair and detailing": "auto, automotive, auto repair, auto body, cars, mechanic shop",
    "Legal": "law, lawyer, attorney, paralegal",
    "Compliance and policy": "compliance, policy, risk, governance, trust and safety, ai policy, ai governance, ai safety",
    "Design": "designer, ux, ui, user experience, product design",
    "Science and labs": "science, lab, laboratory, research, scientist",
    "Doctors and other providers": "doctor, physician, provider, nurse practitioner, pharmacist, dentist, dietitian",
    "Real estate and property": "real estate, property management, leasing, mortgage",
    "Social services and home care": "social services, social work, home care, caregiving, caregiver, case management",
    "Construction": "construction management, estimating, building",
    "Solutions and sales engineering": "solutions engineering, sales engineering, solutions architect, implementation",
    "Hospitality and events": "hospitality, hotel, hotels, events, travel, fitness",
    "Babysitting and pet care": "babysitting, babysitter, nanny jobs, dog walking, dog walker, pet sitting, pet care, pets, animals",
    "Government and public service": "government, public service, public safety, police, federal, city jobs, county jobs, state jobs, law enforcement, military base",
    "Management and leadership": "management, manager, leadership, supervisor, director, executive",
    "Internships": "intern, internship, interns, apprenticeship, new grad",
}
# Suggested in the list, next to the fields.
JOB_TITLES = [
    "Account executive", "Accountant", "Customer success manager", "Data analyst", "Financial analyst", "Graphic designer",
    "Help desk", "HR generalist", "Marketing manager", "Payroll", "Recruiter", "Recruiting coordinator", "Sales associate",
    "Sales development representative", "SOC analyst", "Social media manager", "Software engineer", "Systems administrator",
    "Surgical assistant", "Surgical tech", "Sterile processing", "Operating room nurse", "Medical assistant", "Dental assistant", "Phlebotomist", "Medical biller",
    "Administrative assistant", "Barista", "Cashier", "Cook", "Crew member", "Custodian", "Customer service representative", "Delivery driver", "Electrician", "Maintenance technician", "Nanny", "Receptionist", "Security guard", "Server", "Stocker", "Store manager", "Teacher", "Warehouse associate",
]
# Jobs with several names. The search looks for all of them, as exact phrases.
SAME_JOB = {
    "Surgical assistant": '"surgical assist*" OR "surgery assist*" OR "surgical first" OR "first assist*" OR "surgical tech first" OR csfa OR crnfa OR rnfa',
    "Surgical tech": '"surgical tech*" OR "surgery tech*" OR "surg tech*" OR "scrub tech*" OR "or tech*" OR "operating room tech*" OR cst',
    "Sterile processing": '"sterile processing" OR "central sterile" OR "spd tech*" OR "instrument tech*"',
    "Operating room nurse": '"or rn" OR "or registered" OR "or nurse*" OR "or circulator" OR "operating room r*" OR "rn circulator" OR "rn operating room" OR "rn or" OR "registered nurse or" OR "nurse operating room"',
    "Medical assistant": '"medical assistant*" OR "medical asst" OR cma OR ccma',
    "Phlebotomist": "phlebotom*",
    "Security guard": '"security guard*" OR "unarmed security" OR "armed security" OR "retail security" OR "patrol officer*" OR "lobby security"',
    "Custodian": "custodian* OR janitor* OR housekeep*", "Nanny": "nanny OR nannies OR babysitter*",
    "Maintenance technician": '"maintenance tech*" OR "maintenance mechanic*"', "Delivery driver": '"delivery driver*" OR courier* OR "truck driver*"',
    # Stores and restaurants rarely use the plain name. The person at the register is often a "team member" or "store associate."
    "Cashier": 'cashier* OR "store associate*" OR "retail associate*" OR "retail sales associate*" OR "sales associate*" OR "team member*" OR "crew member*" OR "guest service*" OR "front end associate*"',
    "Crew member": '"crew member*" OR "team member*" OR "restaurant crew" OR "food service work*" OR "food service associate*" OR "food service attendant*" OR "fast food" OR "quick service" OR "kitchen crew"',
    "Cook": '"line cook*" OR cook OR cooks OR "prep cook*" OR "grill cook*" OR "pizza maker*" OR "kitchen staff" OR "kitchen team*"',
    "Barista": 'barista* OR "cafe associate*" OR "cafe attendant*" OR "coffee shop"', "Server": '"food server*" OR "restaurant server*" OR waiter* OR waitress* OR "server assistant*" OR "banquet server*" OR "food runner*" OR busser*',
    "Stocker": 'stocker* OR "stock associate*" OR "overnight stock*" OR "inventory associate*" OR merchandiser* OR "stockroom*" OR "replenishment"',
    "Warehouse associate": '"warehouse associate*" OR "warehouse worker*" OR "warehouse team*" OR "warehouse operator*" OR "warehouse tech*" OR "material handler*" OR "order picker*" OR "picker*" OR packer* OR "forklift*" OR "fulfillment associate*" OR "package handler*"',
    "Medical biller": '"medical bill*" OR "billing special*" OR "medical cod*" OR "patient account*" OR "revenue cycle"',
}
SAME_AS = {
    "surgical first assistant": "Surgical assistant", "first assist": "Surgical assistant", "first assistant": "Surgical assistant", "csfa": "Surgical assistant", "csa": "Surgical assistant",
    "certified surgical assistant": "Surgical assistant", "certified surgical first assistant": "Surgical assistant",
    "surgical technologist": "Surgical tech", "surgical technician": "Surgical tech", "scrub tech": "Surgical tech", "operating room tech": "Surgical tech", "cst": "Surgical tech",
    "certified surgical technologist": "Surgical tech", "or nurse": "Operating room nurse", "operating room rn": "Operating room nurse", "phlebotomy": "Phlebotomist",
}


# Capital letters matter here: "OR nurse" is a job, but "LPN or RN" isn't, and CST is also a time zone.
TITLE_CHECK = {
    "Surgical tech": r"(?i:surg\w*\.? tech|scrub|operating room tech)|\bOR Tech|\bO\.R\. Tech",
    "Operating room nurse": r"(?i:operating room|circulator|perioperative)|(?<!LPN )(?<!LVN )(?<!NP )(?<!PA )\bOR (?:RN|Nurse|Registered|Staff)|\b(?:RN|Nurse)\W{1,4}OR\b(?! (?:LPN|LVN|NP|PA|RN))",
    "Sterile processing": r"(?i:sterile|\bspd\b|surgical instrument)",
}


def right_job(title, posting_title):
    return title not in TITLE_CHECK or bool(re.search(TITLE_CHECK[title], posting_title))


def search_for(title):
    return SAME_JOB.get(title, title)


ANYWHERE = "Anywhere in the U.S."
DMV = personal_search.DMV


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
    # "OR tech" means operating room, not the search word OR.
    typed = re.sub(r"^o\.?r\.? (?=(tech|nurse|rn|assistant|aide)\b)", "operating room ", typed.strip(), flags=re.I)
    if not typed:
        return "", "", "Start with the job box. Type a job, like cashier or accountant, or pick one from the list. Then press play again."
    names = {plain(f): f for f in OTHER_NAMES}
    names.update({plain(n): f for f, others in OTHER_NAMES.items() for n in others.split(",")})
    words = re.sub(r" (jobs?|roles?|positions?|careers?)$", "", plain(typed))
    if words in names:
        field = names[words]
        same = plain(field) == words
        return field, "", "" if same else f"Showing everything in {field}. For fewer, type a job title, like {hint(field)}."
    if re.search(r'["()*|,]|\b(?:AND|OR|NOT)\b', typed):
        return "", typed, ""  # A detailed search. Leave it as typed.
    titles = {**{plain(t): t for t in JOB_TITLES}, **SAME_AS}
    if words in titles:
        return "", titles[words], ""
    # "surg" is the start of a word it knows, so look for every word that starts that way.
    known = {w for n in [*names, *titles] for w in n.split()}
    if len(words) >= 3 and " " not in words and words not in known and any(w.startswith(words) for w in known):
        return "", f"{words}*", f'Showing jobs with a word that starts with "{words}". For fewer, type the whole word.'
    guess = closest(words, [*names, *titles])
    if guess in names:
        return names[guess], "", f'Showing {names[guess]}, the closest match to "{typed}".'
    if guess:
        return "", titles[guess], f'Showing {titles[guess]}, the closest match to "{typed}".'
    return "", re.sub(r"\s+(jobs?|roles?|positions?)$", "", typed, flags=re.I), ""


def jobs(*typed):
    """Read one or more jobs from one or more boxes. Returns [(field, job title)], messages."""
    wanted, notes = [], []
    for text in filter(None, (t.strip() for t in typed)):
        for part in split(text):
            field, title, note = job(part)
            if (field or title) and (field, title) not in wanted:
                wanted.append((field, title))
                notes.append(note)
    if not wanted:
        notes = [job("")[2]]
    elif len(wanted) > 1:
        notes = [n for n in notes if "closest match" in n or "starts with" in n]
    return wanted, list(filter(None, notes))


def job_types(typed):
    """"Part time, PRN" is two types. Any type, or nothing recognized, means no filter."""
    kinds = {"Full time": r"full", "Part time": r"part", "Contract or temporary": r"contract|temp|travel|season", "As needed (PRN)": r"prn|as needed|per diem"}
    return [k for k, p in kinds.items() if re.search(p, typed, re.I)]


def split(text):
    """"Nursing, surgical tech" is two jobs. "AI, SOC analyst" is left for the title search to read."""
    if re.search(r'["()*|]|\bAND\b|\bOR\b|\bNOT\b', text) or word_search.share_role(text) != text:
        return [text]
    if "," in text or ";" in text:
        return [p.strip() for p in re.split(r"[,;]", text) if p.strip()]
    known = {plain(n) for f, others in OTHER_NAMES.items() for n in [f, *others.split(",")]} | {plain(t) for t in JOB_TITLES} | set(SAME_AS)
    parts = [p.strip() for p in re.split(r"\s+(?:and|or|&)\s+|\s*/\s*", text, flags=re.I) if p.strip()]
    # Only split "accounting and HR" when both sides are jobs, so "sales and customer success" stays whole.
    return parts if len(parts) > 1 and plain(text) not in known and all(plain(p) in known for p in parts) else [text]


def states(typed):
    """Return ([states], message). "MD, VA" is two states. "Baltimore, MD" is one."""
    parts = [p for p in re.split(r"[,;/]|\s+(?:and|or|&)\s+", typed) if p.strip()]
    read = [state(p) for p in parts]
    # "Washington, D.C." and the ready-made choices have commas of their own.
    if len(parts) < 2 or state(typed)[0] == DMV or plain(typed) in ("washington d c", "washington dc"):
        one, note = state(typed)
        return [one], note
    codes = {c.lower() for c in personal_search.STATES.values()} | {plain(n) for n in personal_search.STATES} | {"dc", "d c", "washington dc", "washington d c", "dmv"}
    real = [plain(p) in codes or "closest match" in r[1] for p, r in zip(parts, read)]
    if sum(real) == 1:
        one, note = state(next(p for p, ok in zip(parts, real) if ok))
        return [one], note or f"Showing all of {one}. To search near a city, use the City or ZIP box."
    picked = [r[0] for r in read if r[0] != ANYWHERE]
    unknown = [p.strip() for p, r in zip(parts, read) if r[0] == ANYWHERE]
    note = f"I didn't recognize {', '.join(unknown)}, so it was left out." if unknown and picked else ""
    return list(dict.fromkeys(picked)) or [ANYWHERE], note


def all_states(*typed):
    """Every state picked across the boxes. A real state beats "Anywhere," which is only the starting choice."""
    read = [(t, *states(t)) for t in typed if t.strip()]
    picked = list(dict.fromkeys(s for _, found, _ in read for s in found if s != ANYWHERE))
    notes = [
        f"I didn't recognize {t.strip()}, so it was left out." if picked and found == [ANYWHERE] else note
        for t, found, note in read if note
    ]
    return picked or [ANYWHERE], notes


def hint(field):
    return {
        "Sales and customer success": "account executive", "Marketing and creative": "social media manager",
        "Finance and accounting": "accountant", "HR and recruiting": "recruiter", "Cybersecurity": "SOC analyst",
        "Surgery and operating room": "surgical assistant", "Nursing": "operating room nurse", "Medical assisting and patient care": "medical assistant",
        "Therapy and behavioral health": "counselor", "Medical office and billing": "medical biller", "IT support and networking": "help desk", "Data and AI": "data analyst",
        "Retail and stores": "store associate",
        "Food service": "cook",
        "Warehouse and driving": "forklift",
        "Trades and maintenance": "electrician",
        "Customer service": "customer service representative",
        "Office and admin": "receptionist",
        "Teaching and child care": "nanny",
        "Cleaning and security": "custodian",
        "Product management": "product manager",
        "Project and program management": "scrum master",
        "Operations and supply chain": "buyer",
        "Engineering": "mechanical engineer",
        "Manufacturing and production": "machine operator",
        "Auto repair and detailing": "car detailer",
        "Legal": "paralegal",
        "Compliance and policy": "policy analyst",
        "Design": "product designer",
        "Science and labs": "lab technician",
        "Doctors and other providers": "pharmacist",
        "Real estate and property": "leasing consultant",
        "Social services and home care": "case manager",
        "Construction": "estimator",
        "Solutions and sales engineering": "solutions engineer",
        "Hospitality and events": "event coordinator",
        "Internships": "marketing intern",
        "Babysitting and pet care": "nanny",
        "Government and public service": "police officer",
        "Management and leadership": "general manager",
    }.get(field, "senior engineer")


def state(typed):
    """Return (state, message). Takes a name, a two-letter code, or a small misspelling."""
    words = plain(typed)
    if words in ("", "any", "anywhere", "all", "us", "usa", "u s", "united states", "anywhere in the u s", "remote"):
        return ANYWHERE, ""
    if words in ("dc", "d c", "washington dc", "washington d c", "district of columbia"):
        return "Washington, D.C.", ""
    if words in ("dmv", "dc maryland and virginia", "d c maryland and virginia", "dc area", "washington dc area", "dc md va", "md dc va"):
        return DMV, ""
    names = {plain(n): n for n in personal_search.STATES}
    codes = {c.lower(): n for n, c in personal_search.STATES.items()}
    # "Baltimore, MD" has the state at the end.
    last = plain(typed.split(",")[-1]) if "," in typed else words
    found = names.get(words) or codes.get(words) or names.get(last) or codes.get(last)
    if found:
        return found, "" if words in names or words in codes else f"Showing all of {found}. To search near a city, use the City or ZIP box."
    for name, cities in personal_search.CITIES.items():
        if re.fullmatch(cities, words, re.I):
            return name, f"Showing all of {name}. To search near a city, use the City or ZIP box."
    guess = closest(words, names)
    if guess:
        return names[guess], f'Showing {names[guess]}, the closest match to "{typed.strip()}".'
    return ANYWHERE, f'"{typed.strip()}" isn\'t a state I know, so this covers the whole U.S. Try a state name, like Maryland.'
