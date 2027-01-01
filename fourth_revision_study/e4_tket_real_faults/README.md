E-4 results: five of the seven fixes were replayed on two wheels each (`e4.jsonl`).
#2072: before the fix output equivalence, strict equality and the probe all reject the result, after it all accept. The label "output-invisible" holds only for a check that ignores the implicit wire permutation.
#945: exception before the fix. #1632 (operation groups lost), #1441 (classical bits removed), #861 (classical expression not renamed): every operator check accepts, before and after; only reading the field shows the fault.
Not replayed: #285, because the changed module is in no wheel before the fix; #146, because the changed constructor has no Python interface in 0.17.0 and 0.18.0, and the one pass that uses it gives a correct result in both.
No replayed tket fault was seen by strict equality or the probe and missed by output equivalence.
Debugging note: the triggers for #285 and #146 were rewritten twice before this run because the first forms did not load in those versions.
