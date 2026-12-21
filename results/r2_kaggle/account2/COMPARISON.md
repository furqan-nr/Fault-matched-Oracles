# Account 2: strict-check agreement, scaling, wide circuits

Python 3.13.18 (venv), Kaggle, 2026-12-21 08:52 UTC

Timing fields are ignored. Counts must be identical to the supervisor's runs.

| Result | Verdict | Detail |
|---|---|---|
| agree_2.6.3.json | DIFFERS | none|accept|TimeoutError|equivalent_up_to_global_phase: None->1; none|accept|accept|equivalent_up_to_global_phase: 922->921; phase|phase|TimeoutError|equivalent_up_to_global_phase: None->1; phase|phase|phase|equivalent_up_to_global_phase: 928->927 |
| agree_2.5.2.json | DIFFERS | no compilation: 14->16; none|accept|accept|equivalent_up_to_global_phase: 920->918; phase|phase|phase|equivalent_up_to_global_phase: 928->926; rz|semantic_or_layout|semantic_or_layout|not_equivalent: 1066->1064; swap|semantic_or_layout|semantic_or_layout|not_equivalent: 1052->1050 |
| agree_2.2.0.json | DIFFERS | none|accept|accept|equivalent_up_to_global_phase: 898->897; none|phase|phase|equivalent_up_to_global_phase: 24->25; phase|accept|accept|equivalent_up_to_global_phase: 1->2; phase|phase|phase|equivalent_up_to_global_phase: 927->926 |
| scale_2.6.3.jsonl (records) | MATCH | 149 vs 149 non-accept records; only here 0, only in supervisor's 0 |
| scale_2.5.2.jsonl (records) | MATCH | 149 vs 149 non-accept records; only here 0, only in supervisor's 0 |
| scale_2.1.2.jsonl (records) | DIFFERS | 150 vs 150 non-accept records; only here 1, only in supervisor's 1 |
| wide_2.1.2.json | MATCH | 20 rows; differing 0 |
| wide_2.2.0.json | DIFFERS | 20 rows; differing 1 |
| wide_2.4.2.json | MATCH | 20 rows; differing 0 |
| wide_2.5.2.json | MATCH | 20 rows; differing 0 |
| wide_2.6.3.json | MATCH | 20 rows; differing 0 |
