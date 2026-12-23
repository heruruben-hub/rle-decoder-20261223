# Split, Strip, Repeat

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/heruruben-hub/rle-decoder-20261223/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/heruruben-hub/rle-decoder-20261223/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

A run-length decoder (`a3b2c1` -> `aaabbc`) built for speed in pure
Python 3.13, standard library only, no imports beyond `os.listdir`.

## Method

Two C-speed `bytes.translate` passes over the input split the work:

1. Letters turned into spaces, then `split()` gives the count digit
   strings (`b"3"`, `b"12"`, ...).
2. Digits and the newline deleted, letters mapped `a-z` -> `0-25`,
   giving a byte string of letter indices.

The runs themselves come from a per-letter cache dict keyed by the
count's **raw digit bytes**: `cache[letter].get(b"12")` returns the
ready-made run `b"aaaaaaaaaaaa"`. Keying by digit bytes keeps `int()`
out of the hot path — benchmarking showed converting ~100k digit
strings with `int()` costs more than the translates, split, lookups
and final `join` combined. Counts 1-16 are pre-cached for every
letter; a larger count is built once via `letter * int(s)` and stored
in the cache, so repeats are dict hits too. One list comprehension
collects the runs, the trailing newline is appended to the list (so
`join` copies the output exactly once), and the result is written to
`/output/<id>.out`.

No `re`, no heavy imports: startup cost is just the interpreter plus
building 26 small dicts.

## Local benchmarks (Python 3.12, in-process, min of repeats)

On the kit's practice inputs (p1: 72k pairs, p2: 100k pairs /
1,000,000 letters), decode-only:

| variant | p1 | p2 |
|---|---|---|
| split/strip + `map(int, ...)` + `letter * count` | ~13.9 ms | ~19.0 ms |
| byte-by-byte Python loop | ~13.1 ms | ~17.7 ms |
| split/strip + list cache by count | ~11.2 ms | ~14.7 ms |
| **this entry (dict cache by digit bytes)** | **~8.2 ms** | **~9.6 ms** |

All six public examples reproduce byte-exactly.
