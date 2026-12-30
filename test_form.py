"""Run with: python3 test_form.py"""
import form_help

JOBS = {
    "Finance and accounting": ("Finance and accounting", ""), "accounting": ("Finance and accounting", ""),
    "hr jobs": ("HR and recruiting", ""), "Marketng": ("Marketing and creative", ""), "IT": ("IT support and networking", ""),
    "acountant": ("", "Accountant"), "recruter": ("", "Recruiter"), "nurse": ("", "nurse"),
    "security analyst jobs": ("", "security analyst"), "account manager": ("", "account manager"),
    "sales manager": ("", "sales manager"), "data engineer": ("", "data engineer"),
    "(soc OR cyber*) AND analy*": ("", "(soc OR cyber*) AND analy*"), "": ("", ""),
}
STATES = {
    "MD": "Maryland", "marylnd": "Maryland", "Baltimore, MD": "Maryland", "baltimore": "Maryland", "NYC": "New York",
    "dc": "Washington, D.C.", "Washington": "Washington", "": form_help.ANYWHERE, "Mars": form_help.ANYWHERE,
}
wrong = [f"{t!r}: {form_help.job(t)[:2]}" for t, want in JOBS.items() if form_help.job(t)[:2] != want]
wrong += [f"{t!r}: {form_help.state(t)[0]}" for t, want in STATES.items() if form_help.state(t)[0] != want]
print(*wrong, f"{len(JOBS) + len(STATES) - len(wrong)} of {len(JOBS) + len(STATES)} form checks passed.", sep="\n")
raise SystemExit(bool(wrong))
