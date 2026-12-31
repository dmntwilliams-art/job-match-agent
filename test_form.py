"""Run with: python3 test_form.py"""
import form_help

JOBS = {
    "Finance and accounting": ("Finance and accounting", ""), "accounting": ("Finance and accounting", ""),
    "hr jobs": ("HR and recruiting", ""), "Marketng": ("Marketing and creative", ""), "IT": ("IT support and networking", ""),
    "acountant": ("", "Accountant"), "recruter": ("", "Recruiter"), "nurse": ("Nursing", ""), "OR tech": ("", "Surgical tech"), "CSFA": ("", "Surgical assistant"), "zookeeper": ("", "zookeeper"),
    "surgical asistant": ("", "Surgical assistant"), "surgery": ("Surgery and operating room", ""),
    "security analyst jobs": ("", "security analyst"), "account manager": ("", "account manager"),
    "sales manager": ("", "sales manager"), "data engineer": ("", "data engineer"),
    "(soc OR cyber*) AND analy*": ("", "(soc OR cyber*) AND analy*"), "": ("", ""),
    "cashier": ("", "Cashier"), "cashier jobs": ("", "Cashier"), "barista": ("", "Barista"), "teach": ("", "teach*"), "surg": ("", "surg*"), "electric": ("", "electric*"), "cook": ("", "Cook"), "chef": ("", "chef"),
}
STATES = {
    "MD": "Maryland", "marylnd": "Maryland", "Baltimore, MD": "Maryland", "baltimore": "Maryland", "NYC": "New York",
    "dc": "Washington, D.C.", "DMV": form_help.DMV, "Annapolis": "Maryland", "Washington": "Washington", "": form_help.ANYWHERE, "Mars": form_help.ANYWHERE,
}
MANY = {
    "nursing, surgical tech": [("Nursing", ""), ("", "Surgical tech")], "accounting and HR": [("Finance and accounting", ""), ("HR and recruiting", "")],
    "Sales and customer success": [("Sales and customer success", "")], "ai, soc, cyber analyst": [("", "ai, soc, cyber analyst")],
    "(soc OR cyber*) AND analy*": [("", "(soc OR cyber*) AND analy*")], "truck driver, welder": [("", "truck driver"), ("", "welder")],
    "surgical tech / sterile processing": [("", "Surgical tech"), ("", "Sterile processing")],
}
PLACES = {
    "MD, VA": ["Maryland", "Virginia"], "MD, VA, DC": ["Maryland", "Virginia", "Washington, D.C."], "Baltimore, MD": ["Maryland"], "Washington, D.C.": ["Washington, D.C."],
    form_help.DMV: [form_help.DMV], "Texas and Florida": ["Texas", "Florida"], form_help.ANYWHERE: [form_help.ANYWHERE], "maryland": ["Maryland"], "MD, Mars, VA": ["Maryland", "Virginia"],
}
BOXES = {
    ("Maryland", "Virginia", ""): ["Maryland", "Virginia"], (form_help.ANYWHERE, "Texas", ""): ["Texas"], (form_help.ANYWHERE, "", ""): [form_help.ANYWHERE],
    ("MD, VA", "NJ", "maryland"): ["Maryland", "Virginia", "New Jersey"], ("Maryland", "Mars", ""): ["Maryland"],
}
TYPES = {"Any type": [], "Part time or as needed": ["Part time", "As needed (PRN)"], "part time, prn": ["Part time", "As needed (PRN)"], "Full time": ["Full time"]}
RIGHT = [
    ("Surgical tech", "Surgical Technologist II", True), ("Surgical tech", "Account Executive - CST", False), ("Surgical tech", "OR Tech - Days", True),
    ("Operating room nurse", "OR RN - PRN", True), ("Operating room nurse", "LPN or RN - Home Care", False), ("Operating room nurse", "Staff Nurse - Operating Room", True),
    ("Operating room nurse", "Registered Nurse (RN) or LPN", False), ("Sterile processing", "Survey Instrument Technician", False), ("Accountant", "Anything", True),
]
wrong = [f"{j}: {t}" for j, t, want in RIGHT if form_help.right_job(j, t) != want]
wrong += [f"{t!r}: {form_help.jobs(t)[0]}" for t, want in MANY.items() if form_help.jobs(t)[0] != want]
wrong += [f"{t!r}: {form_help.states(t)[0]}" for t, want in PLACES.items() if form_help.states(t)[0] != want]
wrong += [f"{t}: {form_help.all_states(*t)[0]}" for t, want in BOXES.items() if form_help.all_states(*t)[0] != want]
wrong += [f"{t!r}: {form_help.job_types(t)}" for t, want in TYPES.items() if form_help.job_types(t) != want]
wrong += [f"{t!r}: {form_help.job(t)[:2]}" for t, want in JOBS.items() if form_help.job(t)[:2] != want]
wrong += [f"{t!r}: {form_help.state(t)[0]}" for t, want in STATES.items() if form_help.state(t)[0] != want]
total = sum(map(len, (JOBS, STATES, MANY, PLACES, TYPES, RIGHT, BOXES)))
print(*wrong, f"{total - len(wrong)} of {total} form checks passed.", sep="\n")
raise SystemExit(bool(wrong))
