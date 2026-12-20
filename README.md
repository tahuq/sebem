# sebem

Lint-style inline audit checks for INI and config files, implemented in Python with zero dependencies.

Inline audit checks for INI and config files (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about inline audit
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/sebem/releases) and [wiki](https://github.com/tahuq/sebem/wiki)

## Quick start

```sh
python3 src/main.py app.ini
```

From code:

```python
from main import run

code = run(["--apply", "sample.ini"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## The problem

Edge cases drive this project. There is no INI standard, and the clearest example is the inline comment. In `port = 8080 ; default http port`, Python's configparser keeps the comment unless you configure it otherwise, while many other parsers strip it. The same file then gives `8080` in one program and `8080 ; default http port` in another.

sebem reads an INI file and audits each setting for inline comments, keys outside any section, and repeated keys.

## Setup

```sh
pip install git+https://github.com/tahuq/sebem
```

Zero dependencies; requires Python 3.10 or newer. The tool is the single file `src/main.py`.

## Input

Sections are `[name]` lines. A setting is a `key = value` (or `key: value`) line. Blank lines and lines starting with `;` or `#` are comments and are not counted. Settings are numbered from 1 as `setting=N`.

```ini
; application settings
debug = true
[server]
port = 8080   ; default http port
host = example.test # public name
url = http://example.test/#home
motto = "keep ; going" ; quoted
Port = 9090
[paths]
root = /srv
```

```sh
python3 src/main.py app.ini
```

```text
[WARN] sebem setting=1 debug = true
[FIXABLE] sebem setting=2 port = 8080   ; default http port
[FIXABLE] sebem setting=3 host = example.test # public name
[OK] sebem setting=4 url = http://example.test/#home
[FIXABLE] sebem setting=5 motto = "keep ; going" ; quoted
[WARN] sebem setting=6 Port = 9090
[OK] sebem setting=7 root = /srv
```

The exit status is 1. Each line shows the setting as written, cut to 70 characters.

## Checks

- `OK`: the setting is in a section, its key is new in that section, and the value has no inline comment.
- `FIXABLE`: the value ends in an inline comment. A comment starts at a `;` or `#` that follows a space or tab and is outside quotes. `--apply` removes it, along with the whitespace before it.
- `WARN`: the key appears before any section header (as `debug` does above), or the same key, ignoring case, was already set in the current section (`Port` after `port`). sebem will not choose between duplicates for you.

A `#` or `;` that is not preceded by whitespace, as in `http://example.test/#home`, is part of the value, and a marker inside single or double quotes is too, as in the `motto` line, where only the trailing `; quoted` is a comment.

## Command-line options

| Option | Effect |
|---|---|
| `--json` | emit a JSON array of findings |
| `--from-stdin` | take input on standard input |
| `--no-output` | only the exit status matters |
| `--apply` | write fixes to a new file |

An unknown `--` option exits with 2.

### JSON output

```sh
python3 src/main.py --json clean.ini
```

```text
[{"setting": 1, "status": "OK", "text": "x = 1"}]
```

Each element has `setting`, `status` and `text`. With `--json` the line-per-setting report is not printed.

### Applying fixes

```sh
python3 src/main.py --apply --no-output app.ini
diff app.ini app.ini.fixed
```

```diff
4,5c4,5
< port = 8080   ; default http port
< host = example.test # public name
---
> port = 8080
> host = example.test
7c7
< motto = "keep ; going" ; quoted
---
> motto = "keep ; going"
```

The copy is `app.ini.fixed`. Only the `FIXABLE` lines change, and everything else, comments and blank lines included, is kept as it was. `WARN` lines are not touched. The original is never modified.

## Reading from standard input

```sh
cat pipe.ini | python3 src/main.py --from-stdin
```

```text
[FIXABLE] sebem setting=1 x = 1 ; one
```

`--apply` has no effect for standard input.

## Using it from code

`strip_inline(line)` removes an inline comment from one line, `audit(text)` yields `(line_index, status, line)` for every setting, and `run(argv)` returns the exit status without exiting.

```python
from main import strip_inline

print(strip_inline("port = 8080   ; default http port"))
```

```text
port = 8080
```

## In CI

```sh
python3 src/main.py --no-output config/app.ini || { echo "config/app.ini needs attention" >&2; exit 1; }
```

A file with nothing to report:

```text
[OK] sebem setting=1 x = 1
```

## Edge cases

```ini
[a]
name: alpha<TAB># tab before comment
name = beta
[b]
name = gamma
flag=on;nospace
quote = 'it ; works'
```

```text
[FIXABLE] sebem setting=1 name: alpha	# tab before comment
[WARN] sebem setting=2 name = beta
[OK] sebem setting=3 name = gamma
[OK] sebem setting=4 flag=on;nospace
[OK] sebem setting=5 quote = 'it ; works'
```

- The colon form `key: value` is read like `=`, and a tab before the comment marker counts as whitespace.
- The second `name` in `[a]` is a duplicate. The `name` in `[b]` is not, because the set of seen keys starts again at each section header.
- `flag=on;nospace` has no whitespace before the `;`, so the semicolon is part of the value, exactly as many parsers read it.
- Single quotes protect a marker just like double quotes.
- An empty file, or one with only comments, prints nothing and returns 0.

## Why duplicates are warnings

Some parsers keep the first value, some keep the last, some raise an error and some collect all of them. A file with a repeated key therefore means different things to different programs, so sebem only points at it and leaves the choice to you. The same reasoning applies to keys outside any section: strict parsers reject them and lenient ones put them in a default section.

## A typical workflow

1. Run `python3 src/main.py app.ini` and read the report.
2. Fix every `WARN` by hand: move stray keys under a section and decide which duplicate wins.
3. Run with `--apply` to get `app.ini.fixed`, with inline comments removed from the values.
4. Compare the copy with the original using `diff`, then replace the original once you are happy with it.
5. Run again until the status is 0.

Moving the removed comments onto their own lines above the setting is a manual step: sebem deletes them in the copy rather than relocating them, so keep the original until you have saved any comments you want to retain.

## Scope

sebem only handles inline audit for INI and config files. Anything outside that, such as converting formats or fixing unrelated problems, is left to other tools so the output stays small and predictable.

## Not supported

Pathological inputs may be slow; correctness wins. sebem does not interpret escapes or line continuations, does not resolve `%(name)s` interpolation, and does not validate values. Multi-line values, where continuation lines start with whitespace, are not joined: such a continuation is read as its own line if it contains `=` or `:`.

## Troubleshooting

An unreadable file is reported on standard error with status 2:

```text
sebem: cannot read input: [Errno 2] No such file or directory: 'gone.ini'
```

If a line you expected is missing from the report, check that it is not a comment: lines that begin with `;` or `#`, after whitespace, are skipped.

## Return codes

| Code | Meaning |
|---|---|
| 0 | nothing was found |
| 1 | at least one setting is `WARN` or `FIXABLE` |
| 2 | the input could not be read, or an option is unknown |

`--apply` does not change the code, so a run that wrote a corrected copy still returns 1.

## How it is tested

The file has doctests:

```sh
python3 -m doctest src/main.py
```

No output means they passed.

## Reporting issues

Pull requests should add a test that fails before the fix.

## Principles

Results on stdout, errors on stderr. Stable ordering of results. Unclear input is flagged rather than interpreted.

## Releases

- 0.1.0 published as a GitHub release.
