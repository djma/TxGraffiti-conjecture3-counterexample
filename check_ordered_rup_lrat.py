#!/usr/bin/env python3
"""Minimal checker for an ordered-RUP-only LRAT refutation.

This checker deliberately rejects RAT hints (negative hint identifiers).  It
supports ordinary LRAT addition lines and deletion lines, and accepts only
after an empty clause has been derived by ordered reverse unit propagation.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_cnf(path: Path) -> tuple[dict[int, tuple[int, ...]], int, int]:
    clauses: dict[int, tuple[int, ...]] = {}
    declared_variables: int | None = None
    declared_clauses: int | None = None
    clause_id = 0
    with path.open() as stream:
        for line_number, line in enumerate(stream, 1):
            fields = line.split()
            if not fields or fields[0] == "c":
                continue
            if fields[0] == "p":
                if len(fields) != 4 or fields[1] != "cnf":
                    fail(f"{path}:{line_number}: malformed DIMACS header")
                if declared_variables is not None:
                    fail(f"{path}:{line_number}: duplicate DIMACS header")
                declared_variables = int(fields[2])
                declared_clauses = int(fields[3])
                continue
            if declared_variables is None:
                fail(f"{path}:{line_number}: clause precedes DIMACS header")
            values = [int(field) for field in fields]
            if not values or values[-1] != 0 or 0 in values[:-1]:
                fail(f"{path}:{line_number}: malformed clause")
            if any(abs(literal) > declared_variables for literal in values[:-1]):
                fail(f"{path}:{line_number}: literal exceeds declared variable count")
            clause_id += 1
            clauses[clause_id] = tuple(values[:-1])
    if declared_variables is None or declared_clauses is None:
        fail(f"{path}: missing DIMACS header")
    if clause_id != declared_clauses:
        fail(
            f"{path}: declared {declared_clauses} clauses but parsed {clause_id}"
        )
    return clauses, declared_variables, declared_clauses


def check_ordered_rup(
    clause: tuple[int, ...],
    hints: list[int],
    database: dict[int, tuple[int, ...]],
    context: str,
) -> None:
    # Falsify every literal in the proposed clause.
    assignment: dict[int, bool] = {}
    conflict = False
    for literal in clause:
        variable = abs(literal)
        falsifying_value = literal < 0
        old_value = assignment.get(variable)
        if old_value is not None and old_value != falsifying_value:
            conflict = True  # The proposed clause is tautological.
            break
        assignment[variable] = falsifying_value

    if conflict:
        return
    if not hints:
        fail(f"{context}: non-tautological addition has no RUP hints")

    for hint_index, hint_id in enumerate(hints):
        antecedent = database.get(hint_id)
        if antecedent is None:
            fail(f"{context}: references absent/deleted clause {hint_id}")

        unassigned: list[int] = []
        satisfied = False
        for literal in antecedent:
            variable = abs(literal)
            value = assignment.get(variable)
            if value is None:
                unassigned.append(literal)
            elif value == (literal > 0):
                satisfied = True
                break

        if satisfied:
            fail(f"{context}: hint {hint_id} is already satisfied")
        if not unassigned:
            if hint_index != len(hints) - 1:
                fail(f"{context}: conflict occurs before the final hint")
            return
        if len(unassigned) != 1:
            fail(
                f"{context}: hint {hint_id} is not unit "
                f"({len(unassigned)} unassigned literals)"
            )

        unit = unassigned[0]
        variable = abs(unit)
        unit_value = unit > 0
        old_value = assignment.get(variable)
        if old_value is not None:
            if old_value == unit_value:
                fail(f"{context}: internal satisfied-unit inconsistency")
            if hint_index != len(hints) - 1:
                fail(f"{context}: conflict occurs before the final hint")
            return
        assignment[variable] = unit_value

    fail(f"{context}: RUP hint chain does not derive a conflict")


def check_lrat(
    path: Path, database: dict[int, tuple[int, ...]], original_count: int
) -> tuple[int, int, int, int]:
    last_addition_id = original_count
    additions = 0
    deletion_steps = 0
    empty_clauses = 0

    with path.open() as stream:
        for line_number, line in enumerate(stream, 1):
            fields = line.split()
            if not fields or fields[0] == "c":
                continue
            try:
                step_id = int(fields[0])
            except ValueError:
                fail(f"{path}:{line_number}: malformed step identifier")

            if len(fields) >= 2 and fields[1] == "d":
                if step_id != last_addition_id:
                    fail(
                        f"{path}:{line_number}: deletion identifier must equal "
                        "the preceding addition identifier"
                    )
                try:
                    deleted_ids = [int(field) for field in fields[2:]]
                except ValueError:
                    fail(f"{path}:{line_number}: malformed deletion line")
                if not deleted_ids or deleted_ids[-1] != 0 or 0 in deleted_ids[:-1]:
                    fail(f"{path}:{line_number}: malformed deletion terminator")
                for deleted_id in deleted_ids[:-1]:
                    if deleted_id not in database:
                        fail(
                            f"{path}:{line_number}: deletes absent clause {deleted_id}"
                        )
                    del database[deleted_id]
                deletion_steps += 1
                continue

            if step_id <= last_addition_id:
                fail(f"{path}:{line_number}: addition identifiers are not increasing")
            try:
                values = [int(field) for field in fields]
            except ValueError:
                fail(f"{path}:{line_number}: malformed addition line")
            try:
                clause_end = values.index(0, 1)
            except ValueError:
                fail(f"{path}:{line_number}: missing clause terminator")
            clause = tuple(values[1:clause_end])
            proof_fields = values[clause_end + 1 :]
            if not proof_fields or proof_fields[-1] != 0 or 0 in proof_fields[:-1]:
                fail(f"{path}:{line_number}: malformed proof-hint terminator")
            hints = proof_fields[:-1]
            if any(hint < 0 for hint in hints):
                fail(f"{path}:{line_number}: RAT hint encountered; checker is RUP-only")
            if any(hint == 0 for hint in hints):
                fail(f"{path}:{line_number}: zero inside hint list")

            context = f"{path}:{line_number} (addition {step_id})"
            check_ordered_rup(clause, hints, database, context)
            database[step_id] = clause
            last_addition_id = step_id
            additions += 1
            if not clause:
                empty_clauses += 1

    if empty_clauses == 0:
        fail(f"{path}: no empty clause was derived")
    return additions, deletion_steps, last_addition_id, empty_clauses


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("cnf", type=Path)
    parser.add_argument("lrat", type=Path)
    args = parser.parse_args()

    database, variables, original_clauses = parse_cnf(args.cnf)
    additions, deletions, final_id, empty_clauses = check_lrat(
        args.lrat, database, original_clauses
    )
    print("ORDERED-RUP LRAT VERIFIED")
    print(f"cnf={args.cnf}")
    print(f"cnf_sha256={sha256(args.cnf)}")
    print(f"lrat={args.lrat}")
    print(f"lrat_sha256={sha256(args.lrat)}")
    print(f"variables={variables}")
    print(f"original_clauses={original_clauses}")
    print(f"additions={additions}")
    print(f"deletion_steps={deletions}")
    print(f"final_addition_id={final_id}")
    print(f"empty_clauses={empty_clauses}")


if __name__ == "__main__":
    main()
