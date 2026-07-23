#!/usr/bin/env python3
"""Generate a plain DIMACS certificate query for an IDS of size at most 15.

The first n variables select graph vertices.  The remaining variables form a
one-directional sequential counter: s[i,j] means that at least j of the first
i graph variables have been selected.  Implications force s[n,16] when 16 or
more vertices are selected, while the final unit clause forbids it.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input", type=Path, default=Path("counterexample.json")
    )
    parser.add_argument("--output", type=Path, default=Path("ids_le15_rebuilt.cnf"))
    parser.add_argument(
        "--mapping", type=Path, default=Path("ids_le15_rebuilt_mapping.json")
    )
    args = parser.parse_args()

    source = json.loads(args.input.read_text())
    n = int(source["n"])
    edges = [tuple(map(int, edge)) for edge in source["edges"]]
    bound = 15
    counter_width = bound + 1
    adjacency = [set() for _ in range(n)]
    for u, v in edges:
        adjacency[u].add(v)
        adjacency[v].add(u)

    # DIMACS variables are 1-based.
    graph_var = [vertex + 1 for vertex in range(n)]
    next_variable = n + 1
    counter: dict[tuple[int, int], int] = {}
    for prefix in range(1, n + 1):
        for threshold in range(1, counter_width + 1):
            counter[prefix, threshold] = next_variable
            next_variable += 1

    clauses: list[list[int]] = []
    labels: list[str] = []

    # Independent set constraints.
    for u, v in edges:
        clauses.append([-graph_var[u], -graph_var[v]])
        labels.append(f"independence edge {u}-{v}")

    # Dominating set constraints (closed neighborhoods).
    for vertex in range(n):
        clauses.append([graph_var[vertex], *[graph_var[u] for u in sorted(adjacency[vertex])]])
        labels.append(f"domination vertex {vertex}")

    # x_i -> s[i,1].
    for prefix in range(1, n + 1):
        clauses.append([-graph_var[prefix - 1], counter[prefix, 1]])
        labels.append(f"counter select prefix={prefix} threshold=1")

    # s[i-1,j] -> s[i,j].
    for prefix in range(2, n + 1):
        for threshold in range(1, counter_width + 1):
            clauses.append([-counter[prefix - 1, threshold], counter[prefix, threshold]])
            labels.append(f"counter carry prefix={prefix} threshold={threshold}")

    # x_i and s[i-1,j-1] -> s[i,j].
    for prefix in range(2, n + 1):
        for threshold in range(2, counter_width + 1):
            clauses.append(
                [
                    -graph_var[prefix - 1],
                    -counter[prefix - 1, threshold - 1],
                    counter[prefix, threshold],
                ]
            )
            labels.append(f"counter increment prefix={prefix} threshold={threshold}")

    clauses.append([-counter[n, counter_width]])
    labels.append(f"at most {bound}")

    with args.output.open("w") as dimacs:
        dimacs.write(f"p cnf {next_variable - 1} {len(clauses)}\n")
        for clause in clauses:
            dimacs.write(" ".join(map(str, clause)) + " 0\n")

    mapping = {
        "input": str(args.input),
        "cnf": str(args.output),
        "graph_variables": {str(vertex): graph_var[vertex] for vertex in range(n)},
        "counter_variable_rule": "s(prefix,threshold), prefixes 1..50 and thresholds 1..16, allocated lexicographically after graph variables",
        "counter_variables": {
            f"{prefix},{threshold}": variable
            for (prefix, threshold), variable in sorted(counter.items())
        },
        "number_of_variables": next_variable - 1,
        "number_of_clauses": len(clauses),
        "clause_labels": {str(index + 1): label for index, label in enumerate(labels)},
    }
    args.mapping.write_text(json.dumps(mapping, indent=2) + "\n")
    print(json.dumps({key: mapping[key] for key in ("cnf", "number_of_variables", "number_of_clauses")}, indent=2))


if __name__ == "__main__":
    main()
