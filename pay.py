"""Find the pay in a posting. Many employers put it in the text, not the job feed."""
import re

MONEY = r"(?:US)?\$\s?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*([kK])?"
RANGE = re.compile(MONEY + r"\s*(?:USD)?(?:\s*(?:/|per|an?)\s*(?:hour|hr|year|yr))?\s*(?:-|\u2013|\u2014|to|and)\s*" + MONEY.replace(r"(?:US)?\$", r"(?:US)?\$?") + r"(?![\d,]*\s*(?:M\b|B\b|million|billion))", re.I)
ONE = re.compile(r"(?:salary|base pay|hourly rate|pay rate)[^.\n$]{0,40}?(?:\bis|:)\s*" + MONEY + r"(?!\s*(?:-|\u2013|\u2014|to\b))", re.I)
NOT_PAY = r"stipend|bonus|reimburs|401|budget\b|revenue|quota|funding|deals? (?:size|of)|ACV|ARR|in sales"
COMMISSION = r"\bOTE\b|on[- ]target|total target|target earnings|including commission"


def number(digits, cents, k):
    return float(digits.replace(",", "") + (cents or "")) * (1000 if k else 1)


def ranges(text):
    """Every pay range in the text, as (low, high, "year" or "hour", with commission)."""
    found = []
    for m in RANGE.finditer(text):
        before, after = text[max(0, m.start() - 70): m.start()], text[m.end(): m.end() + 25]
        if re.match(r"\s*(?:CAD|AUD|SGD|NZD|HKD)", after) or re.search(r"(?:CA|C|A|AU|S|NZ|HK)$", before):
            continue
        # "$120-150K" means both, but "$120,000-150K" doesn't.
        k = m.group(3) or (m.group(6) and len(m.group(1)) < 4)
        low, high = number(m.group(1), m.group(2), k), number(m.group(4), m.group(5), m.group(6))
        near = re.split(r"[.\n]\s", before)[-1]
        if low > high or re.search(NOT_PAY, near, re.I) and not re.search(r"salary|base|pay\b|compensation", near, re.I):
            continue
        if 15_000 <= low and high <= 1_500_000 and high <= low * 4:
            unit = "year"
        elif 7 <= low and high <= 400 and re.search(r"hour|hr\b|hourly", before + m.group(0) + after, re.I) or (
            m.group(2) and 7 <= low and high <= 400 and re.search(r"\bpay\b|salary|compensation", before, re.I)
        ):
            unit = "hour"
        else:
            continue
        found.append((low, high, unit, bool(re.search(COMMISSION, before[-60:] + after, re.I))))
    for m in ONE.finditer(text) if not found else ():
        amount, after = number(m.group(1), m.group(2), m.group(3)), text[m.end(): m.end() + 20]
        if 15_000 <= amount <= 1_500_000 and not re.match(r"\s*(?:CAD|AUD|SGD)", after):
            found.append((amount, amount, "year", False))
        elif 7 <= amount <= 400 and re.search(r"hour|\bhr\b", after, re.I):
            found.append((amount, amount, "hour", False))
    return found


def find(text):
    """One range that covers the posting. Base pay comes before pay that counts commission."""
    found = ranges(text)
    base = [r for r in found if not r[3]] or found
    if not base:
        return None
    unit = base[0][2]
    same = [r for r in base if r[2] == unit]
    return min(r[0] for r in same), max(r[1] for r in same), unit, base[0][3]


def words(found):
    low, high, unit, commission = found
    show = (lambda x: f"${x:,.0f}") if unit == "year" or low == int(low) and high == int(high) else (lambda x: f"${x:,.2f}")
    text = show(low) if low == high else f"{show(low)} to {show(high)}"
    return f"{text} {'an hour' if unit == 'hour' else 'a year'}" + (" with commission" if commission else "")


def most(found):
    """The top of the range as yearly pay, so hourly and yearly jobs can be compared."""
    return found[1] * (2080 if found[2] == "hour" else 1)
