"""Read a resume and pick out skills and years. Used by try_it.ipynb.

The resume is read in memory in the person's own session. It isn't saved or sent anywhere.
"""
import io
import os
import re
import subprocess
import sys
import zipfile
from datetime import date

from experience_match import SKILLS, plain

STATED_YEARS = re.compile(
    r"\b(\d{1,2})\s*\+?\s*(?:years?|yrs?)(?:['\u2019])?\s+(?:of\s+)?(?:[\w,&/-]+\s+){0,6}?experience"
    r"|experience\s+(?:of|spanning|over)\s+(\d{1,2})\s*\+?\s*(?:years?|yrs?)"
    r"|\b(?:over|more than|with)\s+(\d{1,2})\s*\+?\s*(?:years?|yrs?)\s+(?:in|of)\b",
    re.I,
)


def pdf_text(data):
    try:
        import pypdf
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pypdf"], check=True)
        import pypdf
    return "\n".join(page.extract_text() or "" for page in pypdf.PdfReader(io.BytesIO(data)).pages)


def docx_text(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        parts = [n for n in z.namelist() if re.match(r"word/(document|header\d*|footer\d*)\.xml$", n)]
        xml = "\n".join(z.read(n).decode("utf-8", "ignore") for n in parts)
    xml = re.sub(r"<w:(?:tab|br)\b[^>]*/>", " ", xml)
    xml = re.sub(r"<w:p\b[^>]*>(?=<w:pPr>(?:(?!</w:pPr>).)*<w:numPr>)", "\u2022 ", xml, flags=re.S)  # Keep list items marked.
    return plain(re.sub(r"</w:p>", "\n", xml).replace("<w:", "<").replace("</w:", "</"))


def read(name, data):
    """Return the resume's text. Raises ValueError with a plain reason if it can't."""
    kind = name.lower().rsplit(".", 1)[-1]
    try:
        if kind == "pdf":
            text = pdf_text(data)
        elif kind == "docx":
            text = docx_text(data)
        elif kind in ("txt", "md"):
            text = data.decode("utf-8", "ignore")
        else:
            raise ValueError("Use a PDF, Word (.docx), or text file.")
    except ValueError:
        raise
    except Exception:
        raise ValueError("That file couldn't be opened. Try saving it as a PDF or .docx again.") from None
    if len(text.split()) < 20:
        raise ValueError("There's no readable text in that file. It may be a scanned picture.")
    return text


RANGE = re.compile(r"\b((?:19|20)\d\d)\s*(?:-|\u2013|\u2014|to)\s*(?:[A-Z][a-z]{2,8}\.?\s+)?((?:19|20)\d\d|present|current|now)\b", re.I)


def years_on(text, today=None):
    """Years the resume states. If it doesn't say, add up the date ranges of the jobs, counting overlaps once."""
    flat = re.sub(r"\s+", " ", text)
    stated = [int(next(g for g in m.groups() if g)) for m in STATED_YEARS.finditer(flat)]
    stated = [y for y in stated if 0 < y <= 45]
    if stated:
        return max(stated)
    now, spans = today or date.today().year, set()
    for line in text.splitlines():
        if re.search(r"bachelor|master|associate|diploma|degree|university|college|school|ged\b", line, re.I):
            continue
        for a, b in RANGE.findall(line):
            end = int(b) if b.isdigit() else now
            if 1960 < int(a) <= end <= now:
                spans.update(range(int(a), end))
    return len(spans) or None


def summarize(text):
    """Skills it recognizes, and years only if the resume states them."""
    text = re.sub(r"\s+", " ", text)  # Line breaks can split a phrase in two.
    skills = sorted(name for name, pattern in SKILLS.items() if pattern.search(text))
    stated = [int(next(g for g in m.groups() if g)) for m in STATED_YEARS.finditer(text)]
    stated = [y for y in stated if 0 < y <= 45]
    return {"skills": skills, "years": max(stated) if stated else None}


def from_upload(upload, use=summarize):
    """Run the upload button, return only what `use` takes from the text, and drop the rest."""
    picked = upload()
    try:
        for name, data in picked.items():
            return use(read(name, data))
        return None
    finally:
        for name in list(picked):
            if os.path.exists(name):
                os.remove(name)
        picked.clear()
