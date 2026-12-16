"""Check possible answers independently of the comparison graph (§§29 and 30)."""

from __future__ import annotations

from typing import TYPE_CHECKING

import z3

from space.core.concepts import Similarity
from space.test_utils import verify

if TYPE_CHECKING:
    from collections.abc import Sequence

    from space.core.concepts import Entity
    from space.core.question import (
        Comparison,
        EntityPair,
        Question,
        SimilarityRelationship,
    )


def _constraint(delta: z3.ArithRef, answer: Similarity) -> z3.BoolRef:
    if answer is Similarity.FIRST:
        return delta < 0
    if answer is Similarity.SECOND:
        return delta > 0
    return delta == 0


def possible(
    decisions: Sequence[SimilarityRelationship], question: Question
) -> tuple[Similarity, ...]:
    """Find all answers compatible with a common drawing of a consistent record."""
    solver = z3.SolverFor("QF_LRA")
    distances: dict[EntityPair, z3.ArithRef] = {}

    def expression(terms: Comparison) -> z3.ArithRef:
        parts: list[z3.ArithRef] = []
        for pair, coefficient in terms.items():
            if pair not in distances:
                distance = z3.Real(f"d{len(distances)}")
                distances[pair] = distance
                solver.add(distance > 0)
            parts.append(distances[pair] * coefficient)
        return z3.Sum(parts) if parts else z3.RealVal(0)

    balanced = True
    for fact in decisions:
        terms = fact.expand_squared_distance_difference()
        solver.add(_constraint(expression(terms), fact.similarity))
        if sum(terms.values()) != 0:
            balanced = False

    terms = question.expand_squared_distance_difference()
    delta = expression(terms)
    choices: list[Similarity] = []
    for answer in Similarity:
        result = solver.check(_constraint(delta, answer))
        if result == z3.unknown:
            raise verify.InconclusiveError(solver.reason_unknown())
        if result == z3.sat:
            choices.append(answer)
    # A common shift makes balanced scores Euclidean without changing any
    # comparison. For mixed scales only a witnessed drawing proves possibility.
    if balanced and sum(terms.values()) == 0:
        return tuple(choices)

    # Try shared axes before full coordinates for large records like words.csv.
    # Give both endpoints sqrt(1 - d) on a shared axis and fill each remaining
    # norm on a private axis. The squared distances are then 2*d.
    incident: dict[Entity, list[z3.ArithRef]] = {}
    for pair, distance in distances.items():
        solver.add(distance <= 1)
        for entity in pair:
            incident.setdefault(entity, []).append(distance)
    for adjacent in incident.values():
        solver.add(z3.Sum(adjacent) >= len(adjacent) - 1)
    return tuple(
        answer
        for answer in choices
        if solver.check(_constraint(delta, answer)) == z3.sat
        or verify.feasible([*decisions, question.with_answer(answer)])
    )
