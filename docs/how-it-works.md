# How it works

## Steps

| Step | What happens | Who does it | Status |
|---|---|---|---|
| 1. Find | Read public employer job feeds, plus job board searches | Script and AI | Tested |
| 2. Filter | Drop jobs that break a hard rule | Script | Tested |
| 3. Score | Rate each posting, then rank by weighted score | AI rates, script does the math | Tested |
| 4. Sort | Assign AUTO, READY, or SKIP | Script | Tested on sample data |
| 5. Review | Grade the resume against the posting and quote the proof | Script | Tested |
| 5b. Tailor | Show which lines to move up and what's missing | Script suggests, person edits | Tested |
| 6. Apply | AUTO jobs go out under rules I approved. I submit READY jobs | Agent and person | Planned |
| 7. Track | Log each job's score, lane, and status in a private sheet | AI and person | Set up |

## Lanes

- **AUTO:** The site permits automation, there's no human check, the answers are ready, and the score is at least 80.
- **READY:** The application is prepared and I submit it.
- **SKIP:** The site asks for human verification. The agent doesn't try to solve it or retry. It logs the job and moves on.

## Scoring

| Factor | Weight |
|---|---|
| Role fit | 40 |
| Skills match | 30 |
| Requirements met | 20 |
| Freshness of posting | 10 |

Hard rules run first: posting age, clearance, engineering roles, location, and minimum pay. Jobs posted more than 14 days ago are dropped, and so are jobs with no posting date. If pay isn't listed, the job stays in.

## Safeguards

- **Human control:** I approve the rules and the standard answers before anything can go out automatically.
- **No verification workarounds:** A human check ends the attempt.
- **Platform rules:** No bots, scraping, or workarounds on sites that prohibit them.
- **No invented experience:** Resume drafts can only use facts the person supplied.
- **Visible reasons:** Every dropped job is listed with the rule it broke.
- **Privacy:** Resumes, pay requirements, and real job lists stay in a `private/` folder that Git ignores.

## Known limits

- The feed reader matches on title and location only. Someone still has to read each posting.
- The 0-5 ratings are judgment calls made by an AI reading the posting. They can be wrong.
- Listing sites can show jobs that have already closed. Check the employer's page before applying.
- A high score measures fit on paper. It doesn't predict an interview.

## Use it for other fields

Change the job titles and locations in `search.example.json` and the rules in `rubric.example.json`. Ready-made settings cover IT, sales, marketing, finance, HR, and health care. I haven't tested other fields yet.

[Back to the main page](../README.md)

## How the resume grade works

[`resume_match.py`](../resume_match.py) splits a posting into what's required, what's nice to have, and what you'd do. It looks for each line on the resume and quotes the best match.

| Part | Weight |
|---|---|
| What they require | 50 |
| What you'd do | 25 |
| Your past roles | 15 |
| Nice to have | 10 |

A is 80 and up, B is 65, C is 50, and anything lower is D. A missing clearance keeps the grade at 49 or below. A missing license, or far fewer years than they ask for, keeps it at 59 or below. Lines a resume can't show, like "team player," don't count.

**Limits:** it compares words, so it can miss something said another way. It works best in English. An employer may see it differently, so use it as a guide.
