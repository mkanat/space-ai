"""Regrouping by leaf matching is independent of the Observer and geometry."""

from __future__ import annotations

import itertools

import pytest

from space.core import contribution
from space.core.concepts import Collection, Entity
from space.test_utils import regrouping

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_regrouping() -> None:
    """Exchange and regrouping preserve contributions inside larger descriptions."""
    a, b, c, d = (Entity() for _ in range(4))
    ab = Collection(a, b)
    assert regrouping.equivalent(ab, Collection(b, a))
    assert regrouping.equivalent(
        Collection(ab, Collection(c, d)),
        Collection(Collection(a, c), Collection(b, d)),
    )
    assert regrouping.equivalent(
        Collection(Collection(ab, c), d),
        Collection(Collection(Collection(c, b), Collection(c, a)), d),
    )
    assert not regrouping.equivalent(Collection(a, Collection(b, c)), Collection(ab, c))
    assert not regrouping.equivalent(Collection(a, ab), ab)
    assert not regrouping.equivalent(Collection(a, ab), Collection(b, ab))


def test_shared_descriptions() -> None:
    """Different trees can describe the same participant."""
    a, b, c = Entity(), Entity(), Entity()
    t = Collection(Collection(a, b), Collection(b, c))
    other = Collection(b, Collection(a, c))
    assert t != other
    assert regrouping.equivalent(t, other)


def test_different_depths() -> None:
    """Padding can span several layers without introducing new participants."""
    a, b, c = Entity(), Entity(), Entity()
    bc = Collection(b, c)
    short = Collection(a, bc)
    deep = Collection(Collection(a, short), Collection(short, bc))
    assert regrouping.equivalent(short, deep)
    assert regrouping.equivalent(Collection(short, b), Collection(b, deep))
    assert not regrouping.equivalent(Collection(a, b), Collection(Entity(), b))


def test_regrouping_matches_total_contributions() -> None:
    """Compare leaf matching against exact total contributions through depth two."""
    a, b, c = Entity(), Entity(), Entity()
    pairs = list(itertools.starmap(Collection, itertools.permutations((a, b, c), 2)))
    members = [a, b, c, *pairs]
    units = 2**2  # All descriptions in this test have depth at most two.
    trees = [
        Collection(x, y)
        for x, y in itertools.permutations(members, 2)
        if contribution.totals(x, units) != contribution.totals(y, units)
    ]
    cases = [(tree, contribution.totals(tree, units)) for tree in [a, b, c, *trees]]
    for (x, totals_x), (y, totals_y) in itertools.product(cases, repeat=2):
        assert regrouping.equivalent(x, y) == (totals_x == totals_y)
