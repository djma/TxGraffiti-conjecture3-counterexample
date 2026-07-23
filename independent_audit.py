#!/usr/bin/env python3
"""Independent audit of the 50-vertex TxGraffiti candidate.

This deliberately does not import the Z3 construction/search code.  It
checks the JSON edge list directly, solves independent domination as a binary
MILP with SciPy/HiGHS, and exhausts the smaller clause-subset formulation.
"""

from __future__ import annotations

import argparse
import collections
import json
import platform
import time
from pathlib import Path

import numpy as np
import scipy
import scipy.optimize._highspy._core as highs_core
from scipy.optimize import Bounds, LinearConstraint, milp


def popcount(value: int) -> int:
    """Return the population count, including on Python 3.9."""
    return bin(value).count("1")


def verify_independent_dominating_set(
    n: int, edges: list[tuple[int, int]], chosen: list[int]
) -> None:
    selected = set(chosen)
    adjacency = [set() for _ in range(n)]
    for u, v in edges:
        adjacency[u].add(v)
        adjacency[v].add(u)
        if u in selected and v in selected:
            raise AssertionError("MILP witness is not independent")
    if any(v not in selected and not (adjacency[v] & selected) for v in range(n)):
        raise AssertionError("MILP witness is not dominating")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input", type=Path, default=Path("work/txg_formula_k15_graph.json")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("work/txg_k15_independent_audit.json")
    )
    args = parser.parse_args()
    started = time.time()

    payload = json.loads(args.input.read_text())
    n = int(payload["n"])
    k = int(payload["variables"])
    formula = [
        [(int(variable), int(sign)) for variable, sign in clause]
        for clause in payload["formula"]
    ]
    edges = [tuple(map(int, edge)) for edge in payload["edges"]]

    if len(edges) != len(set(edges)):
        raise AssertionError("edge list has duplicates")
    if any(not (0 <= u < v < n) for u, v in edges):
        raise AssertionError("edge endpoint/order failure")
    adjacency = [set() for _ in range(n)]
    degrees = [0] * n
    for u, v in edges:
        adjacency[u].add(v)
        adjacency[v].add(u)
        degrees[u] += 1
        degrees[v] += 1

    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adjacency[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)

    occurrences = collections.Counter(literal for clause in formula for literal in clause)
    rebuilt = {(2 * variable, 2 * variable + 1) for variable in range(k)}
    for clause_vertex, clause in enumerate(formula, start=2 * k):
        for variable, sign in clause:
            rebuilt.add(tuple(sorted((clause_vertex, 2 * variable + sign))))

    satisfying_assignments = 0
    for assignment in range(1 << k):
        satisfying_assignments += all(
            any(((assignment >> variable) & 1) == sign for variable, sign in clause)
            for clause in formula
        )

    # Independent MILP: one binary variable per graph vertex.  Edge rows impose
    # independence; closed-neighborhood rows impose domination.
    rows: list[np.ndarray] = []
    lower: list[float] = []
    upper: list[float] = []
    for u, v in edges:
        row = np.zeros(n)
        row[u] = row[v] = 1
        rows.append(row)
        lower.append(-np.inf)
        upper.append(1)
    for v in range(n):
        row = np.zeros(n)
        row[v] = 1
        for u in adjacency[v]:
            row[u] = 1
        rows.append(row)
        lower.append(1)
        upper.append(np.inf)
    result = milp(
        np.ones(n),
        integrality=np.ones(n),
        bounds=Bounds(np.zeros(n), np.ones(n)),
        constraints=LinearConstraint(np.asarray(rows), np.asarray(lower), np.asarray(upper)),
        options={"time_limit": 300},
    )
    if not result.success or result.x is None:
        raise AssertionError(f"HiGHS did not certify an optimum: {result.message}")
    witness = np.flatnonzero(result.x > 0.5).tolist()
    verify_independent_dominating_set(n, edges, witness)

    # Clause-subset audit.  For selected clause vertices T, let B(T) be the
    # variables for which both signed literal vertices occur in T.  Any IDS of
    # size at most k must have its unchosen variables exactly B(T), and hence
    # |T| <= |B(T)|.  Variables outside B(T) are forced opposite any polarity
    # occurring in T (or are free); all clauses outside T must be hit.
    clause_count = len(formula)
    polarity_masks = [[0, 0] for _ in range(k)]
    for clause_index, clause in enumerate(formula):
        for variable, sign in clause:
            polarity_masks[variable][sign] |= 1 << clause_index

    structural_candidates = 0
    completion_trials = 0
    completion_count = 0
    candidate_histogram: collections.Counter[tuple[int, int]] = collections.Counter()
    free_histogram: collections.Counter[int] = collections.Counter()
    for selected_clauses in range(1 << clause_count):
        chosen_clause_count = popcount(selected_clauses)
        bilateral_variables = 0
        for variable in range(k):
            if (
                selected_clauses & polarity_masks[variable][0]
                and selected_clauses & polarity_masks[variable][1]
            ):
                bilateral_variables |= 1 << variable
        bilateral_count = popcount(bilateral_variables)
        if chosen_clause_count > bilateral_count:
            continue
        structural_candidates += 1
        candidate_histogram[(chosen_clause_count, bilateral_count)] += 1

        fixed_assignment = 0
        free_variables: list[int] = []
        for variable in range(k):
            if (bilateral_variables >> variable) & 1:
                continue
            has_negative = bool(selected_clauses & polarity_masks[variable][0])
            has_positive = bool(selected_clauses & polarity_masks[variable][1])
            if has_negative:
                # A selected clause cannot touch a selected literal, so select x.
                fixed_assignment |= 1 << variable
            elif not has_positive:
                free_variables.append(variable)
            # If has_positive only, select not-x (the zero bit).
        free_histogram[len(free_variables)] += 1

        for free_assignment in range(1 << len(free_variables)):
            assignment = fixed_assignment
            for index, variable in enumerate(free_variables):
                assignment |= ((free_assignment >> index) & 1) << variable
            completion_trials += 1
            if all(
                (selected_clauses >> clause_index) & 1
                or any(
                    not ((bilateral_variables >> variable) & 1)
                    and ((assignment >> variable) & 1) == sign
                    for variable, sign in clause
                )
                for clause_index, clause in enumerate(formula)
            ):
                completion_count += 1
                break

    audit = {
        "input": str(args.input),
        "n": n,
        "edge_count": len(edges),
        "edge_count_expected_for_cubic": 3 * n // 2,
        "all_edges_distinct": len(edges) == len(set(edges)),
        "degree_histogram": dict(sorted(collections.Counter(degrees).items())),
        "connected_vertices": len(seen),
        "connected": len(seen) == n,
        "literal_occurrence_histogram": dict(
            sorted(collections.Counter(occurrences.values()).items())
        ),
        "literal_count": len(occurrences),
        "reconstructed_edges_equal_json": rebuilt == set(edges),
        "formula_satisfying_assignments": satisfying_assignments,
        "milp": {
            "status": int(result.status),
            "message": result.message,
            "objective": float(result.fun),
            "rounded_optimum": len(witness),
            "witness": witness,
            "witness_literal_vertices": sum(v < 2 * k for v in witness),
            "witness_clause_vertices": sum(v >= 2 * k for v in witness),
        },
        "clause_subset_certificate": {
            "subsets_examined": 1 << clause_count,
            "structural_candidates_with_clause_count_at_most_bilateral_variables": structural_candidates,
            "candidate_histogram_clause_count_bilateral_count": {
                f"{clause_count},{bilateral_count}": count
                for (clause_count, bilateral_count), count in sorted(candidate_histogram.items())
            },
            "free_variable_histogram": {
                str(free): count for free, count in sorted(free_histogram.items())
            },
            "completion_trials": completion_trials,
            "successful_completions": completion_count,
        },
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "milp_backend": "HiGHS bundled with SciPy",
            "highs": (
                f"{highs_core.HIGHS_VERSION_MAJOR}."
                f"{highs_core.HIGHS_VERSION_MINOR}."
                f"{highs_core.HIGHS_VERSION_PATCH}"
            ),
        },
        "seconds": time.time() - started,
    }
    args.output.write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
