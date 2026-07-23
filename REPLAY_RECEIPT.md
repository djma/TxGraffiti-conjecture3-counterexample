# Verification receipt

Recorded on 23 July 2026 in the Codex workspace.

## Standalone C++20 verifier

```text
$ clang++ -std=c++20 -O3 verify_counterexample.cpp -o verify_counterexample
$ ./verify_counterexample
t  states  cover-complete  min-unhit  unhit<=t  violations
0 32768 32768 1 0 0
1 245760 68864 2 9184 0
2 860160 105066 3 109322 0
3 1863680 131296 4 436873 0
4 2795520 141302 5 918635 0
5 3075072 134321 6 1212376 0
6 2562560 114282 7 1091683 0
7 1647360 87592 8 693791 0
8 823680 60260 9 310007 0
9 320320 36402 10 91424 0
10 96096 18335 11 14456 0
11 21840 7151 12 0 0
12 3640 1967 14 0 0
13 420 338 16 0 0
14 30 30 18 0 0
15 1 1 20 0 0
checked partial assignments: 14348907
forbidden size-at-most-15 witnesses: 0
verified: connected cubic graph, gamma_e=15, i=16
```

## Built-in-only Python finite-lemma checker

```text
partial_assignments_checked=14348907
bilateral_partial_assignments=939975
minimum_remaining_clauses_minus_unassigned_variables=1
difference_histogram={1: 101540, 2: 455099, 3: 318306, 4: 61402, 5: 3597, 6: 31}
```

The full output is in `bilateral_deficiency.json`.

## Independent raw-edge audit

```text
n=50
edge_count=75
degree_histogram={3: 50}
connected=true
reconstructed_edges_equal_json=true
formula_satisfying_assignments=0
MILP status=optimal
MILP rounded_optimum=16
MILP witness=[0,4,7,9,12,14,18,20,23,24,29,32,33,37,40,41]
clause_subsets_examined=1048576
completion_trials=377947
successful_completions=0
versions: Python 3.10.15, NumPy 2.2.3, SciPy 1.15.2, HiGHS 1.8.0
```

The full output is in `independent_audit.json`.

## Independent ordered-RUP replay of the direct graph CNF

```text
$ python3 check_ordered_rup_lrat.py ids_le15.cnf ids_le15.lrat
ORDERED-RUP LRAT VERIFIED
cnf_sha256=62f4846e7158241a0ee65e845c032466fad0399b1c8b90c23806d3e09199a107
lrat_sha256=2e3c7ae3f9aa71ae911495c54cb4f1f2119ea3e82c005a53f5bcc5acec74e446
variables=850
original_clauses=1695
additions=68963
deletion_steps=651
final_addition_id=70658
empty_clauses=1
```

## CaDiCaL replay

Command:

```text
cadical --plain --lrat --no-binary --checkproof=3 ids_le15.cnf replay.lrat
```

Relevant output:

```text
CaDiCaL Version 3.0.1
found 'p cnf 850 1695' header
LRAT 68963 added clauses
LRAT 18304679 bytes
s UNSATISFIABLE
```

The replayed LRAT was byte-identical to the archived trace.
