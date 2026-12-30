"""A small search language for job titles, so people don't have to type every word.

  soc analyst, incident response   either one (a comma means OR)
  analy*                           analyst, analysts, analytics
  (soc OR cyber*) analyst          grouping
  security NOT manager             leave something out (-manager works too)
  "data center"                    those words together, in that order
  sre, sysadmin, ir                common short forms are understood
"""
import re

# Short forms people type, and what employers write. The short form itself always counts.
SHORT_FORMS = {
    "soc": ["security operations"], "ir": ["incident response"], "dfir": ["digital forensics", "incident response"],
    "cti": ["threat intelligence"], "ti": ["threat intelligence"], "vm": ["vulnerability management"],
    "infosec": ["information security"], "appsec": ["application security"], "netsec": ["network security"],
    "cyber": ["cybersecurity", "cyber security"], "sec": ["security"], "isso": ["information system* security officer"],
    "issm": ["information system* security manager"], "isse": ["information system* security engineer"],
    "grc": ["governance risk", "risk and compliance"], "iam": ["identity and access", "identity access", "identity"],
    "pentest": ["penetration test*"], "pentester": ["penetration test*"], "pen test": ["penetration test*"],
    "ciso": ["chief information security officer"], "t&s": ["trust and safety", "trust & safety"], "dlp": ["data loss prevention"],
    "sysadmin": ["system* administrator"], "netadmin": ["network administrator"], "admin": ["administrator"],
    "dba": ["database administrator"], "sre": ["site reliability"], "swe": ["software engineer*"], "dev": ["developer"],
    "eng": ["engineer", "engineering"], "fe": ["front end", "frontend"], "be": ["back end", "backend"],
    "fullstack": ["full stack"], "qa": ["quality assurance"], "sdet": ["test engineer"], "devsecops": ["devops security"],
    "ml": ["machine learning"], "ai": ["artificial intelligence"], "nlp": ["natural language"], "bi": ["business intelligence"],
    "ba": ["business analyst"], "pm": ["project manager", "program manager", "product manager"], "tpm": ["technical program manager"],
    "helpdesk": ["help desk", "service desk"], "noc": ["network operations"], "it": ["information technology"],
    "sr": ["senior"], "jr": ["junior"], "mgr": ["manager"], "asst": ["assistant"], "assoc": ["associate"], "coord": ["coordinator"],
    "hr": ["human resources"], "acct": ["accountant", "account"], "ops": ["operations"], "infra": ["infrastructure"],
    "ae": ["account executive"], "sdr": ["sales development representative*"], "bdr": ["business development representative*"],
    "csm": ["customer success manager"], "hrbp": ["hr business partner", "human resource* business partner", "people partner"],
    "ap": ["accounts payable"], "ar": ["accounts receivable"], "pr": ["public relations", "communications"],
}
TOKEN = re.compile(r'"([^"]*)"|([(),|&])|([^\s(),|&"]+(?:&[^\s(),|&"]+)?)')


def word_pattern(word):
    """One word. A star matches any ending (or beginning), and a plain word also matches its plural."""
    core = re.escape(word).replace(r"\*", r"[\w+#.-]*")
    plural = "" if "*" in word or not word[-1:].isalpha() else "(?:e?s)?"
    return rf"(?<!\w){core}{plural}(?!\w)"


def phrase_pattern(phrase):
    return r"[\s\-/,]+".join(word_pattern(w) for w in phrase.split())


def found(phrase, text):
    return bool(re.search(phrase_pattern(phrase), text, re.I))


def term_found(term, text):
    return any(found(p, text) for p in [term, *SHORT_FORMS.get(term.lower(), [])])


KINDS = set(
    "ai soc cyber cybersecurity security sec data it cloud network ml grc risk fraud threat privacy compliance policy "
    "business financial finance software systems infosec appsec dfir ir cti bi legal marketing operations ops hr".split()
)
ROLES = set(
    "analyst engineer manager specialist administrator admin architect consultant developer scientist investigator "
    "technician lead director coordinator associate officer auditor assessor".split()
)


def share_role(query):
    """Read "ai, soc, cyber analyst" the way people mean it: three kinds of analyst."""
    parts = [p.strip() for p in query.split(",") if p.strip()]
    if len(parts) < 2 or re.search(r'["()*|&]|\b(?:and|or|not)\b', query, re.I):
        return query
    last = parts[-1].split()
    role = last[-1].lower()
    role = role[:-1] if role.endswith("s") else role
    if len(last) != 2 or role not in ROLES or last[0].lower() not in KINDS:
        return query
    return ", ".join(f"{p} {last[-1]}" if p.lower() in KINDS else p for p in parts)


def tokenize(query):
    query = query.replace("\u201c", '"').replace("\u201d", '"')
    if query.count('"') % 2:
        query = query.replace('"', " ")
    tokens = []
    for quoted, symbol, word in TOKEN.findall(query):
        if quoted.strip():
            tokens.append(("phrase", quoted.strip()))
        elif symbol:
            tokens.append({",": ("OR",), "|": ("OR",), "&": ("AND",), "(": ("(",), ")": (")",)}[symbol])
        elif word.upper() in ("AND", "OR", "NOT"):
            tokens.append((word.upper(),))
        elif word and word.strip("*-"):
            if word.startswith("-"):
                tokens.append(("NOT",))
                word = word[1:]
            tokens.append(("term", word))
    return tokens


def parse(query):
    """Turn a query into a function that checks one title. Returns None for an empty query.

    It never raises on messy typing. Stray operators and brackets are ignored.
    """
    tokens, at = tokenize(query), 0

    def peek():
        return tokens[at][0] if at < len(tokens) else None

    def one():
        nonlocal at
        kind = peek()
        if kind == "NOT":
            at += 1
            inside = one()
            return (lambda t: not inside(t)) if inside else None
        if kind == "(":
            at += 1
            inside = any_of()
            if peek() == ")":
                at += 1
            return inside
        if kind in ("term", "phrase"):
            value = tokens[at][1]
            at += 1
            return (lambda t: found(value, t)) if kind == "phrase" else (lambda t: term_found(value, t))
        return None

    def all_of():
        nonlocal at
        parts = []
        while peek() not in (None, "OR", ")"):
            if peek() == "AND":
                at += 1
                continue
            part = one()
            if part:
                parts.append(part)
        return (lambda t: all(p(t) for p in parts)) if parts else None

    def any_of():
        nonlocal at
        options = [all_of()]
        while peek() == "OR":
            at += 1
            options.append(all_of())
        options = [o for o in options if o]
        return (lambda t: any(o(t) for o in options)) if options else None

    result = []
    while at < len(tokens):
        part = any_of()
        if part:
            result.append(part)
        if peek() == ")":  # A closing bracket with no opening one.
            at += 1
    return (lambda t: all(p(t) for p in result)) if result else None
