# sebem

Lint-style inline audit checks for INI and config files, implemented in Python with zero dependencies.

Inline audit checks for INI and config files (python, single file, no dependencies)


## Links

- [Releases](https://github.com/tahuq/sebem/releases) and [wiki](https://github.com/tahuq/sebem/wiki)

## The problem

What goes wrong in practice: line continuation with leading whitespace is a Python configparser feature; and separately, keys outside any section are accepted by some parsers and rejected by others.

## Quick start

```sh
python -m sebem sample.ini
```

From code:

```python
from main import run

code = run(["--apply", "sample.ini"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## Checks

- Section names may or may not be case-sensitive.
- Repeated keys either override, append or raise, depending on the library.
- Inline comments after a value are part of the value for some parsers.
- There is no INI standard; every parser picks its own comment and escape rules.

## Setup

```sh
pip install git+https://github.com/tahuq/sebem
```

Zero dependencies; requires Python 3.10 or newer.

## Command-line options

| Option | Effect |
|---|---|
| `--json` | emit a JSON array of findings |
| `--from-stdin` | take input on standard input |
| `--no-output` | only the exit status matters |

## Not supported

Pathological inputs may be slow; correctness wins.

## Reporting issues

Pull requests should add a test that fails before the fix.

## Reference

Line continuation with leading whitespace is a Python configparser feature. Keys outside any section are accepted by some parsers and rejected by others. Section names may or may not be case-sensitive. Repeated keys either override, append or raise, depending on the library. Inline comments after a value are part of the value for some parsers. There is no INI standard; every parser picks its own comment and escape rules.

## Example run

```
[WARN] sebem setting=1 line continuation with leading whitespace is a Python config
[WARN] sebem setting=2 keys outside any section are accepted by some parsers and re
[FIXABLE] sebem setting=3 section names may or may not be case-sensitive
[OK] sebem setting=4 repeated keys either override, append or raise, depending on
[WARN] sebem setting=5 inline comments after a value are part of the value for some
[OK] sebem setting=6 there is no INI standard; every parser picks its own comment
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Results on stdout, errors on stderr. Stable ordering of results. Unclear input is flagged rather than interpreted.

## Releases

- 0.1.0 published as a GitHub release.

## Scope

sebem only handles inline audit for INI and config files. Anything outside that, such as converting formats or fixing unrelated problems, is left to other tools so the output stays small and predictable.
