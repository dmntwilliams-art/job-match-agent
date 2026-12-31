"""The screens behind try_it.ipynb. Each box in the notebook calls one function here."""
import html
import os
import re
import urllib.parse

from IPython.display import HTML, display

import experience_match
import find_jobs as feeds
import form_help
import near
import personal_search
import resume_help
import resume_match
import resume_reader

FIELDS = {
    "Cybersecurity": "cybersecurity",
    "Penetration testing": "penetration-testing",
    "Software engineering": "software-engineering",
    "Cloud and DevOps": "cloud-devops",
    "Architecture": "architecture",
    "Data and AI": "data-ai",
    "IT support and networking": "it-support-networking",
    "Sales and customer success": "sales",
    "Marketing and creative": "marketing",
    "Finance and accounting": "finance",
    "HR and recruiting": "hr-recruiting",
    "Surgery and operating room": "surgical",
    "Nursing": "nursing",
    "Medical assisting and patient care": "patient-care",
    "Therapy and behavioral health": "therapy",
    "Medical office and billing": "medical-office",
    "Retail and stores": "retail",
    "Food service": "food-service",
    "Warehouse and driving": "warehouse-driving",
    "Trades and maintenance": "trades",
    "Customer service": "customer-service",
    "Office and admin": "office-admin",
    "Teaching and child care": "teaching-childcare",
    "Cleaning and security": "cleaning-security",
    "Product management": "product-management",
    "Project and program management": "project-program",
    "Operations and supply chain": "operations-supply-chain",
    "Engineering": "engineering",
    "Manufacturing and production": "manufacturing",
    "Auto repair and detailing": "auto-repair",
    "Legal": "legal",
    "Compliance and policy": "compliance-policy",
    "Design": "design-ux",
    "Science and labs": "science-labs",
    "Doctors and other providers": "providers",
    "Real estate and property": "real-estate",
    "Social services and home care": "social-services",
    "Construction": "construction",
    "Solutions and sales engineering": "solutions-engineering",
    "Hospitality and events": "hospitality-events",
    "Internships": "internships",
    "Babysitting and pet care": "babysitting-pets",
    "Government and public service": "government",
    "Management and leadership": "management",
}
MOST = 150  # Reading more postings than this at once takes too long.
LOOK_BACK = (30, 60, 90)  # Where "See more jobs" looks once a search runs out.
COLORS = {"Strong": "#1a7f37", "Possible": "#8a5a00", "Stretch": "#5f6368"}
ORDER = {"Strong": 0, "Possible": 1, "Stretch": 2, "Couldn't read": 3}
DRIVE_FILE = "/content/drive/MyDrive/job-match-agent/seen_jobs.json"
# The choices in "More options," and what they mean if someone skips that box.
SORTS = {
    "Newest": lambda j: -int(re.sub(r"\D", "", j["posted"]) or 0),
    "Closest": lambda j: j["miles"] if j.get("miles") is not None else 9999,
    "Highest pay": lambda j: -(j["top_pay"] or 0),
    "Closing soon": lambda j: j.get("closes") or "9999",
}
DEFAULTS = {
    "skip_words": "", "level": "Any level", "job_type": "Any type", "min_pay": "", "posted": "14 days", "skills": "", "years": "",
    "clearance": "Prefer not to say", "show": "Strong and possible", "only_new": False, "remember": False, "no_degree": False, "sort": "Best match",
}
STYLE = """<style>
.jobs{border-collapse:collapse}.jobs td,.jobs th{text-align:left!important;vertical-align:top;padding:10px;max-width:420px}
.jobs tr{border-bottom:1px solid rgba(128,128,128,.35)}.jobs details div{margin-top:4px}.jobs summary{cursor:pointer}
@media(max-width:640px){.jobs tr,.jobs td{display:block;max-width:none}.jobs th{display:none}.jobs td{padding:3px 0}.jobs tr{padding:12px 0}}
</style>"""
FEEDBACK = "https://docs.google.com/forms/d/e/1FAIpQLSeFFBZt1nO-HQwFl66_zD0kvqlvZYxXIxfKTR_TGpNF0l0DTA/viewform"
e = html.escape
session = {}


def reset():
    session.clear()
    session.update(basics=None, options=dict(DEFAULTS), resume=None, jobs=[], done=set(), days=14, seen=experience_match.SeenJobs())


reset()


def pick_file(use):
    """Show the upload button. Returns None, with a plain message, if it doesn't work out."""
    try:
        from google.colab import files
    except ImportError:
        print("Adding a resume only works in Google Colab.")
        return None
    try:
        found = resume_reader.from_upload(files.upload, use)
    except ValueError as problem:
        print(f"That resume didn't work. {problem}")
        return None
    if found is None:
        print("No file was picked.")
    return found


def pill(text, color):
    return (
        f"<span style='background:{color};color:#fff;border-radius:10px;padding:2px 8px;"
        f"white-space:nowrap;font-size:12px'>{e(text)}</span>"
    )


def listed(items, limit=20):
    extra = f" and {len(items) - limit} more" if len(items) > limit else ""
    return e(", ".join(items[:limit])) + extra


def yearly(text):
    """Turn "60000", "$60k", or "25 an hour" into yearly pay."""
    m = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*(k)?", text, re.I)
    if not m:
        return None
    amount = float(m.group(1).replace(",", "")) * (1000 if m.group(2) else 1)
    return amount * 2080 if amount < 400 else amount


def row(number, j, skills, personal):
    link = f"<a href='{e(j['url'], quote=True)}' target='_blank' rel='noopener'><b>{e(j['title'].strip())}</b></a>"
    new = pill("NEW", "#0b57d0") + " " if j["new"] else ""
    short = [f"{len(j['have'])} of {len(j['have']) + len(j['missing'])} skills"] if skills else []
    short += [a.split(" (")[0] for a in j["asks"]]
    short += [j["kind"]] if j["kind"] in ("Part time", "Contract or temporary", "As needed (PRN)") else []
    short += ["Oral surgery office"] if j["oral"] else []
    short += ["Mentions " + ", ".join(j["licenses"][:3]) + (" and more" if len(j["licenses"]) > 3 else "")] if j["licenses"] else []
    more = [
        ("Keep in mind", e("; ".join(j.get("concerns") or []).capitalize())),
        ("You have", listed(j["have"]) if skills else ""),
        ("Also mentions" if skills else "Skills mentioned", listed(j["missing"])),
        ("Certifications and licenses mentioned", listed(j["licenses"])),
        ("Schedule mentioned", e(", ".join(j["shifts"]).capitalize())),
        ("They ask for", "; ".join(e(a) for a in j["asks"])),
        ("Pay", "It depends on location or level. This is the full range." if j["pay_varies"] else ""),
    ]
    more = "".join(f"<div><b>{k}:</b> {v}</div>" for k, v in more if v)
    wants = e(" \u00b7 ".join(short) or "Not listed")
    cells = [f"<b>{number}</b>"]
    if personal:
        cells.append(pill(j["match"], COLORS.get(j["match"], "#5f6368")))
    cells += [
        f"{new}{link}<br>{e(j['company'])} \u00b7 {e(j['location'])}" + (f" ({round(j['miles'])} miles)" if (j.get("miles") or 0) >= 1 and j["miles"] <= 200 else ""),
        f"{wants}<details><summary>Details</summary>{more}</details>" if more else wants,
        e(j["pay"]) or "Pay not listed",
        f"<span style='white-space:nowrap'>{e(j['posted'])}</span>",
    ]
    return "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"


def find_jobs(field, job_title="", state="", where="", use_my_resume=False, another_job="", more_states=(), city="", within="25 miles"):
    """Step 1. The first box takes a field or any job title."""
    if job_title.strip():  # Pages opened before December 30, 2026 have a separate box for this.
        wanted, notes = [("", job_title.strip())], []
    else:
        wanted, notes = form_help.jobs(field, another_job)
    if not wanted:
        return print(notes[0])
    states, place_notes = form_help.all_states(state, *more_states)
    for line in filter(None, (*notes, *place_notes)):
        print(line)
    home, reach = near.find(city), int((re.search(r"\d+", str(within)) or re.search("25", "25")).group())
    if city.strip() and not home:
        print(f"I didn't recognize {city.strip()!r}. Try a city and state, like Bowie, MD, or a ZIP code. Searching without it.")
    if home:
        print(f"Showing jobs within {reach} miles of {home[0]}, {home[1]}" + ("." if where == "In person or hybrid" else ", plus remote ones."))
        states = [form_help.ANYWHERE]  # The city decides, so a job just over the state line still counts.
    session["basics"] = dict(wanted=wanted, states=states, where=where, home=home, reach=reach)
    if not use_my_resume:
        session["resume"] = None  # Unchecking the box forgets it.
    elif not session["resume"]:
        print("Click the button below and pick your resume (PDF, Word, or text file).")
        session["resume"] = pick_file(resume_reader.summarize)
        if session["resume"] is None:
            print("Searching without it.\n")
    show_results()


def more_options(**choices):
    """The optional box. Runs the same search again with these choices added."""
    if not session["basics"]:
        return print("Start with Step 1. Press its play button first, then come back here.")
    if choices == DEFAULTS and session["options"] == DEFAULTS:
        return print("Nothing was changed here, so your results from Step 1 still stand.")
    session["options"] = {**DEFAULTS, **choices}
    return show_results()


def more_jobs():
    """The "See more jobs" box. Adds the next jobs from the same search, then looks further back."""
    if not session["basics"]:
        return print("Start with Step 1. Press its play button first, then come back here.")
    return show_results(more=True)


def table(jobs, start, skills, personal):
    heads = ["#"] + (["Match"] if personal else []) + ["Job", "What they want", "Pay", "Posted"]
    return (
        "<table class='jobs'><tr>" + "".join(f"<th>{h}</th>" for h in heads) + "</tr>"
        + "".join(row(i, j, skills, personal) for i, j in enumerate(jobs, start)) + "</table>"
    )


def once(j):
    """What makes a job the same job. Federal announcements often share a title and agency, so their link decides."""
    return (j["company"], j["title"], j["url"] if j.get("federal") else "")


def federal(basics):
    """A link to the same search on USAJOBS, the government's own job site. Nothing is sent unless they click it."""
    word = next((title or field.split(" and ")[0] for field, title in basics["wanted"]), "")
    word = re.sub(r"[*()\"]|\b(?:AND|OR|NOT)\b.*", " ", word).strip()
    ask = {"k": word}
    if basics["home"]:
        state = next((n for n, c in personal_search.STATES.items() if c == basics["home"][1]), "District of Columbia")
        ask |= {"l": f"{basics['home'][0]}, {state}", "r": min((5, 10, 25, 50, 75, 100, 200), key=lambda n: abs(n - basics["reach"]))}
    elif len(basics["states"]) == 1 and basics["states"][0] in personal_search.STATES:
        ask["l"] = basics["states"][0]
    url = "https://www.usajobs.gov/search/results/?" + urllib.parse.urlencode({k: v for k, v in ask.items() if v})
    return f"<p><b>Federal jobs:</b> <a href='{e(url, quote=True)}' target='_blank' rel='noopener'>See this search on USAJOBS</a>, the government's own site.</p>"


def show_results(more=False):
    basics, options, resume = session["basics"], session["options"], session["resume"]
    seen = session["seen"]
    if options["remember"] and not seen.path:
        try:
            from google.colab import drive
            print("Google will ask if this can use your Drive. That's how it remembers the jobs you've seen.")
            drive.mount("/content/drive")
            seen.use_file(DRIVE_FILE)
        except Exception:
            print("Drive didn't connect, so new jobs are only tracked until you close this page.")

    skills = personal_search.words(options["skills"])
    typed = {s.lower() for s in skills}
    skills += [s for s in (resume or {}).get("skills", []) if s.lower() not in typed]
    number = re.search(r"\d+", options["years"])
    years = int(number.group()) if number else (resume or {}).get("years")
    if options["years"].strip() and not number:
        print("Type your years as a number, like 5. They weren't used this time.")
    if resume and not more:
        print(f"Found on your resume: {', '.join(resume['skills']) or 'no skills I recognize'}.")
        if years is None:
            print("It doesn't say how many years you have. You can add that in More options.")
        elif not number:
            print(f"Using {years} years of experience, from your resume.")
    personal = bool(skills) or years is not None
    if options != DEFAULTS and not more:
        print("Your choices in More options are on. To turn them off, set them back and press play there.")

    if not more:
        session.update(jobs=[], done=set())
    days = session["days"] if more else 36500 if options["posted"] == "Any time" else int(options["posted"].split()[0])
    everything = personal_search.read_all()

    def look(within):
        """Every job asked for, once each."""
        found = {}
        for field, title in basics["wanted"]:
            # With a job title, any field file works, because the title replaces its rules.
            file = FIELDS.get(field, "cybersecurity")
            group = "" if title else feeds.load_search(os.path.join(personal_search.HERE, "fields", file + ".json")).get("skill_set", "it")
            for j in personal_search.search(
                everything, file, form_help.search_for(title), basics["states"], basics["where"], options["level"], options["skip_words"], within,
            ):
                if form_help.right_job(title, j["title"]):
                    found.setdefault(once(j), {**j, "group": group})
        found = list(found.values())
        if basics["home"]:
            for j in found:
                j["miles"] = near.closest(j, basics["home"])
            found = [j for j in found if (j["miles"] is not None and j["miles"] <= basics["reach"]) or ("remote" in j["location"].lower() and basics["where"] != "In person or hybrid")]
        found.sort(key=lambda j: j["posted"], reverse=True)
        # The page shows a limited number, so the order asked for decides which ones come first.
        if options["sort"] == "Closest" and basics["home"]:
            found.sort(key=lambda j: j["miles"] if j["miles"] is not None else 9999)
        if options["sort"] == "Closing soon":
            found.sort(key=lambda j: j.get("closes") or "9999")
        return found

    def left(within):
        return [j for j in look(within) if once(j) not in session["done"]]

    jobs = left(days) if more else look(days)
    if more and not jobs:
        for days in [d for d in LOOK_BACK if d > days]:
            jobs = left(days)
            if jobs:
                print(f"You've seen everything newer, so these go back up to {days} days.")
                break
        else:
            back = "" if days > 90 else f" from the last {days} days"
            print(f"That's every match{back}. For more, try a wider state or add another job in Step 1.")
            return
    session["days"] = days
    total = len(jobs)
    first, jobs = seen.mark(jobs, MOST)
    session["done"].update(once(j) for j in jobs)
    waiting = total - len(jobs)
    new_count = sum(j["new"] for j in jobs)
    if options["only_new"] and not first:
        jobs = [j for j in jobs if j["new"]]
    if jobs:
        print("Comparing the postings...")
    jobs = experience_match.add_matches(jobs, skills, years, options["clearance"], MOST)
    jobs = [personal_search.tidy(j) for j in jobs]
    read, asked_pay = len(jobs), yearly(options["min_pay"])
    if options["min_pay"].strip() and not asked_pay:
        print("Type your lowest pay as a number, like 60000 or 25 an hour. It wasn't used this time.")
    if options["level"] == "Entry level":
        jobs = [j for j in jobs if j["entry"]]
    kinds = form_help.job_types(options["job_type"])
    if kinds:
        if "Full time" in kinds:  # Most full-time jobs don't say so.
            kinds.append("")
        jobs = [j for j in jobs if j["kind"] in kinds]
    if options["no_degree"]:  # Jobs that take experience instead still show.
        jobs = [j for j in jobs if "Bachelor's" not in j["asks"]]
    if asked_pay:
        jobs = [j for j in jobs if j["top_pay"] is None or j["top_pay"] >= asked_pay]
    if read and not jobs:
        print(f"\nI read {read} jobs, but none fit your level, job type, pay, or degree choice. Loosen one of those in More options, or press play on See more jobs.")
        return
    weaker = []
    if personal and options["show"] != "Everything":
        keep = ["Strong"] if options["show"] == "Strong only" else ["Strong", "Possible", "Couldn't read"]
        weaker = [j for j in jobs if j["match"] not in keep]
        jobs = [j for j in jobs if j["match"] in keep]
    if more:  # They're all new to this page, so the label wouldn't help.
        jobs, weaker = ([{**j, "new": False} for j in group] for group in (jobs, weaker))
    for group in (jobs, weaker):
        group.sort(key=lambda j: (ORDER.get(j["match"], 3), not j["new"], -len(j["have"])))
        if order := SORTS.get(options["sort"]):
            group.sort(key=order)
    start = len(session["jobs"]) + 1
    session["jobs"] += jobs + weaker

    names = [title or field for field, title in basics["wanted"]]
    places = [s for s in basics["states"] if s != form_help.ANYWHERE]
    name = e(" + ".join(names) + (f" in {', '.join(places)}" if places else ""))
    kin = [k for k in dict.fromkeys(near.similar(title) for _, title in basics["wanted"] if title) if k] if total < 8 and not more else []
    fed = federal(basics)
    if not total:
        if kin:
            print(f"\nSimilar work: type {' or '.join(kin)} in the first box to see more.")
        print(f"\nNo matches this time. I checked {len(everything):,} open jobs. Try one of these:")
        print("- Use a shorter job title, or pick a field from the list.")
        print("- Look farther away." if basics["home"] else "- Set State to Anywhere in the U.S.")
        older = len(look(60)) if days < 60 else 0
        found_older = f" That finds {older} from the last 60 days." if older else ""
        if days < 90:
            print(f"- Open More options and look further back than {days} days.{found_older}")
        display(HTML(fed))
        print(f"\nLooking for something that should be here? Tell me: {FEEDBACK}")
        return
    if not jobs and not weaker:
        print(f"\nNothing new. You've already seen all {total} matches. Job lists refresh every 30 minutes.")
        return

    notes = []
    if not first and not more:
        notes.append(f"{new_count} new since your last search.")
    if waiting:
        notes.append(f"{waiting} more are waiting. Press play on See more jobs to read them.")
    if asked_pay and any(j["top_pay"] is None for j in jobs + weaker):
        notes.append("Jobs that don't list pay are still shown.")
    if any(j["licenses"] for j in jobs + weaker):
        notes.append("Certifications can be required or just preferred, so check the posting. License rules vary by state.")
    if days == 14 and total < 15 and not more:
        older = len(look(60)) - total
        if older > 0:
            notes.append(f"{older} more were posted in the last 60 days. Press play on See more jobs to see them.")
    if kin:
        notes.append(f"Not many, so try similar work: type {' or '.join(kin)} in the first box.")
    if days > 14:
        notes.append("Some posts are older, so check that the job is still open.")
    if personal:
        key = (
            f"<p>{pill('Strong', COLORS['Strong'])} several of your skills match &nbsp; {pill('Possible', COLORS['Possible'])} "
            f"worth a look &nbsp; {pill('Stretch', COLORS['Stretch'])} asks for more than you listed</p>"
        )
    else:
        key = (
            "<p style='background:#fff3c4;color:#3a2600;padding:12px 16px;border-radius:12px;font-size:16px'><b>Add your resume to see which ones fit you.</b> "
            "Check <b>Use_my_resume</b> at the top of Step 1, then press play again. It isn't saved.</p>"
        )
    count = len(jobs) if jobs else len(weaker)
    kind = "more " if more else ""
    heading = f"{count} {kind}job{'s' if count != 1 else ''} for you" if jobs else f"no close matches, but {count} weaker one{'s' if count != 1 else ''}"
    lower = ""
    if weaker:
        lower = (
            f"<details{'' if jobs else ' open'} style='margin:14px 0'><summary style='cursor:pointer'><b>Show {len(weaker)} weaker "
            f"match{'es' if len(weaker) != 1 else ''}</b></summary>{table(weaker, start + len(jobs), skills, personal)}</details>"
        )
    display(HTML(
        STYLE + f"<h3>{name}: {heading}</h3>{key}<p>{e(' '.join(notes))}</p>"
        + (table(jobs, start, skills, personal) if jobs else "") + lower
        + "<p><b>Want more jobs?</b> Press play on <b>See more jobs</b>, right below this list.</p>"
        + fed + "<p><b>Next:</b> click a job title to read it. If you like one, remember its number and go to Step 2.</p>"
        f"<p><b>How did it do?</b> <a href='{FEEDBACK}' target='_blank' rel='noopener'>Tell me what to fix</a>. It takes 2 minutes.</p>"
        "<p><small>This compares keywords, so it can miss things. Always read the posting yourself.</small></p>"
    ))


LETTERS = {"A": ("#00705f", "Strong fit. Apply with confidence."), "B": ("#0b57d0", "Good fit. A few changes could make it stronger."),
           "C": ("#8a5a00", "Worth a try. Tailor your resume first."), "D": ("#a5324f", "A stretch right now. Look at what's missing before you decide.")}
PARTS = {"must": "What they require", "duty": "What you'd do", "role": "Your past roles", "nice": "Nice to have"}
CAPS = {"clearance": "a clearance I don't see on your resume", "years": "a lot more years than you have", "license": "a license or certification I don't see on your resume"}
WHY = {
    "degree": "Your degree covers this.", "degree_equal": "They accept experience in place of a degree.", "degree_going": "Your degree is still in progress.", "degree_no": "I don't see this degree.", "enrolled": "You're in school for this now.", "enrolled_major": "You're in school, but they name other majors.", "gpa": "Your GPA covers this.", "gpa_no": "They ask for a higher GPA.",
    "clearance": "Your clearance covers this.", "clearance_later": "They may help you get it later.", "clearance_no": "I don't see this clearance.",
    "license": "Your license covers this.", "license_no": "I don't see this license.", "years_unknown": "Your resume doesn't say how many years you have.",
}
PERKS = {"health": "health insurance", "retire": "a retirement plan", "timeoff": "paid time off", "parent": "family leave", "tuition": "help with school costs", "training": "training on the job",
         "bonus": "bonuses", "equity": "a share in the company", "flex": "a flexible schedule", "growth": "room to grow"}
CHECKS = {
    "contact": ("Your email and phone are easy to find.", "I couldn't find both an email and a phone number."),
    "sections": ("It has clear sections.", "Add clear headings, like Experience, Education, and Skills."),
    "numbers": ("You use numbers to show your results.", "Few lines have numbers. How many people, calls, or sales?"),
    "weak": ("Your lines start with strong action words.", "{n} lines start weakly, like \"Responsible for.\" Start with what you did."),
    "long": ("Your lines are a good length.", "{n} lines are very long. Aim for two lines or less."),
    "length": ("The length is about right.", "It has {n} words. Most good resumes have 200 to 1,000."),
    "dates": ("Your jobs have dates.", "Add dates to your jobs."),
}


def and_list(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + (", and " if len(items) > 2 else " and ") + items[-1]


def summary(job, post):
    """Three short lines about the job, built only from what the posting says."""
    lines = [f"{job['company']} is hiring for {job['title'].strip()}."]
    duties = resume_match.short_duties(post["duty"], 2)
    if duties:
        lines.append("You'd spend your time on work like this: " + "; ".join(d if re.match(r"[A-Z]{2}", d) else d[0].lower() + d[1:] for d in duties) + ".")
    good = (["they tell you the pay up front"] if job.get("pay") else []) + [PERKS[k] for k in post["perks"]]
    if good:
        lines.append(f"What's good about it: {and_list(good[:4])}.")
    return lines


def review(found):
    """The grade, then each line of the job next to the line on the resume that answers it."""
    g = found["review"]
    if g["score"] is None:
        return "<p>I couldn't read this posting closely enough to grade it.</p>"
    color, words = LETTERS[g["letter"]]
    out = (f"<p><span style='display:inline-block;background:{color};color:#fff;border-radius:14px;padding:6px 18px;font-size:32px;font-weight:700'>{g['letter']}</span> "
           f"&nbsp;<b>{g['score']} out of 100.</b> {words}</p>")
    if g["cap"]:
        out += f"<p>The grade is held down because they ask for {CAPS[g['cap']]}.</p>"
    out += "<table>" + "".join(
        f"<tr><td>{PARTS[k]}</td><td><div style='width:180px;background:#8884;border-radius:6px'><div style='width:{v}%;background:{color};height:12px;border-radius:6px'></div></div></td><td>{v}%</td></tr>"
        for k, v in g["parts"].items()) + "</table>"
    rows = g["must"] + g["duty"] + g["nice"]
    for status, title, most in (("met", "You have this", 8), ("partly", "You're close", 6), ("missing", "I didn't find this", 8), ("ask", "Be ready to talk about", 5)):
        here = [x for x in rows if x["status"] == status]
        if not here:
            continue
        out += f"<h4>{title} ({len(here)})</h4><ul style='max-width:900px'>"
        for x in here[:most]:
            why = WHY.get(x["why"], "")
            if x["why"] in ("years", "years_no") and found["years"]:
                why = f"You have {found['years']} years. They ask for {x['asked']}." if x.get("asked") else ""
            if x.get("lack") and status != "met":
                why += f" Not on your resume: {', '.join(x['lack'][:6])}."
            out += f"<li>{e(x['text'])}" + (f"<br><small><b>On your resume:</b> {e(x['proof'][:260])}</small>" if x["proof"] else "") + (f"<br><small>{e(why.strip())}</small>" if why and status != "ask" else "") + "</li>"
        out += "</ul>" + (f"<p><small>And {len(here) - most} more.</small></p>" if len(here) > most else "")
    return out


def resume_for_job(number):
    """Step 2."""
    jobs = session["jobs"]
    if not jobs:
        return print("Start with Step 1. When you see a job you like, come back with its number.")
    if not number:
        return print("Type the number next to a job in your results, then press play again.")
    if not 1 <= number <= len(jobs):
        return print(f"Your results go from 1 to {len(jobs)}. Pick one of those numbers.")
    job = jobs[number - 1]
    print(f"Click the button below and pick your resume for: {job['title'].strip()} at {job['company']}")
    found = pick_file(lambda text: resume_help.plan(text, job))
    if not found:
        return None
    if not found["readable"]:
        return print("I couldn't read that posting. Open its link and compare it yourself.")

    def items(lines, empty):
        return "<ul>" + "".join(f"<li>{x}</li>" for x in lines) + "</ul>" if lines else f"<p>{empty}</p>"

    lead = [f"{e(line)}<br><small>Shows: {e(', '.join(hits))}</small>" for line, hits in found["lead_with"]]
    return display(HTML(
        f"<h3>{e(job['title'].strip())} at {e(job['company'])}</h3>"
        + "".join(f"<p>{e(x)}</p>" for x in summary(job, found["post"]))
        + "<h3>How your resume fits</h3>" + review(found)
        + "<h3>Tailor your resume</h3><h4>1. Move these lines closer to the top</h4><p>They're already on your resume and fit this job best.</p>"
        + items(lead, "None of your lines mention the skills I found in this posting.")
        + "<h4>2. Have you done these?</h4><p>These are the gaps I see. If the answer is yes, add a line under the job where you did it: what you did, how many or how often, and what came of it.</p>"
        + items([e(q) + (f"<br><small>Start your line with: <b>{e(s)}</b>...</small>" if s else "") for q, s in found["questions"]], "I don't see any big gaps.")
        + "<h4>Skills they mention that I didn't see</h4><p>Add one to your Skills section only if you really have it.</p>"
        + f"<p>{e(', '.join(found['missing'])) or 'Nothing found.'}</p>"
        + "<h4>3. Your resume in general</h4>"
        + items([("&#10003; " if ok else "&#9888; ") + e(CHECKS[k][not ok].format(n=n)) for k, ok, n in found["check"]], "")
        + "<h4>4. Want help rewriting it?</h4><p>Copy everything in this box into an AI tool you trust, then paste your "
        "resume after it. Take out your phone, email, and address first, because that company's privacy rules apply.</p>"
        f"<textarea readonly rows='12' style='width:100%;max-width:900px'>{e(resume_help.prompt(job, found))}</textarea>"
    ))


def erase(sure):
    if not sure:
        return print("Nothing was erased. To erase your info, check the box and press play.")
    path = session["seen"].path
    if path and os.path.exists(path):
        os.remove(path)
        print("Deleted the saved file in your Drive. Empty your Drive trash to remove it for good.")
    reset()
    print("Your info is cleared from this session.")
    print("To clear the results on this page too, choose Edit, then Clear all outputs.")
    return None
