# Check this link before you use it

You shouldn't trust a link because someone says it's fine. Here's how to check this one yourself in a few minutes.

## 1. Read the address

The real link starts with exactly this:

```
https://colab.research.google.com/github/dmntwilliams-art/job-match-agent/
```

- `colab.research.google.com` is Google Colab, a Google service for running code in a browser.
- `dmntwilliams-art/job-match-agent` is this project.

If either part is different, don't use it.

## 2. Run it through free link checkers

Copy the link and paste it into any of these. Don't rely on just one.

| Tool | What it tells you |
|---|---|
| [VirusTotal](https://www.virustotal.com/gui/home/url) | If any of dozens of security vendors flag the link |
| [urlscan.io](https://urlscan.io/) | Where the link goes, what it loads, and a screenshot, without you opening it |
| [Google Safe Browsing](https://transparencyreport.google.com/safe-browsing/search) | If Google lists the site as unsafe |

**Know the limit:** a clean result is a good sign, but it isn't proof. Colab is a Google site, so other people's notebooks would pass these checks too. Steps 1 and 3 are what tell you about this one.

These tools can make scans public. That's fine for this link, but don't paste private links into them, like password resets or shared documents.

## 3. Look at the code

Everything it runs is public:

- [try_it.ipynb](../try_it.ipynb): the page you use
- [demo.py](../demo.py): what each box does when you press play
- [personal_search.py](../personal_search.py) and [find_jobs.py](../find_jobs.py): find the jobs
- [form_help.py](../form_help.py): understands what you type in the boxes
- [word_search.py](../word_search.py): understands searches like `cyber* NOT manager`
- [experience_match.py](../experience_match.py): compares postings with what you type
- [pay.py](../pay.py) and [industry_skills.py](../industry_skills.py): find pay, skills, and certifications in a posting
- [resume_reader.py](../resume_reader.py): reads your resume, only if you choose to add it
- [resume_help.py](../resume_help.py): compares your resume with one job

In Colab, click **Show code** to see it before you press play.

## What it does and doesn't do

- **Reads** public job listings from five hiring systems: Greenhouse, Lever, Ashby, Workable, and SmartRecruiters.
- **Doesn't ask** for your name, email, password, or payment.
- **Resume is optional.** If you check **Use_my_resume**, your file is read in your own Google session for skills and stated years. The uploaded copy is deleted right after, and what it found is forgotten when the session ends or you uncheck the box. [More on privacy](privacy.md).
- **Doesn't send** what you type or upload to me or to employers.
- **Doesn't apply** to anything.

## Two Google messages you may see

- **"This notebook was not authored by Google."** That's normal for any notebook from GitHub. It's Google telling you to check the source first.
- **A request to access your Drive.** This only happens if you check **Remember_jobs_I_have_seen**. Google's permission covers your Drive files, not one folder, but this code only reads and writes one file: `job-match-agent/seen_jobs.json`. Leave the box unchecked and it never asks.

Your job links open the employer's own hiring page. Before you apply anywhere, confirm the job is also on the company's website. Real employers don't ask for payment or bank details to apply.

[Back to the main page](../README.md)
