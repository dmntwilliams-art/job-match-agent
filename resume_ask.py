"""Turn a line from a job posting into a plain question about someone's experience.

"Analyze endpoint telemetry and security logs to identify threats" becomes
"Have you analyzed endpoint telemetry and security logs?"

It returns nothing when a line can't be asked plainly, so nobody gets a pasted line with a Yes button.
"""
import re

BASE = """achieve administer advise advocate analyze answer apply approve arrange assemble assess assign assist attend audit author automate balance bill book calculate care chart check clarify classify clean coach collaborate collect communicate compile complete conduct configure confirm connect construct consult contribute control convert coordinate correct counsel cover craft create cultivate curate customize debug define delegate deliver demonstrate deploy design detect develop diagnose direct discover dispatch dispense display distribute document draft educate engage engineer enforce enhance ensure enter escalate establish estimate evaluate examine execute expand explain facilitate file follow forecast formulate gather generate greet guide handle help hire identify implement improve influence inform inspect install instruct integrate interpret interview investigate launch learn load maintain manage manufacture map measure mentor migrate model monitor move negotiate observe obtain onboard open operate optimize orchestrate order organize outline package participate partner perform pitch place plan position prepare present price prioritize process procure produce program promote prospect prototype provide publish purchase qualify receive recommend reconcile record recruit reduce refine register reinforce repair replace report represent research resolve respond restock review sanitize scale schedule scope screen scrub secure serve service ship simplify solve source specify staff stage standardize sterilize stock streamline strengthen structure submit supervise supply support synthesize test track train transfer translate transport treat triage troubleshoot tune turn update upgrade use utilize validate verify visit work assist raise foster strengthen complete administer lift mix fold pack sort count wash extend accelerate adapt adjust align boost capture compare elevate embed enable encourage explore harden iterate shape steer tailor""".split()
ODD = {
    "build": ("built", "built"), "bring": ("brought", "brought"), "buy": ("bought", "bought"), "choose": ("chose", "chosen"), "cut": ("cut", "cut"), "drive": ("drove", "driven"), "find": ("found", "found"),
    "give": ("gave", "given"), "grow": ("grew", "grown"), "hold": ("held", "held"), "keep": ("kept", "kept"), "lead": ("led", "led"), "make": ("made", "made"), "meet": ("met", "met"), "oversee": ("oversaw", "overseen"),
    "run": ("ran", "run"), "sell": ("sold", "sold"), "set": ("set", "set"), "speak": ("spoke", "spoken"), "take": ("took", "taken"), "teach": ("taught", "taught"), "write": ("wrote", "written"), "troubleshoot": ("troubleshot", "troubleshot"),
    "own": ("owned", "owned"), "leverage": ("used", "used"), "utilize": ("used", "used"), "spearhead": ("led", "led"), "execute": ("carried out", "carried out"), "ensure": ("made sure of", "made sure of"),
}
DOUBLE = {"plan", "ship", "map", "scrub", "submit", "transfer", "debug", "control", "program"}


def rules():
    """Everything the website needs to ask the same questions."""
    return {"verbs": VERBS, "gerunds": GERUNDS, "third": THIRD, "nouns": sorted(NOUNS), "lead": LEAD, "label": LABEL, "years": YEARS, "able": ABLE, "know": KNOW, "experience": EXPERIENCE,
            "record": RECORD, "cut": CUT, "soft": SOFT, "personal": PERSONAL, "ours": OURS, "oddly": ODDLY.pattern}


def forms(v):
    if v in ODD:
        return ODD[v]
    if v.endswith("e"):
        x = v + "d"
    elif re.search(r"[^aeiou]y$", v):
        x = v[:-1] + "ied"
    else:
        x = v + (v[-1] if v in DOUBLE else "") + "ed"
    return x, x


def ing(v):
    if v.endswith("e") and not v.endswith("ee"):
        return v[:-1] + "ing"
    return v + (v[-1] if v in DOUBLE or v in ("run", "set", "cut") else "") + "ing"


# Words that are just as often nouns, so "tests and reports" doesn't get cut in half.
NOUNS = set("""answer approach balance bill book care chart check contact control cover craft design direct display document draft effort engineer file forecast guide handle help interview launch load map measure model monitor move order package partner pitch place plan position present price process produce program project prospect prototype purchase record repair report shape capture research review scale schedule scope screen secure service ship source staff stage stock structure supply support test track train transfer transport treat triage turn update upgrade use visit work audit influence lead set cut run make mix sort count hold meet find""".split())
VERBS = {v: list(forms(v)) for v in [*BASE, *ODD] if v != "ensure"}
GERUNDS = {ing(v): v for v in VERBS}
THIRD = {(v[:-1] + "ies" if re.search(r"[^aeiou]y$", v) else v + ("es" if re.search(r"(?:s|x|ch|sh)$", v) else "s")): v for v in VERBS}

LEAD = r"(?:(?:you(?:.ll| will| have|.ve| are| can)?|the ideal candidate (?:has|will have|is)|we.?re looking for|looking for|candidates? (?:must|should)|must|should|will|be|have|has|to|a|an|the|and|with|at least|a minimum of|minimum(?: of)?|someone (?:who|with)|responsible for|in this role,?|strong(?:ly)?|proven|demonstrated|demonstrates|solid|excellent|exceptional|outstanding|extensive|deep|broad|prior|previous|some|basic|advanced|working|practical|relevant|significant|recent|direct|professional|hands[- ]on|real[- ]world|good|great|proactively|actively|effectively|independently|closely|regularly|accurately|consistently|continuously|successfully|safely|currently|preferred|required|ideally|bonus)[:,]?\s+)+"
LABEL = r"^[A-Z][\w &/,'’-]{2,45}:\s+(?=\S)"
YEARS = r"^(?:\(?\w+\)?\s+)?\(?\d{1,2}\+?\)?\s*(?:\+|plus|or more|(?:-|–|to)\s*\d{1,2}\+?)?\s*(?:years?|yrs?)['’]?\s*(?:of|in|with|as)?\s*"
ABLE = r"^(?:(?:the )?(?:ability|able|aptitude|capacity|willingness|willing)\s+to)\s+"
KNOW = r"^(?:in[- ]depth |thorough |general |technical |conceptual )?(?:knowledge|familiarity|familiar|understanding|proficiency|proficient|fluency|fluent|expertise|expert|exposure|background|skilled|command|grasp|experienced)\s+(?:of|with|in|to|on|using|at)\s+"
EXPERIENCE = r"^(?:[\w/&-]+ ){0,2}?experience\s+(?:with|in|of|using|as|across|within|at|on|\w+ing\b)"
RECORD = r"^(?:track record|history|success)\s+(?:of|in)\s+"
CUT = r"[;:(]|\s[–—-]\s|\. |, (?:including|ensuring|such as|with|while|especially|particularly|ideally|preferably|from|where|e\.g)| (?:to ensure|while|including|such as|in order to|so that|by|across|that|which|who|so you|so we|where|when|as well as|within|through|e\.g|based on|from|for|to|into|between|during|whether|preferred|required|is a|a plus|is required|is preferred) "
SOFT = r"^(?:communication|interpersonal|organi[sz]ation|time management|attention|problem|teamwork|leadership skills|written|verbal|oral|passion|curiosity|self|team player|positive|judgment|work ethic|integrity|ownership|flexib|adaptab|detail|multi|comfort|enthusias|drive to|sense of|attitude|mindset|creativity|bias|humility|empathy|initiative|critical thinking|english)"
# Things anyone would say yes to. They belong in an interview.
PERSONAL = r"(?:work (?:in|well|independently|under|effectively|as|on|with|a |both|across|evening|week|flexible|autonomously|collaboratively|closely)|manage (?:multiple|competing|time|your)|prioriti[sz]e|communicate|learn|multi|think|thrive|stand|lift|travel|adapt|commute|maintain (?:confid|a (?:high|positive))|be|build (?:strong |trust|and maintain )|follow|speak|read|handle multiple|take (?:initiative|direction)|meet (?:deadlines|physical)|sit|walk|perform (?:the|essential|physical))"
OURS = r"\b(?:we|us|we.?re|we.?ll|i|they)\b"


def clip(text, most=88):
    """Shorten to one clear idea, without stopping in the middle of a list."""
    text = text.strip(" .,;:")
    stops = [m.start() for m in re.finditer(CUT, text) if m.start() >= 10]
    early = [s for s in stops if text[s] in ";:(." or text[s:s + 3] in (" – ", " — ", " - ")]
    if early:
        text = text[:early[0]]
    if len(text) > most:
        stops = [s for s in stops if s <= most and s < len(text)]
        commas = [m.start() for m in re.finditer(r",\s", text) if 10 <= m.start() <= most]
        if stops:
            text = text[:stops[-1]]
        elif commas:
            text = text[:commas[-1]]
        else:
            return ""
    text = text.strip(" .,;:")
    # "logs, alerts, and" or "how we" isn't a place to stop.
    for _ in range(3):
        text = re.sub(r"[,\s]+(?:and|or|the|a|an|of|with|in|to|for|on|by|as|at|our|your|other|new|any|all|&)$", "", text, flags=re.I)
    # "tools, scripts" reads better as "tools and scripts".
    bits = text.split(", ")
    if len(bits) > 1 and not re.search(r"\b(?:and|or)\b|&", bits[-1]) and not re.search(r"\b(?:and|or)\b", text):
        text = ", ".join(bits[:-1]) + ("," if len(bits) > 2 else "") + " and " + bits[-1]
    return text


def low(text):
    """Lower the first letter, unless it starts a name or an acronym. Only for the first word of a line."""
    first = text.split(" ")[0]
    return text if re.search(r"[A-Z0-9]", first[1:]) or first in ("I",) else text[0].lower() + text[1:]


def verbs_first(text):
    """Split "design, build, and improve tools" into its verbs and the rest. None if it doesn't start with one."""
    past, done, rest = "", "", text
    joint = ""
    while True:
        m = re.match(r"((?:\w+ly )?)([A-Za-z]+)\b", rest)
        if not m or m.group(2).lower() not in VERBS:
            break
        after = rest[m.end():]
        if done and not re.match(r"\s*(?:,|and\b|or\b|&|/|\s)", after):
            break
        p, d = VERBS[m.group(2).lower()]
        past, done, rest = past + joint + m.group(1).lower() + p, done + joint + m.group(1).lower() + d, after
        j = re.match(r"\s*,\s*(?:and|or|&)\s+|\s*,\s*|\s+(?:and|or|&)\s+|\s*/\s*", rest)
        n = j and re.match(r"(?:\w+ly )?([A-Za-z]+)\b", rest[j.end():])
        if not n or n.group(1).lower() not in VERBS or re.match(r"\s*(?:,|and\b)?\s*$", rest[j.end() + n.end():]):
            break
        joint = {"/": " and "}.get(j.group(0).strip(), re.sub(r"\s+", " ", j.group(0)).replace("&", "and"))
        joint = joint if joint.endswith(" ") else joint + " "
        rest = rest[j.end():]
    if not done:
        return None
    # A second action later in the line ("..., and close deals") would be the wrong tense, so stop before it.
    for m in re.finditer(r"(,)? ?(?:\b(and|or|then|&) )?(?:\w+ly )?([A-Za-z]+)\b", rest):
        w = m.group(3).lower()
        if m.start() > 8 and (m.group(1) or m.group(2)) and ((w in VERBS and (w not in NOUNS or re.match(r" (?:the|a|an|our|your|with|new|on|all|any)\b", rest[m.end():]))) or w in GERUNDS):
            rest = rest[:m.start()]
            break
    return past, done, rest.strip()


# If a question still reads oddly, it's better not to ask it.
ODDLY = re.compile(r"  | -\w|with the ability|track(?:ed)? record|genuine|valuable|is a\b|your (?:leader|skills|portfolio|start|own|career)|ensuring|demonstrated|displayed|attitude|mindset|professionalism|enthusias|skills?(?: and|,)? .*experience\?|platform experience|and experience\?|end to end so|\bsuch an?\b|\bthe [A-Z]\w+(?: \w+)? (?:platform|product|team|app|suite)\b|job knowledge|(?:and|or|the|a|an|of|with|to|for|not|leading|developing|including|using|in|our|you|that|have|be|is|are)\?$|'s\?$|\u2019s\?$|, (?:and )?(?:including )?\w+ing\?$|\b(?:basic math|the platform|the company|the team)\?$", re.I)


def ask(line):
    """Returns (question, start of a resume line) or None."""
    got = _ask(line)
    if not got or ODDLY.search(got[0]) or len(got[0].split()) < 5 or got[0].count("(") != got[0].count(")") or re.search(OURS, got[0], re.I):
        return None
    return got


def _ask(line):
    t = re.sub(r"\s+", " ", line).strip(" .\u2022-*")
    t = re.sub(r"\((?:e\.g|i\.e|or|including|preferred|required|such as)[^)]*\)", "", t)
    t = re.sub(LABEL, "", t)
    for _ in range(3):
        t = re.sub(r"^" + LEAD, "", t, flags=re.I)
        t = re.sub(YEARS, "", t, flags=re.I) if re.match(YEARS, t, re.I) else t
    t = re.sub(r",? (?:is |are )?(?:\ba )?(?:strongly |highly |greatly )?(?:preferred|required|desired|desirable|a plus|nice to have|a must)\b.*$", "", t, flags=re.I)
    if len(t) < 12 or re.search(OURS, t[:60], re.I) or re.match(SOFT, t, re.I) or re.search(r"start date|hire date|days of|not limited|supervision|\bthis (?:role|position|job)\b|\bemployer|equal opportunity", t, re.I):
        return None
    t = re.sub(r"^((?:\w+ly )?)(\w+)\b", lambda m: m.group(1) + THIRD.get(m.group(2).lower(), m.group(2)), t)
    if t.split(" ")[0].lower().rstrip(",") in VERBS:
        t = re.sub(r"((?:,| and| or) (?:\w+ly )?)(\w+s)\b", lambda m: m.group(1) + (THIRD.get(m.group(2), m.group(2)) if THIRD.get(m.group(2)) not in NOUNS else m.group(2)), t[:60]) + t[60:]
    t = re.sub(r"\bour\b", "the", t)
    able = re.match(ABLE, t, re.I)
    if able:
        t = re.sub(r"^\w+ly ", "", t[able.end():])
        if re.match(PERSONAL, t, re.I):
            return None
    if re.match(EXPERIENCE, t, re.I):
        m = re.match(r"^((?:[\w/&-]+ ){0,2}?)experience\s+", t, re.I)
        kind, rest = m.group(1).strip(), t[m.end():]
        if kind:
            kind = re.sub(r"^(?:work|industry|moderate|related|progressive|years?|year|one|similar|equivalent|full|overall|general|applicable|verifiable|of|combined|total) ?", "", kind, flags=re.I).strip()
            kind = low(kind) + " " if kind else ""
            body = clip(re.sub(r"^(?:in|with|of) (?=(?:\w+ly )?\w+ing\b)", "", rest))
            return (f"Do you have {kind}experience {body}?", "") if len(body) >= 8 else None
        rest = re.sub(r"^(?:in|with|of) (?=(?:\w+ly )?\w+ing\b)", "", rest)
        rest = re.sub(r"^\w+ly (?=\w+ing\b)", "", rest)
        body = clip(rest)
        g = re.match(r"([a-z]+ing)\b", rest, re.I)
        if g and g.group(1).lower() == "working":
            body = clip(re.sub(r"^working\s+", "", rest))
            if len(body) < 8 or re.match(r"(?:cross|independent|close|under|both)", body, re.I):
                return None
            return f"Have you worked {body}?", f"Worked {body}, "
        if len(body) < 8:
            return None
        if g and g.group(1).lower() in GERUNDS:
            v = verbs_from_ing(body)
            return (f"Have you {v[1]}?", v[0][0].upper() + v[0][1:] + ", ") if v else (f"Do you have experience {body}?", "")
        return f"Do you have experience {body}?", ("Worked " + body + ", " if re.match(r"with|in|at|across|as", body, re.I) else "")
    m = re.match(KNOW, t, re.I)
    if m:
        body = clip(t[m.end():])
        return (f"Have you worked with {body}?", f"Worked with {body}, ") if len(body) >= 3 and not re.match(r"how\b|the ability|a |\w+ing\b", body, re.I) else None
    m = re.match(RECORD, t, re.I)
    if m:
        v = verbs_from_ing(clip(t[m.end():]))
        return (f"Have you {v[1]}?", v[0][0].upper() + v[0][1:] + ", ") if v else None
    v = verbs_first(t)
    if v:
        past, done, rest = v
        if re.match(r"(?:in|as|to|by|for|and|or|experience|skills?|management|manager)\b", rest, re.I) and not re.match(r"(?:as an? |in (?:the|a) |to (?:customer|client|patient|incident|request|question|call))", rest, re.I):
            return None
        rest = clip(rest, 80)
        if len(rest) < 6:
            return None
        return f"Have you {done} {rest}?", f"{past[0].upper()}{past[1:]} {rest}, "
    v = verbs_from_ing(clip(t))
    if v and v[0].split()[0] not in ("worked",):
        return f"Have you {v[1]}?", v[0][0].upper() + v[0][1:] + ", "
    m = re.match(r"^([\w/&' -]{4,45}?) experience(?:\s.*)?$", t, re.I)
    if m and len(m.group(1).split()) <= 7:
        return f"Do you have {low(m.group(1))} experience?", ""
    return None


def verbs_from_ing(text):
    """"managing and training a team" -> ("managed and trained a team", same as a participle)."""
    m = re.match(r"([A-Za-z]+ing)((?:, [a-z]+ing)*,? (?:and|or|&) [a-z]+ing)?\b\s*(.*)$", text, re.I)
    if not m or m.group(1).lower() not in GERUNDS:
        return None
    heads = m.group(1) + (m.group(2) or "")
    names = [w for w in re.findall(r"[A-Za-z]+ing", heads)]
    if any(w.lower() not in GERUNDS for w in names):
        return None
    rest = re.sub(r",? (?:and|or) (?:\w+ly )?\w+ing\b.*$", "", m.group(3)) if len(m.group(3)) > 40 else m.group(3)
    if len(rest) < 5 or re.search(r",? (?:and|or) (?:\w+ly )?\w+ing (?:the|a|an|\w+s)\b", rest) or re.match(r"(?:and|or|in|to|by)\b", rest):
        return None
    out = []
    for k in (0, 1):
        out.append(re.sub(r"[A-Za-z]+ing", lambda w: VERBS[GERUNDS[w.group(0).lower()]][k], heads).lower() + " " + rest)
    return tuple(out)
