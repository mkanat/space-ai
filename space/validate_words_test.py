"""Check that the word data admits a simultaneous Euclidean realization."""

from __future__ import annotations

import pytest

from space import validate_words, words
from space.core.concepts import Similarity


def test_word_drawing() -> None:
    """Check strict diagonal dominance on every word in the demo."""
    rows = list(words.read_rows())
    drawing = validate_words.construct(rows)
    names = {name for row in rows for name in row[:3]}
    for x in names:
        assert drawing.dot(x, x) > sum(abs(drawing.dot(x, y)) for y in names if x != y)


def test_ties_and_reversed_pairs() -> None:
    """Ties survive when a pair appears in the opposite order."""
    drawing = validate_words.construct(
        [
            ("a", "b", "c", Similarity.EQUAL),
            ("b", "d", "a", Similarity.SECOND),
        ]
    )
    assert drawing.measure_squared_distance(
        "a", "c"
    ) == drawing.measure_squared_distance("b", "a")
    assert drawing.measure_squared_distance(
        "a", "c"
    ) < drawing.measure_squared_distance("b", "d")


def test_cycle_through_tie() -> None:
    """Reject a contradiction that becomes a cycle after merging ties."""
    with pytest.raises(ValueError, match=r"rows \[3, 4\]"):
        _ = validate_words.construct(
            [
                ("a", "b", "c", Similarity.EQUAL),
                ("a", "c", "d", Similarity.FIRST),
                ("a", "d", "b", Similarity.FIRST),
            ]
        )


def test_repeated_word() -> None:
    """Reject a row that would compare a distance to the diagonal."""
    with pytest.raises(ValueError, match="three distinct words"):
        _ = validate_words.construct([("a", "a", "b", Similarity.FIRST)])
