"""Infer forced answers across common Euclidean drawings (§29)."""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

lazy import sympy

from space.core.concepts import Similarity
from space.inference import signs

if TYPE_CHECKING:
    from collections.abc import Sequence

    from sympy import Expr

    from space.core.concepts import Entity
    from space.core.question import (
        Comparison,
        EntityPair,
        Question,
        SimilarityRelationship,
    )


def _infer_from_signs(
    positive: list[Expr], nonnegative: list[Expr], target: Expr, variables: list[Expr]
) -> Similarity | None:
    """Stop at the first two different answers compatible with all constraints."""
    polynomials = [*positive, *nonnegative, target]
    answer = None
    for row in signs.enumerate_signs(polynomials, variables):
        if any(s != 1 for s in row[: len(positive)]) or -1 in row[len(positive) : -1]:
            continue
        choice = {-1: Similarity.FIRST, 0: Similarity.EQUAL, 1: Similarity.SECOND}[
            row[-1]
        ]
        if answer is not None and answer is not choice:
            return None
        answer = choice
    if answer is None:
        raise ValueError("No drawing satisfies these decisions")
    return answer


def _select_facts(
    decisions: Sequence[SimilarityRelationship], terms: Comparison
) -> tuple[list[Entity], list[tuple[Comparison, Similarity]]]:
    """Omit disconnected drawings, which can be translated apart independently."""
    entities = set(itertools.chain.from_iterable(terms))
    pending: list[tuple[set[Entity], Comparison, Similarity]] = []
    for decision in decisions:
        fact = decision.expand_squared_distance_difference()
        pending.append(
            (set(itertools.chain.from_iterable(fact)), fact, decision.similarity)
        )
    facts: list[tuple[Comparison, Similarity]] = []
    while pending:
        remaining: list[tuple[set[Entity], Comparison, Similarity]] = []
        for members, fact, choice in pending:
            if members.isdisjoint(entities):
                remaining.append((members, fact, choice))
            else:
                entities.update(members)
                facts.append((fact, choice))
        if len(remaining) == len(pending):
            break
        pending = remaining
    return list(entities), facts


def _can_be_positive(positive: list[Expr], target: Expr, variables: list[Expr]) -> bool:
    """Eliminate variables from strict linear inequalities by Fourier-Motzkin."""
    constraints = {sympy.expand(p) for p in [*positive, target]}
    for x in variables:
        lower: set[Expr] = set()
        upper: set[Expr] = set()
        rest: set[Expr] = set()
        for expr in constraints:
            coefficient = expr.coeff(x, 1)
            sign = int(sympy.sign(coefficient))
            if sign:
                bound = sympy.expand(x - expr / coefficient)
                (lower if sign > 0 else upper).add(bound)
            else:
                rest.add(expr)
        # Some x lies strictly between the bounds iff every lower bound is
        # smaller than every upper bound. One-sided bounds impose no condition.
        constraints = rest | {b - a for a in lower for b in upper}
    return all(int(sympy.sign(c)) > 0 for c in constraints)


def _substitute_ties(variables: tuple[Expr, ...], ties: list[Expr]) -> dict[Expr, Expr]:
    """Eliminate linear equalities before considering any nonlinear constraints."""
    if not ties:
        return {}
    values = next(iter(sympy.linsolve(ties, variables)))
    return dict(zip(variables, values, strict=True))


def _infer_from_linear_constraints(
    positive: list[Expr], target: Expr, free: list[Expr]
) -> Similarity | None:
    """Check for a unique sign even without the Euclidean drawing constraint."""
    if target == sympy.S.Zero:
        return Similarity.EQUAL
    # After substituting ties the remaining linear constraints are open.
    # A nonzero affine target that reaches zero there also takes both signs.
    if not _can_be_positive(positive, target, free):
        return Similarity.FIRST
    if not _can_be_positive(positive, -target, free):
        return Similarity.SECOND
    return None


def _compute_principal_minors(
    entities: list[Entity], distances: dict[EntityPair, Expr]
) -> list[Expr]:
    """Anchor one Entity at zero and require a positive semidefinite Gram matrix."""
    origin, *rest = entities

    def squared(a: Entity, b: Entity) -> Expr:
        return sympy.S.Zero if a is b else distances[frozenset((a, b))]

    gram = sympy.Matrix(
        [
            [
                (squared(origin, a) + squared(origin, b) - squared(a, b)) / 2
                for b in rest
            ]
            for a in rest
        ]
    )
    # The diagonal entries are already positive. Keep zero determinants so
    # collinear drawings and coincident Collection marks remain possible.
    return [
        gram.extract(indices, indices).det()
        for size in range(2, len(rest) + 1)
        for indices in itertools.combinations(range(len(rest)), size)
    ]


def infer_answer(
    decisions: Sequence[SimilarityRelationship], question: Question
) -> Similarity | None:
    """Determine the unique sign of the question over a consistent record, if any."""
    terms = question.expand_squared_distance_difference()
    entities, facts = _select_facts(decisions, terms)
    if question.is_about_entities():
        # A free Entity can move near either of the other two or arbitrarily
        # far away. A Collection in its place could have a fixed mark.
        constrained = {e for fact, _ in facts for pair in fact for e in pair}
        if any(e not in constrained for e in entities):
            return None
    entity_pairs = [frozenset(pair) for pair in itertools.combinations(entities, 2)]
    # Scale the first squared distance to 1. All comparisons are homogeneous.
    variables = sympy.symbols(f"d1:{len(entity_pairs)}")
    distances = dict(zip(entity_pairs, (sympy.S.One, *variables), strict=True))

    def expand(coefficients: Comparison) -> Expr:
        return sum(
            (c * distances[pair] for pair, c in coefficients.items()), sympy.S.Zero
        )

    ties: list[Expr] = []
    positive = list(distances.values())
    for fact, choice in facts:
        delta = expand(fact)
        if choice is Similarity.EQUAL:
            ties.append(delta)
        elif choice is Similarity.FIRST:
            positive.append(-delta)
        else:
            positive.append(delta)

    assignment = _substitute_ties(variables, ties)
    if ties:
        # When the alternatives share a mark, every subject ties them.
        separation = question.expand_squared_distance_between_alternatives()
        if sympy.expand(expand(separation).xreplace(assignment)) == sympy.S.Zero:
            return Similarity.EQUAL

    free = [v for v in variables if assignment.get(v, v) == v]
    target = sympy.expand(expand(terms).xreplace(assignment))
    positive = [p.xreplace(assignment) for p in positive]
    answer = _infer_from_linear_constraints(positive, target, free)
    if answer is not None:
        return answer
    # A common shift realizes both signs for balanced comparisons (§30).
    if sum(terms.values()) == 0 and all(sum(f.values()) == 0 for f, _ in facts):
        return None
    distances = {pair: d.xreplace(assignment) for pair, d in distances.items()}
    return _infer_from_signs(
        positive, _compute_principal_minors(entities, distances), target, free
    )
