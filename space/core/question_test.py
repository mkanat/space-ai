"""Check how questions translate into comparisons of Entity distances."""

from __future__ import annotations

from space.core.concepts import Collection, Entity
from space.core.question import Question


def test_common_scale_cancels() -> None:
    """A Collection question can order two disjoint Entity distances."""
    a, b, c, d = (Entity() for _ in range(4))
    question = Question(Collection(a, c), Collection(b, c), Collection(a, d))
    assert not question.is_about_entities()
    assert question.compares_entity_distances()
    ab, cd = frozenset((a, b)), frozenset((c, d))
    assert next(question.iter_comparisons()) == (ab, cd)
    assert question.expand_squared_distance_difference() == {ab: 1, cd: -1}


def test_different_scales_survive_reversal() -> None:
    """AB/2 versus AC compares AB² with 4 AC² in the requested order."""
    a, b, c = Entity(), Entity(), Entity()
    midpoint = Collection(a, b)
    question = Question(a, midpoint, c)
    assert not question.compares_entity_distances()
    ab, ac = frozenset((a, b)), frozenset((a, c))
    assert question.expand_squared_distance_difference() == {ab: 1, ac: -4}
    reverse = Question(a, c, midpoint)
    assert reverse.expand_squared_distance_difference() == {ab: -1, ac: 4}


def test_shared_terms_cancel_after_squaring() -> None:
    """AB² cancels when A compares (B,C) with (B,D)."""
    a, b, c, d = (Entity() for _ in range(4))
    question = Question(a, Collection(b, c), Collection(b, d))
    assert not question.compares_entity_distances()
    assert question.expand_squared_distance_difference() == {
        frozenset((a, c)): 2,
        frozenset((b, c)): -1,
        frozenset((a, d)): -2,
        frozenset((b, d)): 1,
    }


def test_midpoint_cancels_all_terms() -> None:
    """A midpoint ties its endpoints even when one endpoint is a Collection."""
    a, b, c = Entity(), Entity(), Entity()
    bc = Collection(b, c)
    question = Question(Collection(a, bc), a, bc)
    assert question.expand_squared_distance_difference() == {}


def test_alternative_separation() -> None:
    """The distance between (A,C) and (B,C) depends only on A and B."""
    a, b, c = Entity(), Entity(), Entity()
    question = Question(c, Collection(a, c), Collection(b, c))
    assert question.expand_squared_distance_between_alternatives() == {
        frozenset((a, b)): 1
    }
