"""Compare a whole resume with a whole job posting, line by line.

It splits the posting into must-haves, nice-to-haves, duties, and perks. Then it looks for
proof of each one on the resume and shows the line it found. It only quotes. It never writes
a claim for anyone.

It works from words, not true understanding, so it can miss something said another way.
"""
import html
import json
import math
import os
import re

import experience_match

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(HERE, "word_weights.json"), encoding="utf-8") as f:
        WEIGHTS = json.load(f)  # Rare words count more. Built from thousands of postings.
except FileNotFoundError:
    WEIGHTS = {}

# ---------- Reading a posting ----------
NICE = r"prefer|nice[- ]to[- ]have|bonus|\bplus(?:es)?\b|ideal(?:ly)?\b|desired|desirable|extra credit|stand out|good to have|even better"
MUST = r"require|qualif|what you(?:.ll| will)? (?:need|bring|have)|what we(?:.re| are)? (?:looking|need|seek)|who you are|you(?:.ll)? (?:have|bring|need|possess)|must[- ]have|you might be|you are|skills|experience|about you|looking for|minimum|basic|your background|education|certification|knowledge|competenc|eligib|credentials"
DUTY = r"responsib|what you(?:.ll| will)? (?:do|be doing|own|work)|duties|day[- ]to[- ]day|you will|in this role|your role|the role|the job|the position|position (?:summary|overview|purpose)|job (?:summary|description|overview|purpose)|role (?:summary|overview)|how you|your impact|key (?:areas|accountab)|overview|essential functions|scope|opportunity"
PERK = r"benefit|perks|we offer|what we.?(?:ll)? offer|why (?:join|work|you|us)|compensation|total rewards|what.?s in it|pay (?:range|and)|salary|what you.?(?:ll)? (?:get|receive|love)"
SKIP = r"about (?:us|the (?:company|team)|our)|who we are|equal|eeo|diversity|inclusion|accommodat|privacy|our (?:mission|values|story|culture|commitment|company|team)|how to apply|disclaimer|legal|notice|application (?:process|deadline)|interview process|physical|work(?:ing)? (?:environment|conditions)|location|travel|schedule|hours|fraud|additional information|e-verify|agenc"
BOILER = re.compile(
    r"equal opportunity|regardless of|without regard|protected (?:veteran|class|status)|reasonable accommodation|background check|drug (?:test|screen)|authorized to work|"
    r"work authorization|sponsor|e-verify|applicants? (?:will|must|with)|salary range|base (?:pay|salary)|privacy (?:policy|notice)|proud (?:to|of)|celebrating|benefits (?:and|vary|include)|pay range|(?:final|total) compensation|newsweek|talent (?:network|community)|founded (?:on|in)|^we (?:have|also|are a|offer)|weekly pay|medical, dental|coverage|\bPTO\b|complies with|tuition|401|paid (?:time|vacation|holiday)|short commute|do(?:n.t| not) (?:meet|check|have) (?:all|every)|encourage(?:d)? (?:you )?to apply|candidates? in other|hybrid role|(?:role|position) is (?:based|located)|entry[- ]level position with|success looks like|great place to work|as an accredited|please (?:apply|note|submit)|click|visit our|"
    r"recruiting (?:agenc|fraud)|\b(?:medical|dental|vision|disability|pet) insurance|^life insurance\b|dependents? cover|benefits that|employee assistance|wellness (?:program|stipend)|is an? (?:leading|global|fast[- ]growing)|^(?:location|salary|schedule|shift|pay|hours|reports? to|status|department|travel|requisition[^:]*)\s*:|this (?:job )?description|not (?:intended|designed) to|other duties|duties as assigned|at-will|https?://|www\.", re.I)


# Lines that introduce or explain. They aren't something a person can have or not have.
NOT_ASKS = re.compile(
    r"^(?:no (?:single|matter|two|prior|experience)|here (?:are|is)|this (?:is|list|opportunity|team|means)|the (?:above|following|team|company|successful|pay|base|range)\b(?!.*\b(?:requires?|must|has|have)\b)|if you|why\b|what\b|about\b|they\b|it.?s?\b|watch\b|whether\b|while\b|don.t\b|usd|follow us|for (?:more|additional)|to perform (?:the|this) job|these\b|there\b|today\b|our\b|come\b|check out|learn more|join (?:us|our)|as (?:a|an|the|part)\b[^,]{3,80}, (?:you|we)|we (?:are|believe|value|offer|provide|encourage|welcome|build|run|know|want|do|don|use|put|love|invest|understand|recogni[sz]e)\b|we.re (?:a|an|not|building|on|hiring)\b|(?:exceptionally talented|experienced|talented) \w+s? (?:at|who|with)\b)|non-exhaustive|other profiles|may also be (?:a )?great|no two days|text messages|video to learn|\brecogni[sz]es\b", re.I)


def posting_lines(raw):
    """[(kind, text)] where kind is head, item, or text."""
    t = html.unescape(html.unescape(raw or ""))
    t = re.sub(r"<(?:style|script)\b.*?</(?:style|script)>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<(p|div)[^>]*>\s*(?:<(?:span|u|em|i)[^>]*>\s*)*<(?:strong|b)>((?:(?!</(?:strong|b)>).){2,90})</(?:strong|b)>\s*:?\s*(?:</(?:span|u|em|i)>\s*)*(?:<br\s*/?>\s*)*</\1>", r"\n## \2\n", t, flags=re.S | re.I)
    t = re.sub(r"<h[1-6][^>]*>(.*?)</h[1-6]>", r"\n## \1\n", t, flags=re.S | re.I)
    t = re.sub(r"<li[^>]*>\s*(?:<p[^>]*>)?", "\n- ", t, flags=re.I)
    t = re.sub(r"</(?:p|li|div|ul|ol|tr)>|<br\s*/?>|<(?:ul|ol|div|p)\b[^>]*>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t).replace("\u200b", "")
    out = []
    for line in t.split("\n"):
        line = re.sub(r"\s+", " ", line).strip()
        if not line or line in "-##":
            continue
        head = line.startswith("## ")
        line = line[3:].strip() if head else line
        item = re.match(r"(?:[-*\u2022\u25cf\u25aa\u00b7\u2013\u25e6\u25cb\u25a0\u25ba\u27a2\u2713\u2714\u2705]\ufe0f?|\d{1,2}[.)])\s+", line)
        if item:
            line = line[item.end():].strip()
        words = len(line.split())
        titled = words <= 9 and (line.endswith(":") or (not item and not re.search(r"[.!?,;]$", line) and any(re.search(p, line, re.I) for p in (MUST, DUTY, NICE, PERK, SKIP))) or (line.isupper() and (line.endswith("?") or section(line))))
        if line:
            out.append(("head" if (head and words <= 14) or titled else "item" if item else "text", line.rstrip(":") if head or titled else line))
    return out


def tidy_line(line, most=230):
    line = re.sub(r"\s+([,.;:])", r"\1", line).strip(" -\u2022;")
    if len(line) <= most:
        return line
    cut = line[:most]
    stop = max(cut.rfind(". "), cut.rfind("; "), cut.rfind(", "))
    return (cut[:stop] if stop > most * .5 else cut[:cut.rfind(" ")]).rstrip(" ,;.") + "..."


def section(head):
    for kind, pattern in (("skip", r"^(?:about (?:us|the (?:company|team)|our)|who we are|our )"), ("nice", NICE), ("duty", r"responsib|duties|what you(?:.ll| will)? (?:do|own)|essential functions"), ("perk", PERK), ("must", MUST), ("duty", DUTY), ("skip", SKIP)):
        if re.search(pattern, head, re.I):
            return kind
    return None


def read_posting(raw):
    """Split a posting into {"must", "nice", "duty"} lists and a set of "perks"."""
    got = {"must": [], "nice": [], "duty": []}
    now, loose = "", []
    lines = posting_lines(raw)
    for kind, line in lines:
        if kind == "head":
            new = section(line)
            now = new if new else ("" if now in ("skip", "perk") or len(line.split()) <= 4 and now != "duty" else now)
            continue
        if BOILER.search(line) or len(line) < 12:
            continue
        parts = [line] if kind == "item" or len(line) < 200 else re.split(r"(?<=[.;])\s+(?=[A-Z])", line)
        for part in parts:
            if BOILER.search(part) or len(part) < 12 or (part.endswith(":") and not re.search(r"\d\+? *(?:\)? )?years?", part)) or (NOT_ASKS.search(part) and not re.search(r"\d\+? years|degree|licen[cs]e|certif|clearance", part, re.I)):
                continue
            put = now
            if now == "must" and re.search(r"\b(?:is|are|would be)?\s*(?:a |strongly |highly )?(?:plus|preferred|nice to have|desired|bonus)\b", part, re.I) and not re.search(r"\brequired\b", part, re.I):
                put = "nice"
            if put in got:
                got[put].append(part)
            elif put == "":
                loose.append(part)
    if len(got["must"]) < 2:  # No clear heading, so use lines that sound like requirements.
        asks = r"\b(?:experience|degree|bachelor|diploma|licen[cs]e|certif|clearance|proficien|knowledge of|ability to|must (?:have|be)|familiar)\b"
        got["must"] += [x for x in loose + got["duty"] if re.search(asks, x, re.I) and len(x) < 320]
        got["duty"] = [x for x in got["duty"] if x not in got["must"]]
    if not got["duty"]:
        got["duty"] = [x for x in loose if re.search(r"\b(?:you.?(?:ll| will)|will (?:be|work|support|lead|help|provide)|responsible for)\b", x, re.I)][:8]
    out = {}
    seen = set()
    for kind, most in (("must", 14), ("nice", 8), ("duty", 10)):
        keep = []
        for x in got[kind]:
            x = tidy_line(x)
            key = re.sub(r"\W+", "", x.lower())
            if key not in seen and len(x) >= 12:
                seen.add(key)
                keep.append(x)
        out[kind] = keep[:most]
    text = "\n".join(x for _, x in lines)
    out["perks"] = [k for k, p in PERKS.items() if re.search(p, text, re.I)]
    return out


PERKS = {
    "health": r"\b(?:health|medical)(?:care)?(?:,| and| &|/| insurance| coverage| benefits| plan)|medical, dental",
    "retire": r"401\s?\(?k\)?|403\s?\(?b\)?|retirement (?:plan|savings|benefit)|pension",
    "timeoff": r"paid time off|\bPTO\b|paid (?:vacation|holidays?)|unlimited (?:pto|vacation|time off)|vacation days",
    "parent": r"(?:parental|maternity|family) leave",
    "tuition": r"tuition|education(?:al)? (?:assistance|reimbursement|stipend)|continuing education|student loan",
    "training": r"paid training|on[- ]the[- ]job training|training (?:is )?provided|we.?(?:ll| will) (?:train|teach) you|will train|no (?:prior )?experience (?:is )?(?:needed|necessary|required)",
    "bonus": r"sign[- ]?on bonus|annual bonus|performance bonus|bonus (?:eligible|program|plan|potential|opportunit)",
    "equity": r"\b(?:stock options?|RSUs?|employee stock|equity (?:package|grants?|compensation|plan|awards?|in the company)|(?:salary|bonus|benefits)(?:,| and| \+| &) equity)\b",
    "flex": r"flexible (?:schedul|hours|work)|work[- ]life balance|hybrid (?:work|schedule)",
    "growth": r"career (?:growth|advancement|development|path)|professional development|promote from within|room to grow|opportunit(?:y|ies) (?:for|to) (?:growth|advance|grow)",
}


def short_duties(duties, most=3):
    """'Monitor alerts, triage events, and...' -> a few words each, for the summary."""
    out = []
    for d in duties:
        d = re.sub(r"^[A-Z][\w &/,-]{2,45}:\s+(?=[A-Z])", "", d)
        d = re.sub(r"^(?:you.?(?:ll| will)|(?:the \w+(?: \w+)? )?will(?: be)?|in this role,? you.?(?:ll| will)?|responsible for|be responsible for)\s+(?:be )?", "", d, flags=re.I).strip(" .")
        if len(d) > 105:
            stops = [m.start() for m in re.finditer(r"[,;(]| (?:to ensure|while|including|such as|in order to|by|across|that|which|as well as|with) ", d) if 32 <= m.start() <= 105]
            if not stops:
                continue
            d = d[:stops[-1]].rstrip(" ,;(")
            # Don't end in the middle of a list or a thought.
            d = re.sub(r",\s+(?!and\b)\w+(?: \w+){0,2}$", "", d) if len(re.sub(r",[^,]*$", "", d)) >= 30 else d
            d = re.sub(r"\s(?:that|which|to|and|or|by|of|with|how we)(?: \w+)?$", "", d)
        if re.search(r"\b(?:is|are) (?:seeking|looking|hiring|searching)\b|\bjoin (?:us|our)\b", d, re.I):
            continue
        if len(d) >= 18 and re.match(r"[A-Za-z]", d) and not re.match(r"(?:this|we|our|the|a|an|as|at|if|it|is|are|you|your|following|under|with|in|on|for|by|from|when|through|all|other|must|location|army|hybrid|remote|possess|have|has|had|proven|strong|ability|able|experience|minimum|bachelor|exceptional|excellent|knowledge|they|he|she|people|expertise|demonstrated|working|familiar\w*|deep|solid|comfortable|willing\w*|report(?:s|ing)? to)\b", d, re.I):
            out.append(d)
        if len(out) == most:
            break
    return out


# ---------- Comparing words ----------
STOP = set("""a an and are as at be been being by can for from had has have having he her his how i if in into is it its may more most must no not of on or our out over own per she should so some such than that the their them then there these they this those through to under up us very was we were what when where which while who whom will with within without would you your yours
able ability across also any both each etc every including include includes other others well via using use used uses various necessary related relevant required requirement requirements preferred plus strong excellent good great proven demonstrated solid effective effectively successful successfully highly deep hands new year years experience experienced work working worked job role position company team teams minimum least equivalent knowledge understanding familiarity familiar skill skills proficiency proficient background expertise similar one two three multiple environment environments high level based daily day ensure ensuring provide providing provides support supporting supports help helping helps candidate candidates ideal field degree desired field current valid active accredited approved standing state hold holding possess possession must one-year""".split())
SUFFIX = ("ational", "ations", "ation", "ments", "ment", "ances", "ance", "ences", "ence", "ings", "ing", "ions", "ion", "ives", "ive", "ants", "ant", "ents", "ent", "ers", "er", "ors", "or", "als", "al", "ies", "ied", "ity", "ed", "es", "ly", "y", "e", "s")
SAME = {}
for group in (
    "customer client guest shopper patron consumer", "patient resident", "recruit hire staffing talent", "teach instruct train educate coach mentor tutor", "lead supervise manage oversee direct head",
    "write author draft compose", "monitor track watch", "repair fix service maintain", "clean sanitize disinfect", "schedule calendar appointment", "sell sale", "vendor supplier contractor",
    "assess evaluate audit appraise", "develop build create design", "collaborate partner coordinate liaise", "resolve troubleshoot solve", "report brief present", "analyze analysis analyst analytics analytical analyses",
    "investigate probe examine", "abuse misuse", "guideline policy procedure sop", "teammate coworker colleague", "stakeholder leadership executive", "document record", "detect identify discover", "escalate refer",
    "warehouse distribution fulfillment", "driver driving drive", "cook cooking culinary chef", "nurse nursing rn", "bookkeeping bookkeeper accounting accountant", "attorney lawyer legal", "store retail shop boutique register cashier", "ai artificial genai llm",
    "enforce enforcement", "threat adversary attacker", "remediate mitigate", "prioritize triage",
):
    SAME[group.split()[0]] = group.split()


def stem(word):
    if len(word) > 4:
        for end in SUFFIX:
            if word.endswith(end) and len(word) - len(end) >= 4:
                return word[:-len(end)]
    return word


CANON = {stem(w): stem(first) for first, group in SAME.items() for w in group}


def terms(text):
    out = set()
    for w in re.findall(r"[a-z][a-z0-9+#]*", text.lower().replace("\u2019", "'").replace("'s", "")):
        if w not in STOP and len(w) > 1:
            s = stem(w)
            out.add(CANON.get(s, s))
    return out


def weight(term):
    return WEIGHTS.get(term, 1.0)


def skills_in(text):
    text = re.sub(r"\s+", " ", text)
    return {name for name, pattern in experience_match.SKILLS.items() if pattern.search(text)}


# ---------- Reading a resume ----------
BULLET = r"[\u2022\u25cf\u25aa\u2023\u00b7\uf0b7\-*\u2013o]\s+"
HEADS = re.compile(r"^(?:professional |earlier |previous |prior |other |additional |selected |recent |work |relevant |technical |core |career |key )*(?:summary|profile|objective|experience|employment(?: history)?|history|education|skills?|competencies|projects?|certifications?(?: and .*| & .*)?|licenses?.*|clearances?.*|awards?|volunteer.*|training|achievements|interests|languages|references)(?: (?:and|&) \w+)?:?$", re.I)


def resume_lines(text):
    """Join lines that a PDF split in two. Returns [(kind, line)]: head, item, or text."""
    out = []
    for raw in text.replace("\u00a0", " ").splitlines():
        line = re.sub(r"[ \t]+", " ", raw).strip()
        if not line:
            continue
        bullet = re.match(BULLET, line)
        head = not bullet and len(line) <= 60 and (HEADS.match(line) or (line.isupper() and len(line.split()) <= 6 and HEADS.match(line.title())))
        if out and not bullet and not head and out[-1][0] != "head" and (line[0].islower() or out[-1][1].endswith((",", " and", " &", " or", " of", " to", " for", " with", "(", ";"))):
            out[-1] = (out[-1][0], out[-1][1] + " " + line)
        else:
            out.append(("head" if head else "item" if bullet else "text", line[bullet.end():] if bullet else line))
    return out


DEGREES = (("doctorate", 4, r"\bph\.?\s?d\b|doctorate|doctoral|juris doctor|\bM\.D\.|medical degree"), ("master's", 3, r"\bmaster(?:['\u2019]?s\b(?! (?:data|schedule|service))| of (?:science|arts|business|public|education|social))|\bm\.?b\.?a\b|\bm\.?s\.? (?:in|degree)\b"),
           ("bachelor's", 2, r"\bbachelor|\bb\.?\s?[as]\.?(?:\s?n\.?)?(?:,| in| degree|\s+[A-Z])|\bbsn\b|undergraduate degree|(?:college|university|4-year|four-year) degree"), ("associate degree", 1, r"\bassociate(?:['\u2019]?s)? (?:degree|of (?:science|arts|applied))\b|2-year degree|graduat(?:e|ed|ion) (?:of|from) (?:an? )?[\w ,]*(?:nursing|program|school)"),
           ("high school diploma", 0, r"high school|\bged\b"))
GOING = r"in progress|expected|anticipated|pursuing|currently enrolled|candidate for|completing"
ENROLLED = r"\b(?:must be|currently|actively|be|are|is)\s+(?:currently |actively )?(?:enrolled|pursuing|working toward)|\bcurrent (?:\w+ ){0,3}student|\brising (?:junior|senior|sophomore)|^(?:enrolled|pursuing|enrollment) \b|students? (?:currently )?pursuing"
GPA = r"\bGPA\b|grade[- ]point average"
MAJORS = (r"computer|software|information (?:systems|technology|security)|cyber|data (?:science|analytics)", r"engineer|construction|architect", r"business|marketing|financ|accounting|economic|management|supply chain|\bMBA\b", r"communication|journalis|marketing|english|public relations|media", r"nurs|pharm|medic|health|kinesi|therap|dental",
          r"biolog|chemi|physic|food|math|statistic|environment|science(?! in)(?!.{0,30}(?:program|degree))", r"social work|psycholog|counsel|human services|education|sociolog|child", r"design|film|\barts?\b(?! in)|music|fashion|animation", r"\blaw\b|legal|criminal justice|politic|government|public policy")


def majors_fit(line, proof):
    """False only when the posting names majors and the resume's degree names different ones."""
    want, mine = ({i for i, p in enumerate(MAJORS) if re.search(p, re.sub(r"(?i)(?:bachelor|master|associate)(?:['\u2019]?s)? of (?:science|arts)|\b(?:university|college|school) of \w+|\w+ (?:university|college)|field of study", " ", x), re.I)} for x in (line, proof))
    return not want or not mine or bool(want & mine) or bool(re.search(r"any (?:major|field|discipline)|all majors", line, re.I))
CLEAR = (("TS/SCI", 4, r"ts\s?/\s?sci|top secret\s?/\s?sci"), ("Top Secret", 3, r"top[- ]secret|\bts clearance"), ("Secret", 2, r"\bsecret\b"), ("Public Trust", 1, r"public trust"))


def degree_on(text):
    """(highest finished level, highest in-progress level). -1 means none found."""
    done, going = -1, -1
    lines = text.split("\n")
    for i, line in enumerate(lines):
        for _, level, p in DEGREES:
            if re.search(p, line, re.I):
                near = " ".join(lines[i:i + 3])
                if re.search(GOING, near, re.I):
                    going = max(going, level)
                else:
                    done = max(done, level)
                break
    return done, going


def clearance_on(text):
    for _, level, p in CLEAR:
        for m in re.finditer(p, text, re.I):
            near = text[max(0, m.start() - 60):m.end() + 60]
            if level != 2 or re.search(r"clearance|cleared", near, re.I):
                return level
    return 0


def read_resume(text, years=None):
    lines = resume_lines(text)
    if years is None:
        import resume_reader  # Here, not at the top, so the posting reader works on its own.
        years = resume_reader.years_on(text)
    body = [{"text": x, "kind": k, "terms": terms(x)} for k, x in lines if k != "head" and len(x) >= 8]
    every = set().union(*[b["terms"] for b in body]) if body else set()
    done, going = degree_on("\n".join(x for _, x in lines))
    return {"lines": body, "terms": every, "skills": skills_in(text), "years": years, "degree": done, "going": going, "clearance": clearance_on(text), "raw": lines}


# ---------- Judging one line ----------
SOFT = re.compile(
    r"communicat|interpersonal|team[- ]player|self[- ]?(?:starter|motivated|directed)|positive attitude|detail[- ]oriented|attention to detail|fast[- ]paced|organi[sz]ed|organi[sz]ational skills|"
    r"time management|multi-?task|flexib|adaptab|passion|curio|motivated|dependab|reliab|punctual|work independently|problem[- ]solv|critical think|judg(?:e)?ment|integrity|empath|willing|"
    r"able to (?:lift|stand|travel|work)|lift(?:ing)? (?:up to )?\d|stand(?:ing)? for|availab|weekend|evening|overtime|on[- ]call|travel|commut|on-?site|18 years|eager|enthusias|comfortable|thrive|ownership|humble|sense of", re.I)
BODY = re.compile(r"\blift|\bstand(?:ing)?\b.*(?:hour|period|walk|sit)|long[- ]term standing|\b(?:bend|stoop|kneel|crouch|squat|climb)|(?:pounds|lbs)\b|\bvision\b|\bhearing\b|temperature|exposure to|grasping|read,? (?:and )?write|speak english|english fluen|mathematical concepts|protective equipment|physical(?:ly)? (?:ability|demand|requirement)|sitting", re.I)
YEARS = re.compile(r"(\d{1,2})\s*(?:\+|-|\u2013|to|or more)?\s*(?:\d{1,2})?\s*\+?\s*(?:or more )?(?:years?|yrs?)", re.I)
ANY = re.compile(r"\bor\b|such as|e\.g\.|\blike\b|for example|one of|any of|/", re.I)
EQUAL = re.compile(r"equivalent|in lieu|or (?:relevant |related |comparable )?(?:work |military |practical )?experience|or \d+\+? years", re.I)


def judge(line, r):
    """{"status": met, partly, missing, or ask, "value": 0 to 1, "proof": resume line, "why": code, ...}"""
    out = {"text": line, "status": "missing", "value": 0.0, "proof": "", "why": "", "hard": False}
    asked = next((level for _, level, p in reversed(DEGREES) if re.search(p, line, re.I)), None)
    need = next((level for _, level, p in CLEAR if re.search(p, line, re.I) and re.search(r"clearance|cleared|ts\s?/\s?sci|public trust|active", line, re.I)), None)
    m = YEARS.search(line)
    years = int(m.group(1)) if m and int(m.group(1)) <= 25 else None
    if need:
        out["hard"] = True
        later = re.search(r"ability to|able to|obtain|eligible|eligib", line, re.I)
        ok = r["clearance"] >= need
        out.update(status="met" if ok else "partly" if later else "missing", value=1.0 if ok else .6 if later else 0.0, why="clearance" if ok else "clearance_later" if later else "clearance_no")
        out["proof"] = find_line(r, r"clearance|cleared")
        return out
    if asked is not None and re.search(r"degree|bachelor|master|diploma|ged|ph\.?d|\bb\.?[as]\b|\bm\.?[as]\b|bsn|doctor|graduat", line, re.I):
        out["hard"] = True
        equal = bool(EQUAL.search(line))
        if r["degree"] >= asked:
            out.update(status="met", value=1.0, why="degree")
        elif equal and (r["years"] or 0) >= 4:
            out.update(status="met", value=.85, why="degree_equal")
        elif r["going"] >= asked and re.search(ENROLLED, line, re.I):  # They want someone who is still in school.
            fits = majors_fit(line, find_line(r, "|".join(p for _, level, p in DEGREES if level <= r["going"])))
            out.update(status="met" if fits else "partly", value=1.0 if fits else .5, why="enrolled" if fits else "enrolled_major")
        elif r["going"] >= asked:
            out.update(status="partly", value=.55, why="degree_going")
        elif asked == 0 and (r["degree"] > 0 or r["going"] > 0):
            out.update(status="met", value=1.0, why="degree")
        else:
            out.update(status="missing", value=.0, why="degree_no")
        out["proof"] = find_line(r, "|".join(p for _, level, p in DEGREES if level <= max(r["degree"], r["going"]))) if max(r["degree"], r["going"]) >= 0 else ""
        rest = [y for y in [years] if y and not equal]
        if rest and r["years"] is not None and r["years"] < years:
            out.update(status="partly" if out["value"] > 0 else "missing", value=min(out["value"], .5), why="years_no")
        return out
    if re.search(GPA, line, re.I):
        out["hard"] = True
        proof = find_line(r, GPA)
        mine, want = (re.search(r"\b[0-4]\.\d{1,2}\b", x) for x in (proof, line))
        if not mine or not want:
            out.update(status="ask", why="gpa_ask")
        elif float(mine.group()) >= float(want.group()):
            out.update(status="met", value=1.0, why="gpa", proof=proof)
        else:
            out.update(why="gpa_no", proof=proof)
        return out
    if re.search(ENROLLED, line, re.I) and re.search(r"student|college|universit|undergraduate|degree|\bschool\b", line, re.I):
        out["hard"] = True
        if r["going"] >= 0:
            proof = find_line(r, GOING)
            fits = majors_fit(line, proof)
            out.update(status="met" if fits else "partly", value=1.0 if fits else .5, why="enrolled" if fits else "enrolled_major", proof=proof)
        else:
            out.update(status="ask", why="enrolled_ask")
        return out
    if re.search(r"\blicen[cs]", line, re.I) and not re.search(r"software licen|licen[cs]ing|licen[cs]e (?:agreement|management)", line, re.I):
        out["hard"] = True
        kind = {t for t in terms(line) if t in TRADES}
        held = [b for b in r["lines"] if re.search(r"licen[cs]", b["text"], re.I)]
        mine = next((b["text"] for b in held if kind & b["terms"]), "")
        if not kind:
            out.update(status="ask", why="license_ask")
        elif mine:
            out.update(status="met", value=1.0, why="license", proof=mine)
        else:
            out.update(why="license_no")
        return out
    want = terms(line)
    total = sum(weight(w) for w in want)
    skills = skills_in(line)
    timed = years is not None and not re.search(r"years? (?:old|of age)|within \d", line, re.I)
    if BODY.search(line) and not skills and not timed:
        out.update(status="ask", why="body")
        return out
    if not skills and not timed and (total < 1.2 or (SOFT.search(line) and total < 4)):
        out.update(status="ask", why="soft")
        return out
    total = min(total, 4.5)  # A long line shouldn't need every word.
    best, proof = 0.0, ""
    for b in r["lines"]:
        hit = sum(weight(w) for w in want & b["terms"]) / total if total else 0
        if skills:
            hit += .35 * len(skills & skills_in(b["text"])) / len(skills)
        hit *= 1 if b["kind"] == "item" else .7  # Something they did beats a list or a summary.
        if hit > best + 1e-9 and len(b["text"]) >= 20:
            best, proof = hit, b["text"]
    cover = sum(weight(w) for w in want & r["terms"]) / total if total else 0
    evidence = .5 * min(1, cover / .75) + .5 * min(1, best / .5)
    value = evidence
    if skills:
        have = len(skills & r["skills"])
        share = 1.0 if have and ANY.search(line) else have / len(skills)
        value = .6 * share + .4 * evidence
        out["have"], out["lack"] = sorted(skills & r["skills"]), [] if share == 1 else sorted(skills - r["skills"])
    if timed:
        out["hard"] = True
        out["asked"] = years
        if r["years"] is None:
            out["why"] = "years_unknown"
        elif r["years"] >= years:
            value = min(1.0, value + .2) if total >= 1.2 else .6 + .4 * min(1, cover)
            out["why"] = "years"
        else:
            value = min(value, .59) * r["years"] / years
            if r["years"] >= .6 * years and cover >= .3:
                value = max(value, .4)
            out["why"] = "years_no"
    if not skills and not timed and value < .32 and max(map(weight, want), default=0) < .75:
        out.update(status="ask", why="soft")  # Only everyday words, so a resume may not show it. Better to talk about it.
        return out
    out["value"] = round(value, 3)
    out["status"] = "met" if value >= .6 else "partly" if value >= .32 else "missing"
    out["proof"] = proof if best >= .16 and out["status"] != "missing" else ""
    return out


TRADES = {CANON.get(stem(w), stem(w)) for w in "nurse nursing rn lpn driver electrician plumber plumbing hvac cdl cpa teacher teaching counselor therapist therapy physician pharmacist pharmacy insurance attorney cosmetology guard security social psychologist dental hygienist radiology contractor".split()}


def find_line(r, pattern):
    return next((b["text"] for b in r["lines"] if re.search(pattern, b["text"], re.I)), "")


# ---------- The grade ----------
SENIOR = re.compile(r"\b(?:senior|sr|staff|principal|lead|head|director|manager|chief|vp|vice president|iii|iv)\b", re.I)


def points(found):
    """Met is 1, partly is a half, missing is 0. Hard requirements, like a license or years, count more."""
    counted = [x for x in found if x["status"] != "ask"]
    if not counted:
        return None
    size = sum(1.5 if x["hard"] else 1 for x in counted)
    return sum((1.5 if x["hard"] else 1) * {"met": 1, "partly": .5, "missing": 0}[x["status"]] for x in counted) / size


FAMILY = [re.compile(p, re.I) for p in (
    r"cashier|\bretail|\bstore\b|sales associate|key ?holder|merchandis|stock(?:er|ing)|shopper|budtender", r"\bcook\b|chef|barista|bartend|server\b|crew member|kitchen|dishwash|\bfood\b|baker|restaurant",
    r"warehouse|forklift|driver|courier|picker|packer|material handler|shipping|fulfillment", r"electric(?:ian|al)|plumb|hvac|carpent|maintenance|mechanic|weld|technician.*(?:field|service)|construction|installer",
    r"customer (?:service|support|care|success)|call center|concierge|guest service|member service", r"receptionist|administrative|office (?:manager|assistant|coordinator)|executive assistant|data entry|front desk|clerk",
    r"teacher|tutor|nanny|child ?care|instructor|paraprofessional", r"custodian|janitor|housekeep|cleaner|security (?:guard|officer)|patrol", r"\bnurs|\brn\b|\blpn\b",
    r"medical assistant|\bcna\b|home health aide|caregiver|phlebotom|patient care|dental assistant", r"surg|scrub|sterile process|operating room", r"therap|counselor|social work|behavior(?:al)? (?:health|tech)",
    r"account(?:ant|ing)|bookkeep|payroll|accounts (?:pay|rec)|audit|financ|controller", r"recruit|talent|human resources|\bhr\b|people (?:ops|operations|partner)", r"account executive|sales (?:rep|manager|dev)|business development",
    r"marketing|content|social media|graphic|copywrit|brand", r"cyber|security (?:analyst|engineer|operations)|\bsoc\b|incident response|insider (?:threat|risk)|threat|infosec|information security|grc|safeguard|trust (?:and|&) safety",
    r"help ?desk|desktop|system(?:s)? admin|network (?:admin|engineer|tech)|it support|service desk", r"software|developer|full[- ]stack|front[- ]?end|back[- ]?end", r"data (?:analyst|scien|engineer)|machine learning|business intelligence")]


def title_fit(title, r):
    want = terms(re.sub(SENIOR, " ", re.sub(r"\(.*?\)|\s[-\u2013|,].*", " ", title)))
    if not want:
        return None, ""
    heavy = lambda w: max(.4, weight(w))
    total, best, proof = sum(heavy(w) for w in want), 0, ""
    for b in r["lines"]:
        if b["kind"] == "text" and len(b["text"]) <= 170:
            hit = sum(heavy(w) for w in want & b["terms"]) / total
            if hit > best:
                best, proof = hit, b["text"]
    cover = sum(heavy(w) for w in want & r["terms"]) / total
    score = min(1.0, max(best / .75, cover * .75))
    if score < .6:  # A cashier fits a sales associate job, even though the words differ.
        kin = [p for p in FAMILY if p.search(title)]
        near = next((b["text"] for b in r["lines"] if b["kind"] == "text" and len(b["text"]) <= 170 and any(p.search(b["text"]) for p in kin)), "")
        if near:
            score, proof = .6, near
    return score, proof


def grade(posting, r, title=""):
    """The whole review for one job. posting comes from read_posting, r from read_resume."""
    must = [judge(x, r) for x in posting["must"]]
    nice = [judge(x, r) for x in posting["nice"]]
    duty = [judge(x, r) for x in posting["duty"]]
    role, role_proof = title_fit(title, r)
    parts = {"must": (points(must), 50), "duty": (points(duty), 25), "role": (role, 15), "nice": (points(nice), 10)}
    known = {k: v for k, v in parts.items() if v[0] is not None}
    size = sum(w for _, w in known.values())
    if not [x for x in must + duty if x["status"] != "ask"]:
        return {"score": None, "letter": "", "must": must, "nice": nice, "duty": duty, "parts": {}, "cap": "", "role_proof": ""}
    score = 100 * sum(v * w for v, w in known.values()) / size
    # A missing license, clearance, or most of the years can end an application, whatever else fits.
    cap = ""
    if any(x["why"] == "clearance_no" for x in must):
        score, cap = min(score, 49), "clearance"
    elif any(x["why"] == "years_no" and r["years"] is not None and r["years"] < .6 * x.get("asked", 0) for x in must):
        score, cap = min(score, 59), "years"
    elif any(x["why"] == "license_no" or (x["status"] == "missing" and LICENSE.search(x["text"])) for x in must):
        score, cap = min(score, 59), "license"
    score = round(score)
    letter = "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "D"
    return {"score": score, "letter": letter, "must": must, "nice": nice, "duty": duty, "parts": {k: round(100 * v) for k, (v, _) in known.items()}, "cap": cap, "role_proof": role_proof}


LICENSE = re.compile(r"\b(?:licen[cs]ed?|licensure|registered nurse|\bRN\b|\bLPN\b|\bCDL\b|board certif|bar admission|\bCPA\b|\bBLS\b|\bCST\b|\bCSA\b|\bCSFA\b)", re.I)
WEAK = re.compile(r"^(?:responsible for|duties included?|helped|assisted with|worked on|tasked with|in charge of|participated in)\b", re.I)


def resume_check(text, r):
    """Plain checks on the resume itself. Returns [(code, ok, number)]."""
    items = [b["text"] for b in r["lines"] if b["kind"] == "item"] or [b["text"] for b in r["lines"] if len(b["text"]) > 60]
    words = len(re.findall(r"\w+", text))
    numbers = sum(bool(re.search(r"\d", re.sub(r"\b(?:19|20)\d\d\b|800-\d+|\d+/\d+", "", x))) for x in items)
    long = sum(len(x.split()) > 38 for x in items)
    weak = sum(bool(WEAK.match(x)) for x in items)
    heads = [x for k, x in r["raw"] if k == "head"]
    return [
        ("contact", bool(re.search(r"[\w.+-]+@[\w-]+\.\w+", text)) and bool(re.search(r"\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}", text)), 0),
        ("sections", len(heads) >= 3, len(heads)), ("numbers", numbers >= max(2, len(items) * .2), numbers), ("weak", weak == 0, weak),
        ("long", long <= 2, long), ("length", 200 <= words <= 1100, words), ("dates", len(re.findall(r"\b(?:19|20)\d\d\b", text)) >= 2, 0),
    ]
