"""Check the resume review on made-up resumes and jobs. No internet needed."""
import find_jobs
import resume_ask
import resume_match as rm

NURSE = """Jordan Lee
jordan@example.com | 410-555-0100
SUMMARY
Registered Nurse with 6 years of experience in emergency care.
EXPERIENCE
Registered Nurse, City Hospital, 2019 - 2025
\u2022 Triaged and treated 30 patients a shift in a busy emergency department
\u2022 Gave medications and charted care in Epic
\u2022 Trained 8 new nurses on trauma protocols
EDUCATION
Bachelor of Science in Nursing, State University, 2018
Active Maryland RN license, BLS, ACLS"""
ER = """<h3>What you will do</h3><ul><li>Triage and treat patients in the emergency department</li><li>Give medications and chart care in Epic</li></ul>
<h3>Requirements</h3><ul><li>Active RN license in Maryland</li><li>3+ years of emergency nursing experience</li><li>BLS certification</li><li>Bachelor's degree in nursing</li></ul>"""
CODE = """<h3>What you will do</h3><ul><li>Build payment services in Go and Kubernetes</li></ul>
<h3>Requirements</h3><ul><li>8+ years of software engineering experience</li><li>Strong Go, Kubernetes, and PostgreSQL</li><li>Bachelor's degree in computer science</li></ul>"""
CLEARED = """<h3>Requirements</h3><ul><li>Active Top Secret clearance</li><li>Triage patients in the emergency department</li></ul>"""
ASK = {
    "Analyze endpoint telemetry and security logs to identify suspicious activity.": "Have you analyzed endpoint telemetry and security logs to identify suspicious activity?",
    "5+ years of experience managing a team of sales reps": "Have you managed a team of sales reps?",
    "Ability to operate a forklift and pallet jack": "Have you operated a forklift and pallet jack?",
    "Strong knowledge of QuickBooks and payroll systems": "Have you worked with QuickBooks and payroll systems?",
    "This is a non-exhaustive list; other profiles may also be great fits.": "", "Excellent written and verbal communication skills": "",
}
FLUFF = """<h3>Requirements</h3><ul><li>No single profile defines our ideal candidate. Here are some examples:</li><li>3+ years of retail experience</li><li>This is a non-exhaustive list; other profiles may also be great fits.</li><li>Comfortable using a point of sale system</li></ul>"""
me = rm.read_resume(NURSE)
good, bad, held = (rm.grade(rm.read_posting(x), me, t) for x, t in ((ER, "Emergency Room Registered Nurse"), (CODE, "Senior Software Engineer"), (CLEARED, "Nurse")))
quoted = [x["proof"] for x in good["must"] + good["duty"] if x["proof"]]
flat = " ".join(NURSE.split())
place = find_jobs.load_search("fields/it.json" if __import__("os").path.exists("fields/it.json") else "fields/nursing.json")
place = {**place, "title_include": [""], "title_exclude": []}
job = lambda where, pay="": find_jobs.matches({"title": "Analyst", "location": where, "pay": pay}, place)
student = rm.read_resume("Maya Brooks\nEDUCATION\nBachelor of Science in Marketing, State University, Expected May 2028\nGPA: 3.6\nSKILLS\nCanva, Excel, writing")
checks = {
    "a matching nurse gets an A": good["letter"] == "A",
    "a nurse gets a D for a software job": bad["letter"] == "D",
    "a missing clearance holds the grade down": held["score"] <= 49 and held["cap"] == "clearance",
    "a student counts as in school": rm.judge("Must be enrolled in a bachelor's degree program in marketing or business", student)["status"] == "met",
    "the wrong major isn't a full match": rm.judge("Currently pursuing a bachelor's degree in computer science", student)["status"] == "partly",
    "a GPA is compared": [rm.judge(f"GPA of {x} or above", student)["status"] for x in ("3.0", "3.8")] == ["met", "missing"],
    "it quotes the resume": len(quoted) >= 3,
    "every quote is really on the resume": all(" ".join(q.split()) in flat for q in quoted),
    "years come from the resume": me["years"] == 6,
    "requirements become plain questions": [(resume_ask.ask(x) or ("",))[0] for x in ASK] == list(ASK.values()),
    "lines that aren't requirements are dropped": rm.read_posting(FLUFF)["must"] == ["3+ years of retail experience", "Comfortable using a point of sale system"],
    "jobs abroad stay out": not any(map(job, ("Vilnius; Kaunas; Remote", "Espoo; Remote", "London; Mexico City; Buenos Aires; S\u00e3o Paulo", "Pune; Remote", "MYS - Kuala Lumpur; Remote", "Kyiv; Remote"))),
    "pay in euros stays out": not job("Remote", "\u20ac3K \u2013 \u20ac5K per month"),
    "U.S. jobs stay in": all(map(job, ("Remote", "Remote - US", "SF Office; Remote", "Baltimore, MD", "United States or Canada (Remote)", "Anywhere; Remote", "Remote (East Coast, USA)", "Bowie, Maryland"))),
}
broken = [k for k, ok in checks.items() if not ok]
print(*[f"BROKEN: {b}" for b in broken], f"{len(checks) - len(broken)} of {len(checks)} review checks passed.", sep="\n")
if broken: print(good["score"], bad["score"], held["score"], me["years"], [(w, job(w)) for w in ("SF Office; Remote", "Anywhere; Remote", "Remote (East Coast, USA)")])
raise SystemExit(bool(broken))
