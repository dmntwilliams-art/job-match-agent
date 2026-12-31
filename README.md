![Job Match Agent. Recent jobs, filtered by your rules. 87,950 open jobs, 4,075 matches.](assets/banner.png)

# Job Match Agent

Job searching means checking dozens of career pages and reading old posts that don't fit. This does the first pass for you. It reads public employer job feeds, drops what breaks your rules, and helps you rank the rest.

**It never applies without you, and it never works around a human check.**

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dmntwilliams-art/job-match-agent/blob/main/try_it.ipynb)

**New to this? It takes three clicks:**

1. Click the button above and sign in with a free Google account.
2. In **Step 1**, check **Use_my_resume** at the top if you want to see how well each job fits you. Then start typing a job, like "accounting" or "help desk," or pick one from the list. You can add more than one job and more than one state, or search near a city or ZIP code.
3. Press the play button (the circle with a triangle). Your jobs show up in a minute or two.

Found one you like? **Step 2** sums up the job, then grades your resume against it from A to D. You see what they ask for next to the line on your resume that answers it, what's missing, and which lines to move up. It uses only what's already there and never makes up experience.

Want more control? **More options** covers sorting, jobs with no degree, entry-level jobs, part-time or contract work, lowest pay, skills, years, clearance, posting age, and showing only new jobs. Job titles also take [searches like `(soc OR cyber*) AND analy*`](docs/search-tips.md).

**Your information isn't collected.** There's no server, account, or database behind this, so your details never come to me or to employers. [How that works, and what I can't control](docs/privacy.md).

**Federal jobs are included.** Public postings come from [USAJOBS](https://www.usajobs.gov), the government's own job site, once a day. Your search is never sent there. This project isn't run or endorsed by the government. Read the official announcement, and apply there.

**Not sure about the link?** [Check it yourself](docs/verify.md) with VirusTotal, urlscan.io, or Google Safe Browsing, and see exactly what the code does.

## How it works

```mermaid
flowchart LR
  A[Find<br>public job feeds] --> B[Filter<br>your hard rules]
  B --> C[Score<br>fit out of 100]
  C --> D{Sort}
  D --> E[AUTO<br>site allows it]
  D --> F[READY<br>you submit]
  D --> G[SKIP<br>human check]
```

If a site's rules are unknown, the job goes to READY, never AUTO. No site has been confirmed for AUTO yet, so today a person submits every application.

| Step | Status |
|---|---|
| Find, filter, and score | Tested on live jobs |
| Sort | Tested on sample data |
| Track | Set up in a private sheet |
| Grade a resume against a job, line by line | Tested on made-up resumes and live postings |
| Tailor a resume | Shows what to move up and what's missing. The person edits |
| Apply | Planned |

[Scoring, safeguards, and known limits](docs/how-it-works.md)

## Pick your field

**Technology**

| Field | Recent jobs found |
|---|---|
| Software engineering | 422 |
| Solutions and sales engineering | 280 |
| Data and AI | 175 |
| Cybersecurity | 166 |
| IT support and networking | 118 |
| Cloud and DevOps | 76 |
| Architecture | 23 |
| Penetration testing | 12 |

**Business**

| Field | Recent jobs found |
|---|---|
| Sales and customer success | 886 |
| Marketing and creative | 431 |
| Operations and supply chain | 370 |
| HR and recruiting | 275 |
| Finance and accounting | 253 |
| Project and program management | 208 |
| Product management | 131 |
| Office and admin | 119 |
| Real estate and property | 31 |

**Law and policy**

| Field | Recent jobs found |
|---|---|
| Legal | 106 |
| Compliance and policy | 85 |

**Engineering and design**

| Field | Recent jobs found |
|---|---|
| Engineering | 446 |
| Design | 84 |

**Health and care**

| Field | Recent jobs found |
|---|---|
| Nursing | 461 |
| Therapy and behavioral health | 433 |
| Doctors and other providers | 293 |
| Medical assisting and patient care | 285 |
| Social services and home care | 207 |
| Science and labs | 87 |
| Medical office and billing | 83 |
| Surgery and operating room | 25 |

**Hands-on work**

| Field | Recent jobs found |
|---|---|
| Warehouse and driving | 1,015 |
| Trades and maintenance | 244 |
| Auto repair and detailing | 171 |
| Manufacturing and production | 165 |
| Construction | 88 |

**Stores, food, and service**

| Field | Recent jobs found |
|---|---|
| Customer service | 904 |
| Food service | 312 |
| Teaching and child care | 275 |
| Retail and stores | 238 |
| Hospitality and events | 162 |
| Cleaning and security | 95 |
| Babysitting and pet care | 23 |
| Government and public service | New |
| Management and leadership | New |

**Just starting out**

| Field | Recent jobs found |
|---|---|
| Internships | 138 |

From a December 30, 2026 test of 1,072 employers with 101,636 open jobs. Counts are U.S. or remote jobs posted in the last 14 days. That's 9,248 different jobs, and some match more than one field. The list keeps growing, and the browser demo always uses the latest one. [See the settings](fields/README.md), or [other places to look](docs/job-boards.md).

## Who it helps right now

**Good fit:** people in the U.S. looking for work in technology, business, health care, engineering, law, or everyday jobs like food service, retail, trades, and child care who want recent posts only and want the final say on every application.

**Health care jobs show more detail:** certifications like CST, CSFA, or BLS, as-needed (PRN) work, and shifts when the posting says so.

**What to know first**

- Many big hospitals use hiring systems this can't read, so surgery is still thin. [Where else to look](docs/job-boards.md).
- Most business employers here are tech companies, so an accountant will see those more than local firms.
- The business and health fields haven't been tried by people who work in them yet. If something looks off, [tell me](docs/feedback.md).

**Not a good fit yet:**

- Fields where most employers don't use Greenhouse, Lever, Ashby, Workable, or SmartRecruiters
- Checking that you hold the right state license, or how far the commute is
- Anyone who wants applications sent for them

## Why it doesn't auto-apply everywhere

I first wanted an agent that applied to jobs for me on every platform. LinkedIn's User Agreement prohibits unauthorized bots, and an account can be restricted for using them. Blind auto-apply also sends applications nobody checked. So I built it around site rules and human approval. [See what I've checked](APPLY_RULES.md).

<details>
<summary><b>Run it on your own computer</b></summary>

<br>

Needs Python 3 and nothing else. Find jobs in one field:

```
python3 find_jobs.py companies.it.example.csv fields/software-engineering.json found.csv
```

Rank jobs after rating them. This example uses made-up jobs:

```
python3 score_jobs.py jobs.example.csv rubric.example.json 2026-12-29
```

</details>

## Tested it?

[Leave feedback](https://docs.google.com/forms/d/e/1FAIpQLSeFFBZt1nO-HQwFl66_zD0kvqlvZYxXIxfKTR_TGpNF0l0DTA/viewform). It takes 2 minutes, and you don't need an account. Tell me what was confusing, what was wrong, and what you'd change.

## Follow the project

- [Roadmap](ROADMAP.md): what's built and what's next
- [Project log](PROJECT_LOG.md): decisions, mistakes, and lessons
- [Run log](RUN_LOG.md): results of each run
- [Daily runs](docs/daily-runs.md): what happens every weekday morning

## How it was built

I set the goal, the job criteria, and the project direction. Claude, Anthropic's AI model, proposed the workflow and wrote the code and first draft of these docs.

## Ownership

Copyright © 2026 Diamante Williams ([dmntwilliams-art](https://github.com/dmntwilliams-art)). All rights reserved. You're welcome to read it and use the demo. Ask before reusing the code. Outside data keeps its own license, credited in the [project log](PROJECT_LOG.md).
