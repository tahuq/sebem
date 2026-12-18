"""sebem: inline audit.

Audits ``key = value`` settings in an INI file. FIXABLE: an inline comment
(`` ;`` or `` #`` after the value, outside quotes), which some parsers keep as
part of the value; --apply strips it. WARN: a key before any ``[section]``, or
a key repeated in the same section (case-insensitive). OK otherwise.

>>> strip_inline("port = 80  ; http")
'port = 80'
>>> strip_inline('msg = "a ; b" # c')
'msg = "a ; b"'
>>> strip_inline("url = http://x/#frag")
'url = http://x/#frag'
>>> [(s, k) for _, s, k in audit("a = 1\\n[s]\\nb = 2 ; c\\nB = 3\\nd = 4\\n")]
[('WARN', 'a = 1'), ('FIXABLE', 'b = 2 ; c'), ('WARN', 'B = 3'), ('OK', 'd = 4')]
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "c.ini")
>>> _ = open(p, "w").write("; top\\n[s]\\nx = 1 # one\\ny = 2\\n")
>>> run([p])
[FIXABLE] sebem setting=1 x = 1 # one
[OK] sebem setting=2 y = 2
1
>>> run(["--json", p])
[{"setting": 1, "status": "FIXABLE", "text": "x = 1 # one"}, {"setting": 2, "status": "OK", "text": "y = 2"}]
1
>>> run(["--apply", "--no-output", p])
1
>>> open(p + ".fixed").read()
'; top\\n[s]\\nx = 1\\ny = 2\\n'
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"
USAGE = "usage: sebem [--json] [--from-stdin] [--no-output] [--apply] FILE"


def strip_inline(line):
    """Remove a trailing `` ;`` / `` #`` comment that is not inside quotes."""
    quote = None
    for i, c in enumerate(line):
        if quote:
            quote = None if c == quote else quote
        elif c in "\"'":
            quote = c
        elif c in ";#" and i > 0 and line[i - 1] in " \t":
            return line[:i].rstrip()
    return line


def audit(text):
    """Yield (line_index, status, stripped_line) for each setting, in order."""
    section, seen = None, set()
    for idx, raw in enumerate(text.splitlines()):
        line = raw.strip()
        if not line or line[0] in "#;":
            continue
        if re.match(r"^\[.+\]", line):
            section = line
            seen = set()
            continue
        if "=" not in line and ":" not in line:
            continue
        key = re.split(r"\s*[=:]\s*", line, maxsplit=1)[0].lower()
        if section is None or key in seen:
            status = "WARN"
        elif strip_inline(line) != line:
            status = "FIXABLE"
        else:
            status = "OK"
        seen.add(key)
        yield idx, status, line


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    opts = dict.fromkeys(("--json", "--from-stdin", "--no-output", "--apply"), False)
    paths = []
    for a in argv:
        if a in opts:
            opts[a] = True
        elif a.startswith("--"):
            print("sebem: unknown option " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not opts["--from-stdin"] and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if opts["--from-stdin"] else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("sebem: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    results = list(audit(text))
    lines = text.splitlines()
    findings = [{"setting": n, "status": s, "text": l[:70]} for n, (_, s, l) in enumerate(results, 1)]
    if not opts["--no-output"]:
        if opts["--json"]:
            print(json.dumps(findings))
        else:
            for f in findings:
                print("[%s] sebem setting=%d %s" % (f["status"], f["setting"], f["text"]))
    if opts["--apply"] and not opts["--from-stdin"]:
        for idx, status, _ in results:
            if status == "FIXABLE":
                lines[idx] = strip_inline(lines[idx])
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(l + "\n" for l in lines))
    return 1 if any(s != "OK" for _, s, _ in results) else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
