"""Help someone point their resume at one job, using only what's already on it.

It sorts and quotes the person's own lines. It doesn't write new claims for them.
"""
import re

import resume_ask
import resume_match
from experience_match import SKILLS, posting_text, raw_posting

ASKS = re.compile(r"experience|knowledge|degree|bachelor|clearance|certif|ability to|proficien|familiar|understanding", re.I)


def skills_in(text):
    text = re.sub(r"\s+", " ", text)
    return {name for name, pattern in SKILLS.items() if pattern.search(text)}


def resume_lines(text):
    """Join lines that a PDF split in two, then keep the ones long enough to be bullets."""
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        bullet = re.match(r"[\u2022\u25cf\u25aa\u2023\-\*\u2013o]\s+", line)
        if lines and not bullet and (line[0].islower() or lines[-1].endswith((",", "and", "&"))):
            lines[-1] += " " + line
        else:
            lines.append(line[bullet.end():] if bullet else line)
    return [x for x in lines if 40 <= len(x) <= 400]


def posting_asks(text, limit=8):
    """The posting's own requirement lines, with the most skills first."""
    lines = {x.strip(" \u2022\t-*") for x in re.split(r"\n+", text)}
    scored = [(len(skills_in(x)) * 2 + bool(re.search(r"\d+\+? years?", x)), x) for x in lines if 25 <= len(x) <= 260 and ASKS.search(x)]
    return [x for _, x in sorted(scored, key=lambda p: (-p[0], p[1]))[:limit]]


def plan(resume_text, job):
    posting = posting_text(job)
    wanted, mine = skills_in(posting), skills_in(resume_text)
    ranked = []
    for order, line in enumerate(resume_lines(resume_text)):
        hits = sorted(skills_in(line) & wanted)
        if hits:
            ranked.append((-len(hits), order, line, hits))
    ranked.sort()
    post, me = resume_match.read_posting(raw_posting(job)), resume_match.read_resume(resume_text)
    review = resume_match.grade(post, me, job["title"])
    # The gaps, as plain questions. Lines that can't be asked plainly are left out.
    own = job["company"].split()[0].lower() if job["company"].split() else "-"
    asked = {}
    for status in ("missing", "partly"):
        for x in review["must"] + review["duty"] + review["nice"]:
            q = resume_ask.ask(x["text"]) if x["status"] == status and not x["why"].startswith(("degree", "clearance", "license")) else None
            if q and own not in q[0].lower():
                asked.setdefault(q[0], q[1])
    return {
        "questions": list(asked.items())[:6],
        "post": post, "years": me["years"],
        "review": review,
        "check": resume_match.resume_check(resume_text, me),
        "readable": bool(posting.strip()),
        "lead_with": [(line, hits) for _, _, line, hits in ranked[:6]],
        "have": sorted(wanted & mine),
        "missing": sorted(wanted - mine),
        "asks": posting_asks(posting),
    }


def prompt(job, found):
    """Text to paste into an AI tool. It holds job details only, never the resume."""
    asks = "\n".join(f"- {x}" for x in found["asks"]) or "- (read the posting)"
    return f"""Help me tailor my resume to this job. I'll paste my resume after this message.

Job: {job['title'].strip()} at {job['company']}
Link: {job['url']}

What the posting asks for:
{asks}

Skills that are on my resume and in the posting: {', '.join(found['have']) or 'none found'}
In the posting but not on my resume: {', '.join(found['missing']) or 'none found'}

Rules:
1. Use only what's on my resume. Don't invent experience, tools, numbers, or titles.
2. For anything the posting asks for that I don't show, ask me if I've done it. Don't add it.
3. Keep my job titles, employers, and dates exactly as they are.
4. Move my most relevant bullets up, and use the posting's wording only where it's already true.
5. Show me each change next to the original so I can approve it.
"""
