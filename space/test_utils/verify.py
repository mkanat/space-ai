"""Check Euclidean feasibility with real polynomial constraints (§29).

A triangular coordinate system suffices by translating the first Entity to
zero and choosing orthogonal directions in order of introduction. There is
no assumption of full rank. Coordinates never leave this checker.
"""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

import z3

from space.core.concepts import Entity, Similarity

if TYPE_CHECKING:
    from collections.abc import Sequence

    from space.core.concepts import Participant, SimilarityRelationship


class UnresolvedError(RuntimeError):
    """The checker did not decide feasibility. Do not infer impossibility."""


def _entities(premises: Sequence[SimilarityRelationship]) -> list[Entity]:
    """List participating Entities in order of first appearance."""
    entities: list[Entity] = []
    for fact in premises:
        for entity in (fact.subject, fact.first, fact.second):
            if not isinstance(entity, Entity):
                raise TypeError("This checker requires Entity comparisons")
            if entity not in entities:
                entities.append(entity)
    return entities


def feasible(premises: Sequence[SimilarityRelationship]) -> bool:
    """Check whether a single Euclidean drawing satisfies all Entity comparisons."""
    entities = _entities(premises)
    if len(entities) < 2:
        return True

    solver = z3.SolverFor("QF_NRA")
    solver.set(timeout=4500)
    axes = range(len(entities) - 1)
    coordinates: dict[Participant, tuple[z3.ArithRef, ...]] = {
        entity: tuple(z3.Real(f"x{n}_{k}") if k < n else z3.RealVal(0) for k in axes)
        for n, entity in enumerate(entities)
    }
    # Choose the first two Entities' separation as the unit of length.
    solver.add(coordinates[entities[1]][0] == 1)

    def squared(p: Participant, q: Participant) -> z3.ArithRef:
        differences = (coordinates[p][k] - coordinates[q][k] for k in axes)
        return z3.Sum([d * d for d in differences])

    for i, j in itertools.combinations(entities, 2):
        solver.add(squared(i, j) > 0)
    for fact in premises:
        first = squared(fact.subject, fact.first)
        second = squared(fact.subject, fact.second)
        match fact.similarity:
            case Similarity.FIRST:
                solver.add(first < second)
            case Similarity.SECOND:
                solver.add(first > second)
            case Similarity.EQUAL:
                solver.add(first == second)

    result = solver.check()
    if result == z3.unknown:
        raise UnresolvedError(solver.reason_unknown())
    return result == z3.sat
