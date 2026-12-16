"""Test compression with ties, redundant paths and independent rankings."""

from __future__ import annotations

from space.core.concepts import Similarity
from space.papers.vocabulary import comparisons
from space.papers.vocabulary.comparisons import Decision


def test_reduction() -> None:
    """A tie discovered last can make an earlier strict comparison redundant."""
    rows = [
        Decision("a", "b", "c", Similarity.FIRST),
        Decision("a", "e", "d", Similarity.SECOND),
        Decision("a", "b", "e", Similarity.FIRST),
        Decision("a", "c", "d", Similarity.EQUAL),
        Decision("a", "d", "c", Similarity.EQUAL),
    ]
    assert set(comparisons.compress(rows)) == {rows[0], rows[1], rows[3]}


def test_four_kind_counterexample() -> None:
    """Three levels of two disjoint pairs each require eight strict covers."""
    levels = (("ab", "cd"), ("ac", "bd"), ("ad", "bc"))
    rows = [
        Decision(a, b, c, Similarity.FIRST)
        for rank, pairs in enumerate(levels)
        for lower in pairs
        for higher_level in levels[rank + 1 :]
        for higher in higher_level
        for a in set(lower) & set(higher)
        for b in set(lower) - {a}
        for c in set(higher) - {a}
    ]
    assert len(rows) == 12
    assert len(comparisons.compress(rows)) == 8
