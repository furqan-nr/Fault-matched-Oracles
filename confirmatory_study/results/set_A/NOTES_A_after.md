# Set A: notes after the runs

## Later notes, 25 December 2026

- The 60 s limit is applied once more in `analyse_A.py`, because compiled code can swallow the alarm. It also covers the RetroQ rows.
- #7793 was run on Kaggle (`ENV_7793_Kaggle.txt`), all others on one machine with two cores.
- RetroQ on #14217 needs about 60 s per circuit. Rows made while other work ran on the machine were set aside (`under_load/`) and made again. 28 circuits before and 10 after the fix finished. RetroQ reported all of them on both builds.
- Arm 2: for #15944 and #17746 only the build before the fix was tested. All old tests pass there, so they cannot detect the fault. For #17274 the Python-only fix was applied to a copy of the build before the fix. One subtest of that file fails on both builds and does not count.
