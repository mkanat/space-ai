"""Compare interval inference with independent Euclidean drawings."""

from __future__ import annotations

import itertools

import pytest

from space.core.concepts import Collection, Entity, Similarity
from space.core.question import Question
from space.inference import triangle
from space.test_utils import verify

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_triangle_orders() -> None:
    """Check strict bounds, ties and collinear endpoints in every pair enumeration."""
    a, b, c = Entity(), Entity(), Entity()
    pairs = [frozenset(pair) for pair in itertools.combinations((a, b, c), 2)]
    midpoint = Collection(a, b)
    quarter = Collection(a, midpoint)
    queries = (
        Question(a, c, midpoint),
        Question(a, quarter, c),
        Question(midpoint, c, a),
        Question(quarter, c, Collection(b, c)),
    )
    for first, second in itertools.product(Similarity, repeat=2):
        decisions = [
            Question(c, b, a).with_answer(first),
            Question(a, c, b).with_answer(second),
        ]
        facts = [
            (d.expand_squared_distance_difference(), d.similarity) for d in decisions
        ]
        for query in queries:
            terms = query.expand_squared_distance_difference()
            assert sum(terms.values()) != 0
            possible = [
                choice
                for choice in Similarity
                if verify.feasible([*decisions, query.with_answer(choice)])
            ]
            assert possible
            expected = possible[0] if len(possible) == 1 else None
            for order in itertools.permutations(pairs):
                assert triangle.infer_answer(list(order), facts, terms) is expected
