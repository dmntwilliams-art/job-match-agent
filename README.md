# Job Match Agent

An AI-assisted workflow that finds job postings, filters them against hard rules, ranks what's left, and sorts each job by how it can be applied to.

**Goal:** Automate as much of the job search as site rules allow. If a site asks for human verification, the agent moves on.

**Status:** Steps 1 to 3 have had a first test run. Step 4 works on sample data. Step 7 has a private tracker. A weekday run of steps 1 to 4 is scheduled, with its first run due December 30, 2026. Steps 5 and 6 are planned. Nothing here submits applications yet.

## Try it in your browser

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dmntwilliams-art/job-match-agent/blob/main/try_it.ipynb)

Click the button, pick an IT field, and press play. You'll get a list of recent U.S. jobs in a minute or two. There's nothing to install, and it doesn't ask for your resume. You need a free Google account to run it.

## Who this helps right now

**Best fit:** people looking for cybersecurity, AI governance, AI safety, trust and safety, or governance, risk, and compliance (GRC) work in the U.S. The sample settings are written for these roles, with a focus on remote jobs and the Washington, D.C. and Maryland area.

It's most useful if you:

- Check a lot of employer career pages and want one ranked list
- Need to rule out jobs by clearance level, location, pay, or posting age
- Want recent postings only, nothing older than 14 days
- Want to decide for yourself what gets submitted

**Can work with new settings:** other roles at companies that post jobs through Greenhouse, Lever, Ashby, Workable, or SmartRecruiters, such as operations, finance, marketing, or customer support. Change the job titles and locations in `search.example.json` and the rules in `rubric.example.json`. I haven't tested these fields yet.

**New, early version:** ready-made settings for seven IT fields: cybersecurity, penetration testing, software engineering, cloud and DevOps, architecture, data and AI, and IT support and networking. [Pick your field here](fields/README.md). Penetration testing and architecture still find few recent jobs.

**Not a good fit yet:**

- Fields where most employers use other hiring systems. The feed reader only covers the five above.
- Jobs that depend on a state license, shift, or commute distance. There are no rules for those.
- Anyone who wants a ready-made app. The browser demo finds jobs. Going further means running Python commands and editing text files, and each job has to be rated by you or an AI tool before it can be ranked.
- Anyone who wants applications sent for them. Nothing here submits applications.

## Why it doesn't auto-apply everywhere

I first wanted an agent that applied to jobs for me on every platform. LinkedIn's User Agreement prohibits unauthorized bots, and an account can be restricted for using them. Blind auto-apply also sends applications nobody checked.

So I changed the design. Every job gets one of three lanes:

- **AUTO:** The site permits automation, there's no human check, the answers are ready, and the score is high enough.
- **READY:** The application is prepared and I submit it.
- **SKIP:** The site asks for human verification. The agent doesn't try to solve it or retry. It logs the job and moves on.

If the site's rules are unknown, the job goes to READY, never AUTO. [APPLY_RULES.md](APPLY_RULES.md) lists what I've checked so far.

## How it works

| Step | What happens | Who does it | Status |
|---|---|---|---|
| 1. Find | Read public employer job feeds, plus job board searches | Script and AI | Tested |
| 2. Filter | Drop jobs that break a hard rule | Script | Tested |
| 3. Score | Rate each posting, then rank by weighted score | AI rates, script does the math | Tested |
| 4. Sort | Assign AUTO, READY, or SKIP | Script | Tested on sample data |
| 5. Tailor | Draft a resume version from real experience only | AI drafts, person edits | Planned |
| 6. Apply | AUTO jobs go out under rules I approved. I submit READY jobs | Agent and person | Planned |
| 7. Track | Log each job's score, lane, and status in a private sheet | AI and person | Set up |

## Safeguards

- **Human control:** I approve the rules and the standard answers before anything can go out automatically.
- **No verification workarounds:** A human check ends the attempt.
- **Platform rules:** No bots, scraping, or workarounds on sites that prohibit them.
- **No invented experience:** Resume drafts can only use facts the person supplied.
- **Visible reasons:** Every dropped job is listed with the rule it broke.
- **Privacy:** Resumes, pay requirements, and real job lists stay in a `private/` folder that Git ignores.

## Scoring

| Factor | Weight |
|---|---|
| Role fit | 40 |
| Skills match | 30 |
| Requirements met | 20 |
| Freshness of posting | 10 |

Hard rules run first: posting age, clearance, engineering roles, location, and minimum pay. Jobs posted more than 14 days ago are dropped, and so are jobs with no posting date. If pay isn't listed, the job stays in. A job needs a score of at least 80 to reach AUTO.

## Run it on your own computer

Needs Python 3 and nothing else.

Read live jobs from a few public employer feeds (Greenhouse, Lever, Ashby, Workable, and SmartRecruiters):

```
python3 find_jobs.py companies.example.csv search.example.json found.csv
```

Looking for a specific IT field? Use one of the ready-made files:

```
python3 find_jobs.py companies.it.example.csv fields/software-engineering.json found.csv
```

Then rate the jobs and rank them. This example uses made-up jobs:

```
python3 score_jobs.py jobs.example.csv rubric.example.json 2026-12-29
```

## Known limits

- The feed reader matches on title and location only. Someone still has to read each posting.
- The 0-5 ratings are judgment calls made by an AI reading the posting. They can be wrong.
- Listing sites can show jobs that have already closed. Check the employer's page before applying.
- A high score measures fit on paper. It doesn't predict an interview.

## Progress

- [PROJECT_LOG.md](PROJECT_LOG.md): decisions, changes, and lessons
- [ROADMAP.md](ROADMAP.md): what's built and what's next
- [RUN_LOG.md](RUN_LOG.md): results of each run, as counts

## How it was built

I set the goal, the job criteria, and the project direction. Claude, Anthropic's AI model, proposed the workflow and wrote the code and first draft of these docs. See [PROJECT_LOG.md](PROJECT_LOG.md) for decisions and results.
