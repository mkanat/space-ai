"""Check forward and reverse Agreement in the comparison graph."""

from __future__ import annotations

import pytest

from space.core.concepts import Collection, Entity, Similarity
from space.core.graph.comparison_graph import ComparisonGraph
from space.core.question import Question
from space.test_utils import verify

pytestmark = pytest.mark.usefixtures("audit_questions")


@pytest.mark.parametrize("left", Similarity)
@pytest.mark.parametrize("right", Similarity)
def test_agreement(left: Similarity, right: Similarity) -> None:
    """Only opposite preferences leave the Collection's answer open (§28)."""
    graph = ComparisonGraph([])
    a, b, x, y = (Entity() for _ in range(4))
    graph.add(Question(a, x, y).with_answer(left))
    q = Question(Collection(a, b), x, y)
    assert graph.forced(q) is None
    graph.add(Question(b, x, y).with_answer(right))

    if left is right:
        assert graph.forced(q) is left
    elif left is Similarity.EQUAL:
        assert graph.forced(q) is right
    elif right is Similarity.EQUAL:
        assert graph.forced(q) is left
    else:
        assert graph.forced(q) is None


@pytest.mark.parametrize("member", Similarity)
@pytest.mark.parametrize("whole", Similarity)
def test_reverse_agreement(member: Similarity, whole: Similarity) -> None:
    """Compare the missing member's answer with all feasible completions."""
    a, b, x, y = (Entity() for _ in range(4))
    fact = Question(a, x, y).with_answer(member)
    query = Question(b, x, y)
    for subject in (Collection(a, b), Collection(b, a)):
        group = Question(subject, x, y).with_answer(whole)
        choices = [
            s
            for s in Similarity
            if verify.feasible([fact, group, query.with_answer(s)])
        ]
        assert choices
        for first, second in ((fact, group), (group, fact)):
            graph = ComparisonGraph([])
            graph.add(first)
            graph.add(second)
            assert graph.forced(query) is (choices[0] if len(choices) == 1 else None)


def test_agreement_only_uses_permissible_premises() -> None:
    """A member may coincide with an alternative or leave just two Entities."""
    graph = ComparisonGraph([])
    a, b, c = (Entity() for _ in range(3))
    ab = Collection(a, b)
    assert graph.forced(Question(Collection(ab, c), Collection(b, a), a)) is None
    assert graph.forced(Question(Collection(a, c), ab, b)) is None
