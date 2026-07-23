#!/usr/bin/env python3
"""Finite certificate for the k=15 formula graph's IDS lower bound.

For a partial assignment alpha, let U(alpha) be its unassigned variables and
T(alpha) the clauses not already satisfied by an assigned literal.  Call alpha
bilateral if, for every x in U, both x and not-x occur in T.

The script exhausts all 3^15 partial assignments and verifies the formula-
specific property

    bilateral(alpha)  ==>  |T(alpha)| >= |U(alpha)| + 1.                 (*)

Why (*) rules out an independent dominating set D of size at most 15 in the
literal-pair/clause graph:

* Let U be the variables whose two literal vertices both lie outside D.
  Independence on each literal-pair edge gives exactly 15-|U| selected
  literal vertices.
* Let T be the selected clause vertices.  Independence says each clause in T
  contains no selected literal; domination says every clause outside T does.
  Thus T=T(alpha), where alpha is specified by the selected literals.
* For x in U, domination of both signed literal vertices forces selected
  clause vertices containing x and not-x.  Thus alpha is bilateral.
* |D|=(15-|U|)+|T|, while (*) gives |T|>|U|, hence |D|>=16.

This is a small exhaustive checker, not a call to a SAT/SMT/MILP solver.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path


def popcount(value: int) -> int:
    """Return the population count, including on Python 3.9."""
    return bin(value).count("1")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input", type=Path, default=Path("work/txg_formula_k15_graph.json")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("work/txg_bilateral_deficiency.json")
    )
    args = parser.parse_args()

    raw = args.input.read_bytes()
    source = json.loads(raw)
    variable_count = int(source["variables"])
    formula = [
        [(int(variable), int(sign)) for variable, sign in clause]
        for clause in source["formula"]
    ]
    clause_count = len(formula)
    if variable_count != 15 or clause_count != 20:
        raise AssertionError("certificate is for the 15-variable, 20-clause instance")

    occurrence_masks = [[0, 0] for _ in range(variable_count)]
    for clause_index, clause in enumerate(formula):
        for variable, sign in clause:
            occurrence_masks[variable][sign] |= 1 << clause_index
    all_clauses = (1 << clause_count) - 1

    all_partial_assignments = 0
    bilateral_assignments = 0
    difference_histogram: collections.Counter[int] = collections.Counter()
    size_histogram: collections.Counter[tuple[int, int]] = collections.Counter()
    minimum_difference = clause_count + 1

    def visit(variable: int, satisfied: int, unassigned: int) -> None:
        nonlocal all_partial_assignments, bilateral_assignments, minimum_difference
        if variable < variable_count:
            # State 1: leave this variable unassigned.
            visit(variable + 1, satisfied, unassigned | (1 << variable))
            # State 2: assign false; clauses containing not-x are satisfied.
            visit(variable + 1, satisfied | occurrence_masks[variable][0], unassigned)
            # State 3: assign true; clauses containing x are satisfied.
            visit(variable + 1, satisfied | occurrence_masks[variable][1], unassigned)
            return

        all_partial_assignments += 1
        remaining = all_clauses ^ satisfied
        for unassigned_variable in range(variable_count):
            if not ((unassigned >> unassigned_variable) & 1):
                continue
            if not (
                remaining & occurrence_masks[unassigned_variable][0]
                and remaining & occurrence_masks[unassigned_variable][1]
            ):
                return

        bilateral_assignments += 1
        number_unassigned = popcount(unassigned)
        number_remaining = popcount(remaining)
        difference = number_remaining - number_unassigned
        minimum_difference = min(minimum_difference, difference)
        difference_histogram[difference] += 1
        size_histogram[(number_unassigned, number_remaining)] += 1

    visit(0, 0, 0)
    if all_partial_assignments != 3**variable_count:
        raise AssertionError("partial-assignment enumeration count mismatch")
    if minimum_difference < 1:
        raise AssertionError("bilateral deficiency property failed")

    certificate = {
        "input": str(args.input),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "variables": variable_count,
        "clauses": clause_count,
        "partial_assignments_checked": all_partial_assignments,
        "bilateral_partial_assignments": bilateral_assignments,
        "minimum_remaining_clauses_minus_unassigned_variables": minimum_difference,
        "difference_histogram": {
            str(difference): count for difference, count in sorted(difference_histogram.items())
        },
        "size_histogram_unassigned_remaining": {
            f"{unassigned},{remaining}": count
            for (unassigned, remaining), count in sorted(size_histogram.items())
        },
        "conclusion": "Every bilateral partial assignment has at least one more remaining clause than unassigned variable; therefore every independent dominating set has size at least 16.",
    }
    args.output.write_text(json.dumps(certificate, indent=2) + "\n")
    print(json.dumps(certificate, indent=2))


if __name__ == "__main__":
    main()
