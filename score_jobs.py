"""Filter and rank job postings against a rubric.

Usage: python3 score_jobs.py <jobs.csv> <rubric.json> [YYYY-MM-DD]

A person or an AI assistant reads each posting and fills in the ratings (0-5).
This script applies the hard rules, does the math, and sorts jobs into lanes:

  AUTO   site permits automation, no human check, answers ready, high score
  READY  application is prepared, a person submits it
  SKIP   site asks for human verification, so the agent moves on

It plans applications. It does not submit them.
"""
import csv
import json
import sys
from datetime import date

CLEARANCE_ORDER = ["none", "secret", "top secret", "ts/sci"]


def failed_rules(job, rules, today):
    """Return every hard rule this job breaks. An empty list means it passes."""
    reasons = []
    needed = CLEARANCE_ORDER.index(job["clearance_required"].lower())
    held = CLEARANCE_ORDER.index(rules["clearance_held"].lower())
    if needed > held:
        reasons.append(f"needs an active {job['clearance_required']} clearance")
    if job["engineering_role"].lower() == "yes" and not rules["allow_engineering"]:
        reasons.append("engineering role")
    if job["location_ok"].lower() != "yes":
        reasons.append("outside location rules")
    # An unknown posting date fails, because it can't be shown to be recent.
    if not job["posted"]:
        reasons.append("no posting date")
    elif (today - date.fromisoformat(job["posted"])).days > rules["max_age_days"]:
        reasons.append(f"posted more than {rules['max_age_days']} days ago")
    # Unknown pay passes, so a missing number never hides a good job.
    if job["pay_max"] and float(job["pay_max"]) < rules["minimum_pay"]:
        reasons.append("top of pay range is below the minimum")
    return reasons


def freshness(posted, today):
    """Newer postings score higher. Old ones were already dropped by the hard rules."""
    age = (today - date.fromisoformat(posted)).days
    if age <= 3:
        return 5
    if age <= 7:
        return 4
    return 3


def score(job, weights, today):
    ratings = {
        "role_fit": int(job["role_fit"]),
        "skills_match": int(job["skills_match"]),
        "requirements_met": int(job["requirements_met"]),
        "freshness": freshness(job["posted"], today),
    }
    for name, value in ratings.items():
        if not 0 <= value <= 5:
            raise ValueError(f"{job['title']}: {name} must be 0-5, got {value}")
    return round(sum(ratings[k] / 5 * weights[k] for k in weights))


def lane(job, points, auto_minimum):
    """Pick a lane. Anything unknown falls to READY, never to AUTO."""
    if job["human_check"].lower() == "yes":
        return "SKIP"
    if (
        job["automation_allowed"].lower() == "yes"
        and job["human_check"].lower() == "no"
        and job["answers_ready"].lower() == "yes"
        and points >= auto_minimum
    ):
        return "AUTO"
    return "READY"


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        jobs = list(csv.DictReader(f))
    with open(sys.argv[2], encoding="utf-8") as f:
        rubric = json.load(f)
    today = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else date.today()
    if sum(rubric["weights"].values()) != 100:
        sys.exit("Rubric weights must add up to 100.")

    kept, dropped = [], []
    for job in jobs:
        reasons = failed_rules(job, rubric["rules"], today)
        if reasons:
            dropped.append((job, reasons))
        else:
            kept.append((score(job, rubric["weights"], today), job))
    kept.sort(key=lambda pair: pair[0], reverse=True)

    for name in ("AUTO", "READY", "SKIP"):
        print(name)
        for points, job in kept:
            if lane(job, points, rubric["auto_minimum_score"]) == name:
                print(f"{points:>3}  {job['title']} | {job['company']} | {job['notes']}")
        print()
    print("DROPPED")
    for job, reasons in dropped:
        print(f"  -  {job['title']} | {job['company']} | {'; '.join(reasons)}")


if __name__ == "__main__":
    main()
