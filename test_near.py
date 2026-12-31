"""Run with: python3 test_near.py"""
import near

PLACES = {"20715": ("Bowie", "MD"), "Bowie, MD": ("Bowie", "MD"), "bowie maryland": ("Bowie", "MD"), "NYC": ("New York", "NY"), "Baltimore": ("Baltimore", "MD"), "washington, dc": ("Washington", "DC"), "Nowhereville": None, "": None, "99999": None}
bowie = near.find("20715")
NEAR = [  # (posting's location, fewest miles, most miles). None means it doesn't name a city.
    ("Bowie, MD", 0, 4), ("Washington, DC", 10, 22), ("Washington, D.C.; Remote", 10, 22), ("Baltimore, Maryland, United States", 12, 32), ("Denver, CO; Annapolis, MD", 8, 20),
    ("823 Main Street, Nashville, TN", 400, 700), ("Miami, Florida, United States", 800, 1000), ("Remote", None, None), ("", None, None), ("Remote - US", None, None),
]
KIN = {"cashier": "Retail and stores", "line cook": "Food service", "RN": "Nursing", "soc analyst": "Cybersecurity", "zookeeper": ""}
wrong = [f"{t!r}: {near.find(t)}" for t, want in PLACES.items() if (near.find(t) or ())[:2] != (want or ())]
for place, low, high in NEAR:
    got = near.closest({"location": place}, bowie)
    if (got is None) != (low is None) or (got is not None and not low <= got <= high):
        wrong.append(f"{place!r}: {got}")
wrong += [f"{t!r}: {near.similar(t)}" for t, want in KIN.items() if near.similar(t) != want]
total = len(PLACES) + len(NEAR) + len(KIN)
print(*wrong, f"{total - len(wrong)} of {total} place checks passed.", sep="\n")
raise SystemExit(bool(wrong))
