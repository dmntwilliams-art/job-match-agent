![Job Match Agent. Recent jobs, filtered by your rules. 25,480 open jobs, 320 matches.](assets/banner.png)

# Job Match Agent

Job searching means checking dozens of career pages and reading old posts that don't fit. This does the first pass for you. It reads public employer job feeds, drops what breaks your rules, and helps you rank the rest.

**It never applies without you, and it never works around a human check.**

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dmntwilliams-art/job-match-agent/blob/main/try_it.ipynb)

Click the button and press play. The first search takes a minute or two. There's nothing to install. You need a free Google account.

- **Search your way:** pick a field or type job titles, then narrow by state, remote, level, and age. Boolean searches like `(soc OR cyber*) AND analy* NOT manager` work.
- **See if it fits you:** add your skills, years, and clearance, or upload your resume. It's optional, and it stays in your own Google session. Each job shows as Strong, Possible, or Stretch, with what they ask for next to what you have.
- **Point your resume at one job:** see which of your own lines to move up and what the job asks for that you don't show. It never makes up experience.
- **Spot what's new:** every search marks the jobs you haven't seen.

**Your information isn't collected.** There's no server, account, or database behind this, so your details never come to me or to employers. [How that works, and what I can't control](docs/privacy.md).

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
| Tailor resumes and apply | Planned |

[Scoring, safeguards, and known limits](docs/how-it-works.md)

## Pick your field

| Field | Recent jobs found |
|---|---|
| Software engineering | 158 |
| Cybersecurity | 66 |
| Data and AI | 49 |
| IT support and networking | 28 |
| Cloud and DevOps | 24 |
| Architecture | 6 |
| Penetration testing | 4 |

From a December 29, 2026 test of 153 company feeds with 25,480 open jobs. Counts are U.S. or remote jobs posted in the last 14 days. That's 320 different jobs, and some match more than one field. The browser demo uses a shorter company list, so it finds fewer. [See the settings](fields/README.md).

## Who it helps right now

**Good fit:** people looking for IT, cybersecurity, AI governance, or trust and safety work in the U.S. who want recent posts only and want the final say on every application.

**Not a good fit yet:**

- Fields where most employers don't use Greenhouse, Lever, Ashby, Workable, or SmartRecruiters
- Jobs that depend on a state license, shift, or commute distance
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

[Leave feedback](docs/feedback.md). Tell me what was wrong, what was missing, and what you'd change.

## Follow the project

- [Roadmap](ROADMAP.md): what's built and what's next
- [Project log](PROJECT_LOG.md): decisions, mistakes, and lessons
- [Run log](RUN_LOG.md): results of each run

## How it was built

I set the goal, the job criteria, and the project direction. Claude, Anthropic's AI model, proposed the workflow and wrote the code and first draft of these docs.
