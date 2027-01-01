# Notes on the run of E-7 (23 December 2026)
- Pilot on the released wheel 2.6.3 with 12 circuits per set. All were accepted, except that BasicSwap refused QuteFuzz programs with several registers. The function `flat` was then added. The pilot rows were deleted. The protocol was hashed after that and before any run on a source build.
- 24 of the 500 QuteFuzz programs are still refused by BasicSwap on both builds (register not named q).
- The two builds of #15943 ran side by side. No row was removed or repeated.
- `triage.py`, `reduce.py` and `extra.py` were written after the run, to explain rejections on fix builds. `reduce.py` ran on 2.6.3, on the fix build of #16402 and on 2.0.0.
- Attribution of the two operator errors: titles of the upstream commits between 2.4.1 and 2.4.2 (#16337) and between 2.5.0 and 2.5.1 (#16599), the first clean releases. The fix commits were not built.
