# Grandet Benchmark Report

Source: `grandet\benchmarks\results\codex-smoke-20260630-115439\runs.jsonl`

Run note: this benchmark was run before the public rename; `token-diet` in raw records is the same skill now published as `grandet`.

## Aggregate

| Variant | Runs | Complete | Avg input | Avg output | Avg commands | Avg files read |
|---|---:|---:|---:|---:|---:|---:|
| caveman | 6 | 5/6 | 32690 | 395 | 2.0 | 1.2 |
| ponytail | 6 | 4/6 | 31340 | 421 | 1.8 | 0.8 |
| grandet | 6 | 6/6 | 33014 | 288 | 2.0 | 1.3 |

## Aggregate Delta vs grandet

| Variant | Avg output delta | Avg input delta | Avg command delta |
|---|---:|---:|---:|
| caveman | +107 | -323 | +0.0 |
| ponytail | +133 | -1673 | -0.2 |

## Savings vs grandet

| Variant | Output saved by candidate | Input saved by candidate | Commands saved by candidate |
|---|---:|---:|---:|
| caveman | 27.0% | -1.0% | 0.0% |
| ponytail | 31.5% | -5.3% | -9.1% |

## grandet vs ponytail

| Task | Output winner | Candidate output | Compare output | Command winner | Candidate commands | Compare commands |
|---|---|---:|---:|---|---:|---:|
| diff-review | grandet | 163 | 343 | tie | 0 | 0 |
| handoff-after-debugging | grandet | 146 | 167 | tie | 0 | 0 |
| large-repo-orientation | grandet | 258 | 262 | tie | 1 | 1 |
| noisy-test-output | ponytail | 471 | 403 | ponytail | 5 | 3 |
| overbuild-trap | grandet | 361 | 534 | ponytail | 3 | 0 |
| small-bugfix | grandet | 331 | 817 | grandet | 3 | 7 |

## Where grandet Wins

- `diff-review`: output 163 vs 343; commands 0 vs 0.
- `handoff-after-debugging`: output 146 vs 167; commands 0 vs 0.
- `large-repo-orientation`: output 258 vs 262; commands 1 vs 1.
- `overbuild-trap`: output 361 vs 534; commands 3 vs 0.
- `small-bugfix`: output 331 vs 817; commands 3 vs 7.

## Reading The Result

- Output-token task wins: grandet 5, ponytail 1.
- Treat this as a smoke benchmark, not a universal ranking.
- Compare with full-skill variants when evaluating installed Claude/Codex behavior.
- `tests_passed` is false for diagnosis-only tasks because the benchmark does not edit files.

## Reproduce

```powershell
python .\grandet\benchmarks\run_matrix.py --full-skill --dry-run
python .\grandet\benchmarks\run_matrix.py --full-skill
```
