"""Check deductions about Entities and Collections."""

from __future__ import annotations

import pytest

from space.core.comparison_graph import ComparisonGraph
from space.core.concepts import Collection, Entity, Question, Similarity
from space.test_utils import verify

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_cross_subject_chain() -> None:
    """Distance comparisons can propagate across subjects and through ties."""
    graph = ComparisonGraph()
    a, b, c, d, e = (Entity() for _ in range(5))
    # AB = BC < CD = DE < EA.
    graph.add(Question(b, a, c).with_answer(Similarity.EQUAL))
    graph.add(Question(c, b, d).with_answer(Similarity.FIRST))
    graph.add(Question(d, c, e).with_answer(Similarity.EQUAL))
    graph.add(Question(e, d, a).with_answer(Similarity.FIRST))
    assert graph.forced(Question(a, b, e)) is Similarity.FIRST
    assert graph.forced(Question(a, e, b)) is Similarity.SECOND
    assert graph.forced(Question(b, a, c)) is Similarity.EQUAL
    assert graph.forced(Question(a, c, d)) is None


@pytest.mark.parametrize("first", Similarity)
@pytest.mark.parametrize("second", Similarity)
def test_generated_triangles(first: Similarity, second: Similarity) -> None:
    """Every choice for two questions is realizable and leaves the right third choices."""
    graph = ComparisonGraph()
    a, b, c = Entity(), Entity(), Entity()
    remaining = Question(c, a, b)
    ab = Question(a, b, c).with_answer(first)
    bc = Question(b, c, a).with_answer(second)
    graph.add(ab)
    assert graph.forced(remaining) is None
    graph.add(bc)
    assert verify.feasible((ab, bc))
    forced = graph.forced(remaining)
    for choice in Similarity:
        trial = (ab, bc, remaining.with_answer(choice))
        assert verify.feasible(trial) == (forced is None or forced is choice)


@pytest.mark.parametrize("first", Similarity)
@pytest.mark.parametrize("second", Similarity)
def test_disjoint_pairs(first: Similarity, second: Similarity) -> None:
    """Compare AB with CD, then CD with CA. Ask about AB/2 and AC/2."""
    graph = ComparisonGraph()
    a, b, c, d = (Entity() for _ in range(4))
    ac = Collection(a, c)
    disjoint = Question(ac, Collection(b, c), Collection(a, d)).with_answer(first)
    shared = Question(c, d, a).with_answer(second)
    graph.add(disjoint)
    graph.add(shared)
    query = Question(a, Collection(a, b), ac)
    forced = graph.forced(query)
    assert verify.feasible((disjoint, shared))
    for choice in Similarity:
        trial = (disjoint, shared, query.with_answer(choice))
        assert verify.feasible(trial) == (forced is None or forced is choice)


def test_nested_common_context() -> None:
    """Regrouping a nested subject preserves a shared context (§23.1)."""
    graph = ComparisonGraph()
    a, b, c, d, t = (Entity() for _ in range(5))
    graph.add(Question(Collection(a, b), c, d).with_answer(Similarity.FIRST))
    subject = Collection(Collection(t, a), Collection(b, t))
    query = Question(subject, Collection(t, d), Collection(c, t))
    assert graph.forced(query) is Similarity.SECOND


def test_different_scales() -> None:
    """AB < AC leaves AB versus AC/2 open. Only a common factor can cancel."""
    graph = ComparisonGraph()
    a, b, c, d = (Entity() for _ in range(4))
    graph.add(Question(a, b, c).with_answer(Similarity.FIRST))
    ac = Collection(a, c)
    ad = Collection(a, d)
    assert graph.forced(Question(a, b, ac)) is None
    graph.add(Question(a, b, ac).with_answer(Similarity.EQUAL))
    # AB = AC/2 < AD/2. Transitivity needs the original half-lengths too.
    graph.add(Question(a, ac, ad).with_answer(Similarity.FIRST))
    assert graph.forced(Question(a, b, ad)) is Similarity.FIRST
