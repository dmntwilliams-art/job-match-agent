"""Prove that a person's details stay in their session.

Usage: python3 privacy_check.py

Runs the real demo with a made-up resume and skills while recording every web request
and every file it writes. Fails if any made-up detail leaves, if it contacts a site that
isn't on the list, or if it writes a file it shouldn't.
"""
import builtins
import io
import json
import os
import re
import sys
import tempfile
import types
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ALLOWED = {
    "boards-api.greenhouse.io", "api.lever.co", "api.ashbyhq.com", "www.workable.com",
    "apply.workable.com", "api.smartrecruiters.com", "raw.githubusercontent.com",  # The last one holds the saved federal jobs.
}
MARKERS = ["Zebulon Quixworth", "zq.private@example.com", "555-0142", "Quixworth Labs", "zzskillzz", "37"]
RESUME = (
    "Zebulon Quixworth zq.private@example.com 555-0142 worked at Quixworth Labs. "
    "Security analyst with 37 years of experience in security operations and incident response. "
    "Skills: Splunk, Python, Security+, digital forensics, insider threat."
).encode()


def set_values(code, **values):
    for name, value in values.items():
        code, changed = re.subn(rf"(?m)^{name} = .*? #@param", f"{name} = {value!r} #@param", code)
        assert changed == 1, name
    return code


def main():
    sys.path.insert(0, HERE)
    requests, writes, saved = [], [], io.StringIO()
    real_open, real_urlopen = builtins.open, urllib.request.urlopen

    def watch_url(request, *args, **kwargs):
        full = request if isinstance(request, str) else request.full_url
        body = None if isinstance(request, str) else request.data
        headers = {} if isinstance(request, str) else dict(request.header_items())
        requests.append((full, body, headers))
        return real_urlopen(request, *args, **kwargs)

    def watch_open(file, mode="r", *args, **kwargs):
        if any(c in mode for c in "wax+"):
            writes.append(str(file))
        return real_open(file, mode, *args, **kwargs)

    with tempfile.TemporaryDirectory() as folder:
        os.chdir(folder)
        colab = types.ModuleType("google.colab")

        def upload():
            with real_open("resume.txt", "wb") as f:
                f.write(RESUME)
            return {"resume.txt": bytes(RESUME)}

        colab.files = types.SimpleNamespace(upload=upload)
        display = types.ModuleType("IPython.display")
        display.HTML, display.display = (lambda x: x), saved.write
        sys.modules.update({
            "google": types.ModuleType("google"), "google.colab": colab,
            "IPython": types.ModuleType("IPython"), "IPython.display": display,
        })
        with real_open(os.path.join(HERE, "try_it.ipynb"), encoding="utf-8") as f:
            cells = json.load(f)["cells"]
        code = "".join(cells[1]["source"])
        # Use this copy of the project and skip the download from GitHub.
        code = code[:code.index("PROJECT = ")] + code[code.index("import demo"):]
        code = set_values(code, Use_my_resume=True, What_job_do_you_want="Cybersecurity")
        extra = set_values("".join(cells[4]["source"]), My_skills="zzskillzz, Splunk", Security_clearance="Secret")
        more = "".join(cells[2]["source"])
        step_two = set_values("".join(cells[3]["source"]), Job_number=1)
        erase = set_values("".join(cells[5]["source"]), Yes_erase_it=True)
        builtins.open, urllib.request.urlopen = watch_open, watch_url
        space = {}
        try:
            exec(code, space)
            exec(extra, space)
            exec(more, space)
            exec(step_two, space)
        finally:
            builtins.open, urllib.request.urlopen = real_open, real_urlopen
        left_behind = os.listdir(".")
        kept = json.dumps(space["demo"].session["resume"])
        exec(erase, space)
        os.chdir(HERE)

    problems = []
    for full, body, headers in requests:
        host = urllib.parse.urlsplit(full).hostname
        if host not in ALLOWED:
            problems.append(f"contacted {host}")
        if body:
            problems.append(f"sent data to {host}")
        everything = urllib.parse.unquote(full) + str(headers)
        problems += [f"sent {m!r} to {host}" for m in MARKERS[:-1] if m.lower() in everything.lower()]
    problems += [f"wrote {w}" for w in writes]
    problems += [f"left {x} on disk" for x in left_behind]
    problems += [f"kept {m!r} from the resume" for m in MARKERS[:4] if m in kept]
    problems += [f"still holds {k} after erasing" for k in ("resume", "jobs", "basics") if space["demo"].session[k]]

    print(f"\nWatched {len(requests)} web requests to {len({urllib.parse.urlsplit(r[0]).hostname for r in requests})} job sites.")
    print(f"Files written: {len(writes)}. Left on disk: {len(left_behind)}.")
    if problems:
        sys.exit("FAILED:\n" + "\n".join(sorted(set(problems))))
    print("PASSED: nothing personal left the session, and nothing was saved.")


if __name__ == "__main__":
    main()
