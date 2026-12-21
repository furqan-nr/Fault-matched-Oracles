# Account 1: search on 2.6.3, plugins, four checks, historical reach

Python 3.13.18 (venv), Kaggle, 2026-12-21 09:06 UTC

Timing fields are ignored. Counts must be identical to the supervisor's runs.

| Result | Verdict | Detail |
|---|---|---|
| pipe_2.6.3_0.jsonl.sum | DIFFERS | accept|blocks: 2367->2363; accept|ctrl: 2330->2326; error|blocks: 31->35; error|ctrl: 62->66 |
| pipe_2.6.3_0.jsonl (records) | DIFFERS | 259 vs 251 non-accept records; only here 8, only in supervisor's 0 |
| single_2.6.3_0.jsonl.sum | DIFFERS | accept|LookaheadSwap: 986->982; accept|OptimizeCliffordT: 833->831; accept|TemplateOptimization: 691->688; error|LookaheadSwap: 6->10; error|OptimizeCliffordT: 167->169; error|TemplateOptimization: None->3 |
| single_2.6.3_0.jsonl (records) | DIFFERS | 2523 vs 2514 non-accept records; only here 9, only in supervisor's 0 |
| pipe_2.0.0_0.jsonl.sum | DIFFERS | accept|blocks: 530->528; accept|ctrl: 555->554; accept|unitary: 585->583; error|blocks: 23->26; error|ctrl: 16->17; error|unitary: 3->5; phase|blocks: 19->18 |
| pipe_2.0.0_0.jsonl (records) | DIFFERS | 470 vs 465 non-accept records; only here 6, only in supervisor's 1 |
| pipe_2.1.2_0.jsonl.sum | DIFFERS | accept|blocks: 567->566; accept|ctrl: 561->560; error|blocks: 12->14; error|ctrl: 11->12; phase|blocks: 20->19 |
| pipe_2.1.2_0.jsonl (records) | DIFFERS | 413 vs 411 non-accept records; only here 3, only in supervisor's 1 |
| pipe_2.2.0_0.jsonl.sum | DIFFERS | accept|blocks: 567->565; accept|ctrl: 574->573; accept|unitary: 579->577; error|blocks: 10->12; error|ctrl: 7->8; phase|unitary: 20->22 |
| pipe_2.2.0_0.jsonl (records) | DIFFERS | 411 vs 406 non-accept records; only here 5, only in supervisor's 0 |
| pipe_2.4.2_0.jsonl.sum | DIFFERS | accept|blocks: 565->563; accept|ctrl: 575->574; accept|unitary: 560->561; error|blocks: 10->12; error|ctrl: 7->8; phase|unitary: 27->26 |
| pipe_2.4.2_0.jsonl (records) | DIFFERS | 215 vs 213 non-accept records; only here 3, only in supervisor's 1 |
| pipe_2.5.2_0.jsonl.sum | DIFFERS | accept|blocks: 588->587; error|blocks: 10->11 |
| pipe_2.5.2_0.jsonl (records) | DIFFERS | 83 vs 82 non-accept records; only here 1, only in supervisor's 0 |
| plugins_2.6.3.json | MATCH | 1761 counted |
| checks4.json | MATCH | 0 counted |
