# TxGraffiti Conjecture 15/3 counterexample bundle

This bundle certifies a connected cubic graph $G$ on 50 vertices with

\[
\gamma_e(G)=15<16=i(G).
\]

It is therefore an explicit counterexample to the conjecture that every regular graph satisfies $i(G)\leq\mu^*(G)=\gamma_e(G)$.

Start with [`counterexample_note.md`](counterexample_note.md) or the rendered [`counterexample_note.pdf`](counterexample_note.pdf). The result is computationally rigorous but not yet peer reviewed; the literature search found no prior resolution through 23 July 2026, not a guarantee of priority.

## Fast dependency-free verification

From this directory:

```sh
c++ -std=c++20 -O3 verify_counterexample.cpp -o verify_counterexample
./verify_counterexample
```

Expected final lines:

```text
checked partial assignments: 14348907
forbidden size-at-most-15 witnesses: 0
verified: connected cubic graph, gamma_e=15, i=16
```

The program uses only the C++20 standard library. It reconstructs the graph from the 20 clauses; checks simplicity, cubicity, connectivity, the 15-edge maximal matching, and the explicit independent dominating set of size 16; and exhausts all $3^{15}$ partial assignments for the lower bound $i(G)\geq16$.

A separately written built-in-only Python implementation of the finite lemma is:

```sh
python3 verify_bilateral_deficiency.py \
  --input counterexample.json \
  --output bilateral_replay.json
```

## Direct CNF/LRAT verification

`ids_le15.cnf` directly asserts that the graph has an independent dominating set of size at most 15. It is UNSAT. The supplied LRAT proof is gzip-compressed:

```sh
gzip -dk ids_le15.lrat.gz
python3 check_ordered_rup_lrat.py ids_le15.cnf ids_le15.lrat
```

Expected first line:

```text
ORDERED-RUP LRAT VERIFIED
```

The checker is a small built-in-only Python implementation that rejects RAT steps and verifies every ordered-RUP addition before accepting the final empty clause. `generate_ids_cnf.py` regenerates the CNF from the raw graph.

CaDiCaL 3.0.1 independently regenerated the byte-identical LRAT trace with:

```sh
cadical --plain --lrat --no-binary --checkproof=3 ids_le15.cnf replay.lrat
```

CaDiCaL uses exit status 20 for UNSAT.

## Independent optimization and enumeration audit

If NumPy and SciPy are installed:

```sh
python3 independent_audit.py \
  --input counterexample.json \
  --output independent_audit_replay.json
```

This does not import the construction or main verifier. It parses the raw edge list, solves a generic binary independent-domination MILP with SciPy/HiGHS, and separately examines all $2^{20}$ clause subsets. The recorded run used Python 3.10.15, NumPy 2.2.3, SciPy 1.15.2, and HiGHS 1.8.0; it returned optimum 16 and zero size-at-most-15 completions.

## Contents

| File | Purpose |
|---|---|
| `counterexample_note.md`, `counterexample_note.pdf` | Research note and rendered version |
| `counterexample.json` | Canonical formula, graph edge list, matching, and size-16 witness |
| `verify_counterexample.cpp` | Primary dependency-free exhaustive verifier |
| `verify_bilateral_deficiency.py` | Independent built-in-only $3^{15}$ finite-lemma checker |
| `bilateral_deficiency.json` | Full histogram from that checker |
| `independent_audit.py`, `independent_audit.json` | Raw-edge MILP and $2^{20}$-subset audit |
| `generate_ids_cnf.py`, `ids_le15.cnf`, `ids_le15_mapping.json` | Direct graph-CNF generator, instance, and variable map |
| `check_ordered_rup_lrat.py`, `ids_le15.lrat.gz` | Independent proof checker and compressed LRAT refutation |
| `REPLAY_RECEIPT.md` | Recorded commands and outputs |
| `LITERATURE_AUDIT.md` | Search coverage, provenance, adjacent work, and priority caveat |
| `SHA256SUMS` | Digests for every bundle artifact |

## Important logical caveat

The underlying 15-variable formula is unsatisfiable, but that fact alone does **not** prove $i(G)\geq16$: an independent dominating set may mix literal and clause vertices. The note's bilateral-deficiency lemma, the $2^{20}$ audit, and the full graph CNF all explicitly account for such mixed sets.
