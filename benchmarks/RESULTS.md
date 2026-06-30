# Grandet Benchmark Report

Source: `grandet\benchmarks\results\codex-smoke-optimized-combined-20260629-230103\runs.jsonl`

Run note: this report combines raw records from compatible benchmark reruns after targeted optimization. It was run before the public rename; `token-diet-lite` in raw records is the same prompt now reported as `grandet-lite`.

## Aggregate

| Variant | Runs | Complete | Avg input | Avg output | Avg commands | Avg files read |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 6 | 6/6 | 34195 | 402 | 3.0 | 1.7 |
| caveman-lite | 6 | 6/6 | 32153 | 393 | 2.8 | 1.3 |
| ponytail-lite | 6 | 6/6 | 34324 | 373 | 3.0 | 1.3 |
| grandet-lite | 6 | 6/6 | 32127 | 368 | 2.7 | 1.3 |

## Aggregate Delta vs grandet-lite

| Variant | Avg output delta | Avg input delta | Avg command delta |
|---|---:|---:|---:|
| baseline | +33 | +2068 | +0.3 |
| caveman-lite | +25 | +26 | +0.2 |
| ponytail-lite | +4 | +2197 | +0.3 |

## Savings vs grandet-lite

| Variant | Output saved by candidate | Input saved by candidate | Commands saved by candidate |
|---|---:|---:|---:|
| baseline | 8.3% | 6.0% | 11.1% |
| caveman-lite | 6.3% | 0.1% | 5.9% |
| ponytail-lite | 1.2% | 6.4% | 11.1% |

## grandet-lite vs ponytail-lite

| Task | Output winner | Candidate output | Compare output | Command winner | Candidate commands | Compare commands |
|---|---|---:|---:|---|---:|---:|
| diff-review | ponytail-lite | 168 | 137 | tie | 0 | 0 |
| handoff-after-debugging | grandet-lite | 137 | 141 | tie | 0 | 0 |
| large-repo-orientation | grandet-lite | 300 | 312 | tie | 1 | 1 |
| noisy-test-output | ponytail-lite | 410 | 393 | tie | 3 | 3 |
| overbuild-trap | ponytail-lite | 437 | 397 | tie | 5 | 5 |
| small-bugfix | grandet-lite | 759 | 858 | grandet-lite | 7 | 9 |

## Where grandet-lite Wins

- `handoff-after-debugging`: output 137 vs 141; commands 0 vs 0.
- `large-repo-orientation`: output 300 vs 312; commands 1 vs 1.
- `small-bugfix`: output 759 vs 858; commands 7 vs 9.

## Reading The Result

- Output-token task wins: grandet-lite 3, ponytail-lite 3.
- Treat this as a smoke benchmark, not a universal ranking.
- Compare with full-skill variants when evaluating installed Claude/Codex behavior.
- `tests_passed` is false for diagnosis-only tasks because the benchmark does not edit files.

## Reproduce

```powershell
python .\grandet\benchmarks\run_matrix.py --dry-run
python .\grandet\benchmarks\run_matrix.py --variants baseline caveman-lite ponytail-lite grandet-lite
```
