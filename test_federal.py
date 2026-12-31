"""Run with: python3 test_federal.py"""
import federal


def item(**change):
    d = {
        "PositionTitle": "Nurse (Operating Room)", "OrganizationName": "Military Treatment Facilities under DHA", "PositionLocationDisplay": "Bethesda, Maryland",
        "PositionLocation": [{"CityName": "Bethesda, Maryland", "CountryCode": "United States", "Latitude": 38.99, "Longitude": -77.09}], "PositionSchedule": [{"Code": "1", "Name": "Full-time"}],
        "PositionRemuneration": [{"MinimumRange": "109816.0", "MaximumRange": "142765.0", "RateIntervalCode": "PA"}], "QualificationSummary": "You need a nursing license.",
        "PublicationStartDate": "2026-12-03T00:00:00.0000", "ApplicationCloseDate": "2027-01-29T23:59:59.9970", "UserArea": {"Details": {"MajorDuties": ["<p>Assist in surgery.</p>"], "SecurityClearance": "Secret"}},
    }
    return {"MatchedObjectId": "894669800", "MatchedObjectDescriptor": {**d, **change}}


nurse = federal.read(item())
CHECKS = {
    "place": nurse["location"] == "Bethesda, Maryland", "pay": nurse["pay"] == "109816.0-142765.0 per year", "dates": (nurse["posted"], nurse["closes"]) == ("2026-12-03", "2027-01-29"),
    "link": nurse["url"] == "https://www.usajobs.gov/job/894669800", "map spot": nurse["at"] == [["Bethesda", "Maryland", 38.99, -77.09]], "tags removed": "<p>" not in nurse["text"] and "Assist in surgery." in nurse["text"], "clearance": "Secret clearance required" in nurse["text"],
    "DC": federal.read(item(PositionLocation=[{"CityName": "Washington, District of Columbia", "CountryCode": "United States"}]))["location"] == "Washington, DC",
    "remote": federal.read(item(PositionLocationDisplay="Anywhere in the U.S. (remote job)"))["location"] == "Remote",
    "overseas": federal.read(item(PositionLocation=[{"CityName": "Tokyo, Japan", "CountryCode": "Japan"}])) is None,
    "a dollar a year": federal.read(item(PositionRemuneration=[{"MinimumRange": "1", "MaximumRange": "1", "RateIntervalCode": "PA"}]))["pay"] == "",
}
wrong = [k for k, ok in CHECKS.items() if not ok]
print(*wrong, f"{len(CHECKS) - len(wrong)} of {len(CHECKS)} federal checks passed.", sep="\n")
raise SystemExit(bool(wrong))
