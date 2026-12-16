"""Check deductions about Entities and Collections."""

from __future__ import annotations

import itertools
from unittest import mock

import pytest

from space.core.concepts import Collection, Entity, Similarity
from space.core.graph.comparison_graph import ComparisonGraph
from space.core.question import Question
from space.inference import exact
from space.test_utils import verify

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_cross_subject_chain() -> None:
    """Distance comparisons can propagate across subjects and through ties."""
    graph = ComparisonGraph([])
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


def test_new_decision_extends_cached_path() -> None:
    """An Entity lookup must see an edge added after matching cached AB's paths."""
    graph = ComparisonGraph([])
    a, b, c, d, e = (Entity() for _ in range(5))
    graph.add(Question(a, b, e).with_answer(Similarity.FIRST))
    assert graph.forced(Question(Collection(a, d), b, c)) is None
    assert graph.forced(Question(a, b, c)) is None

    # AB < AE now extends to AB < AC.
    graph.add(Question(a, e, c).with_answer(Similarity.EQUAL))
    assert graph.forced(Question(a, b, c)) is Similarity.FIRST
    assert graph.forced(Question(a, c, b)) is Similarity.SECOND


@pytest.mark.parametrize("first", Similarity)
@pytest.mark.parametrize("second", Similarity)
def test_generated_triangles(first: Similarity, second: Similarity) -> None:
    """Every choice for two questions is realizable and leaves the right third choices."""
    graph = ComparisonGraph([])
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


def test_midpoint_questions() -> None:
    """Check all six midpoint questions for each of the 13 triangle orders."""
    a, b, c = Entity(), Entity(), Entity()
    questions = (Question(a, b, c), Question(b, c, a), Question(c, a, b))
    midpoint = Collection(a, b)
    for answers in itertools.product(Similarity, repeat=3):
        facts = [q.with_answer(s) for q, s in zip(questions, answers, strict=True)]
        if not verify.feasible(facts):
            continue
        for endpoint in (a, b):
            for question in (
                Question(endpoint, c, midpoint),
                Question(c, midpoint, endpoint),
                Question(midpoint, c, endpoint),
            ):
                graph = ComparisonGraph([])
                for fact in facts:
                    graph.add(fact)
                choices = [
                    s
                    for s in Similarity
                    if verify.feasible([*facts, question.with_answer(s)])
                ]
                assert graph.forced(question) is (
                    choices[0] if len(choices) == 1 else None
                )


def test_reverse_agreement_chain() -> None:
    """A deduction about a nested Collection can settle another member question."""
    graph = ComparisonGraph([])
    a, b, c, x, y = (Entity() for _ in range(5))
    ab = Collection(a, b)
    graph.add(Question(Collection(ab, c), x, y).with_answer(Similarity.EQUAL))
    graph.add(Question(a, x, y).with_answer(Similarity.EQUAL))
    graph.add(Question(c, y, x).with_answer(Similarity.FIRST))
    assert graph.forced(Question(b, x, y)) is Similarity.FIRST


def test_nested_agreement_extends_a_chain() -> None:
    """Asking about the intermediate step first saves an exact inference."""
    a, b, c, x, y, z = (Entity() for _ in range(6))
    subject = Collection(Collection(a, b), c)
    direct = ComparisonGraph([])
    stepwise = ComparisonGraph([])
    for graph in (direct, stepwise):
        graph.add(Question(a, x, y).with_answer(Similarity.EQUAL))
        graph.add(Question(b, x, y).with_answer(Similarity.FIRST))
        graph.add(Question(c, x, y).with_answer(Similarity.EQUAL))
        graph.add(Question(subject, y, z).with_answer(Similarity.FIRST))

    query = Question(subject, x, z)
    assert direct.forced(query) is Similarity.FIRST
    with mock.patch.object(exact, "infer_answer", side_effect=AssertionError):
        assert direct.forced(Question(subject, z, x)) is Similarity.SECOND
        assert stepwise.forced(Question(subject, x, y)) is Similarity.FIRST
        assert stepwise.forced(query) is Similarity.FIRST


def test_matching_tie_connects_existing_paths() -> None:
    """A new tie must be visible in both directions to later matches."""
    graph = ComparisonGraph([])
    a, b, c, d, f, g, h = (Entity() for _ in range(7))
    ab = Collection(a, b)
    cd = Collection(c, d)
    # AC = CD = BD and BC = AB = AD force (A,B) to tie C and D.
    for question in (
        Question(c, a, d),
        Question(d, c, b),
        Question(b, c, a),
        Question(a, b, d),
        Question(c, f, ab),
        Question(d, g, ab),
        Question(f, d, g),
        Question(g, f, c),
        Question(c, g, h),
        Question(cd, Collection(f, d), Collection(c, h)),
    ):
        graph.add(question.with_answer(Similarity.EQUAL))

    with mock.patch.object(exact, "infer_answer", side_effect=AssertionError):
        # Matching CF = DH and DF = CH caches the paths from CF.
        assert graph.forced(Question(cd, f, h)) is Similarity.EQUAL
        # The new tie links CF to DG via (A,B), extending those paths.
        assert graph.forced(Question(ab, c, d)) is Similarity.EQUAL
        assert graph.forced(Question(cd, f, g)) is Similarity.EQUAL


@pytest.mark.parametrize("first", Similarity)
@pytest.mark.parametrize("second", Similarity)
def test_disjoint_pairs(first: Similarity, second: Similarity) -> None:
    """Compare AB with CD, then CD with CA. Ask about AB/2 and AC/2."""
    graph = ComparisonGraph([])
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
    graph = ComparisonGraph([])
    a, b, c, d, t = (Entity() for _ in range(5))
    graph.add(Question(Collection(a, b), c, d).with_answer(Similarity.FIRST))
    subject = Collection(Collection(t, a), Collection(b, t))
    query = Question(subject, Collection(t, d), Collection(c, t))
    assert graph.forced(query) is Similarity.SECOND


def test_different_scales() -> None:
    """AB < AC leaves AB versus AC/2 open. Only a common factor can cancel."""
    graph = ComparisonGraph([])
    a, b, c, d = (Entity() for _ in range(4))
    graph.add(Question(a, b, c).with_answer(Similarity.FIRST))
    ac = Collection(a, c)
    ad = Collection(a, d)
    assert graph.forced(Question(a, b, ac)) is None
    graph.add(Question(a, b, ac).with_answer(Similarity.EQUAL))
    # AB = AC/2 < AD/2. Transitivity needs the original half-lengths too.
    graph.add(Question(a, ac, ad).with_answer(Similarity.FIRST))
    assert graph.forced(Question(a, b, ad)) is Similarity.FIRST
