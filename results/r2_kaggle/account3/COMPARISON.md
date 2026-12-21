# Account 3: development branch and upstream test suite

Python 3.13.18 (venv), Kaggle, 2026-12-21 10:12 UTC

Timing fields are ignored. Counts must be identical to the supervisor's runs.

| Result | Verdict | Detail |
|---|---|---|
| pipe_main_0.jsonl.sum | DIFFERS | accept|blocks: 2368->2364; accept|ctrl: 2346->2343; error|blocks: 31->35; error|ctrl: 54->57 |
| pipe_main_0.jsonl (records) | DIFFERS | 236 vs 229 non-accept records; only here 7, only in supervisor's 0 |
| single_main_0.jsonl.sum | DIFFERS | accept|LookaheadSwap: 987->985; accept|OptimizeCliffordT: 833->831; accept|TemplateOptimization: 691->690; error|LookaheadSwap: 5->7; error|OptimizeCliffordT: 167->169; error|TemplateOptimization: None->1 |
| single_main_0.jsonl (records) | DIFFERS | 2506 vs 2501 non-accept records; only here 5, only in supervisor's 0 |
| plugins_main.json | MATCH | 1761 counted |
| suite/summary_primary.json | MATCH | 46 passes; differing:  |
