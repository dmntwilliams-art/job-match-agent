"""Run with: python3 test_pay.py"""
import pay

CASES = {
    "US Salary Range $88,000 — $117,000 USD": "$88,000 to $117,000 a year",
    "The base salary range is $133,200.00 to $159,840.00.": "$133,200 to $159,840 a year",
    "Base Pay Range $29.98 — $47.98 USD": "$29.98 to $47.98 an hour",
    "The US base pay for this position is $21.64 per hour. ": "$21.64 an hour",
    "Salary: $195,000 Competitive Equity Package": "$195,000 a year",
    "$60K – $67.5K • Offers Equity": "$60,000 to $67,500 a year",
    "salary range $175,000 - 200k": "$175,000 to $200,000 a year",
    "$120-150K": "$120,000 to $150,000 a year",
    "OTE for this role is $180,800 - $226,000 USD": "$180,800 to $226,000 a year with commission",
    "CA $185,000 — $195,500 USD WA $177,000 — $187,000 USD": "$177,000 to $195,500 a year",
    "Compensation $127,000 — $152,500 CAD": None,
    "We raised $350 million at a $4 billion valuation": None,
    "a $100 monthly wellbeing stipend": None,
    "manage a budget of $50,000 to $100,000": None,
    "match up to a $50,000 maximum": None,
}
wrong = 0
for text, expected in CASES.items():
    found = pay.find(text)
    got = pay.words(found) if found else None
    if got != expected:
        wrong += 1
        print(f"WRONG: {text}\n  expected {expected}, got {got}")
print(f"{len(CASES) - wrong} of {len(CASES)} pay checks passed.")
raise SystemExit(bool(wrong))
