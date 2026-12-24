# sebem

Small TypeScript command for mx weights across DNS records, written so the output can be committed and diffed.

sebem - mx weights for DNS records, in TypeScript

## More docs

- [Usage](./USAGE.md)
- [Design](./DESIGN.md)
- [Releases](https://github.com/tahuq/sebem/releases)
- [Wiki](https://github.com/tahuq/sebem/wiki)

## Getting it

```sh
npm install github:tahuq/sebem
```

Single file, standard library only. Works on Node 20 or newer.

## Running it

```sh
npx sebem sample.dns
```

From code:

```ts
import { run } from "./index";

process.exitCode = run(["--format ndjson", "sample.dns"]);
```

Exit codes: 0 clean, 1 findings, 2 unreadable input.

## Flags

| Option | Effect |
|---|---|
| `--write` | save a repaired copy as <input>.fixed |
| `--fail-fast` | stop at the first finding |
| `-` | read from stdin |
| `--limit N` | inspect at most N records |

## Motivation

Background. A CNAME cannot coexist with other records at the same name. On top of that, trailing dots make a name absolute; without one it may be completed with a search domain.

## What it catches

- SPF allows at most 10 DNS lookups during evaluation.
- TTLs are cached by resolvers, so lowering one takes effect only after the old TTL.
- Wildcard records do not match names that exist with other types.

## Questions

**Why one file?**
So it can be vendored into a repo and reviewed in a few minutes.

**Is the ordering deterministic?**
Findings are ordered by position, then by rule name.

**How big can inputs be?**
Inputs are processed record by record, so size is bounded by disk, not memory.

**Does it work in pipelines?**
That is the main use. Check the exit code, or parse the ndjson.


## Helping out

Patches with a fixture are easy to merge.

## Notes on DNS records

A CNAME cannot coexist with other records at the same name. Trailing dots make a name absolute; without one it may be completed with a search domain. SPF allows at most 10 DNS lookups during evaluation. TTLs are cached by resolvers, so lowering one takes effect only after the old TTL. Wildcard records do not match names that exist with other types. TXT records longer than 255 bytes are split into several strings.

## Sample output

```
sebem [repair] record #1: a CNAME cannot coexist with other records at the same name
sebem [repair] record #2: trailing dots make a name absolute; without one it may be co
sebem [pass] record #3: SPF allows at most 10 DNS lookups during evaluation
sebem [note] record #4: TTLs are cached by resolvers, so lowering one takes effect o
sebem [repair] record #5: wildcard records do not match names that exist with other ty
sebem [repair] record #6: TXT records longer than 255 bytes are split into several str
sebem [pass] record #7: a CNAME cannot coexist with other records at the same name
sebem [pass] record #8: trailing dots make a name absolute; without one it may be co
```

## Tests

Each rule has a fixture under tests/ and an expected report; the runner diffs them exactly. A fixed bug gets a new fixture.

## Choices made

Flags only, no config file. Strict by default, with flags to loosen. Output is ordered and reproducible.

## History

- main: work in progress.
