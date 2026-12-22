# Task 8 protocol: parent/fix builds (written before running them)
For each PR build the merge commit and its first parent from source (Python 3.12, release profile, LTO off) and run the same script on both.
#17163: signfault.py unchanged (reduced 3-qubit example with Hadamard test, 1000 random two-qubit Cliffords, 1000 level-2 circuits).
#16362: BasicSwap output phase against input phase (0.1..0.7) and number of layers. #16402: P(pi)P(pi) through CommutativeCancellation.
#14956, #15943: reduced campaign example. #14180: sqrt(X) under control. #13916: CU with [Control, Inverse] modifiers. 
Expected if the attribution is right: parent shows the fault, fix does not. Any other outcome removes the attribution.
