![Job Match Agent. Recent jobs, filtered by your rules. 49,590 open jobs, 1,120 matches.](assets/banner.png)

# Job Match Agent

Job searching means checking dozens of career pages and reading old posts that don't fit. This does the first pass for you. It reads public employer job feeds, drops what breaks your rules, and helps you rank the rest.

**It never applies without you, and it never works around a human check.**

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dmntwilliams-art/job-match-agent/blob/main/try_it.ipynb)

**New to this? It takes three clicks:**

1. Click the button above and sign in with a free Google account.
2. In **Step 1**, start typing a job, like "accounting" or "help desk," or pick one from the list. Check **Use_my_resume** if you want to see how well each job fits you.
3. Press the play button (the circle with a triangle). Your jobs show up in a minute or two.

Found one you like? **Step 2** shows how to point your resume at it. It uses only what's already there and never makes up experience.

Want more control? **More options** covers entry-level jobs, part-time or contract work, lowest pay, skills, years, clearance, posting age, and showing only new jobs. Job titles also take [searches like `(soc OR cyber*) AND analy*`](docs/search-tips.md).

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
| Sales and customer success (new) | 379 |
| Software engineering | 216 |
| Marketing and creative (new) | 145 |
| Cybersecurity | 91 |
| Data and AI | 83 |
| Finance and accounting (new) | 73 |
| HR and recruiting (new) | 73 |
| Cloud and DevOps | 37 |
| IT support and networking | 37 |
| Penetration testing | 9 |
| Architecture | 8 |

From a December 30, 2026 test of 480 employers with 49,590 open jobs. Counts are U.S. or remote jobs posted in the last 14 days. That's 1,120 different jobs, and some match more than one field. A job posted in several cities counts once. The list keeps growing, and the browser demo always uses the latest one. [See the settings](fields/README.md), or [other places to look](docs/job-boards.md).

## Who it helps right now

**Good fit:** people in the U.S. looking for work in IT, cybersecurity, sales, marketing, finance, or HR who want recent posts only and want the final say on every application.

The four new fields haven't been tried by people who work in them yet. Many of these employers are tech companies, so an accountant will see tech company jobs more than local firms. If something looks off, [tell me](docs/feedback.md).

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

[Leave feedback](https://docs.google.com/forms/d/e/1FAIpQLSeFFBZt1nO-HQwFl66_zD0kvqlvZYxXIxfKTR_TGpNF0l0DTA/viewform). It takes 2 minutes, and you don't need an account. Tell me what was confusing, what was wrong, and what you'd change.

## Follow the project

- [Roadmap](ROADMAP.md): what's built and what's next
- [Project log](PROJECT_LOG.md): decisions, mistakes, and lessons
- [Run log](RUN_LOG.md): results of each run

## How it was built

I set the goal, the job criteria, and the project direction. Claude, Anthropic's AI model, proposed the workflow and wrote the code and first draft of these docs.
