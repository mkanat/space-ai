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


def test_missing_distance() -> None:
    """A distance missing from the file leaves an Entity question open."""
    with pytest.raises(ValueError, match="never occur"):
        _ = validate_words.construct([("a", "b", "c", Similarity.FIRST)], complete=True)


def test_open_order() -> None:
    """Two distances at the same rank in one drawing need not be tied."""
    rows = [
        ("a", "b", "c", Similarity.FIRST),
        ("b", "a", "c", Similarity.FIRST),
    ]
    with pytest.raises(ValueError, match="is 'c' closer"):
        _ = validate_words.construct(rows, complete=True)


def test_transitive_order() -> None:
    """An omitted Entity comparison can follow through a different subject."""
    rows = [
        ("a", "b", "c", Similarity.FIRST),
        ("c", "a", "b", Similarity.FIRST),
    ]
    _ = validate_words.construct(rows, complete=True)


def test_equal_distances() -> None:
    """Two ties force the third Entity comparison to be a tie."""
    rows = [
        ("a", "b", "c", Similarity.EQUAL),
        ("c", "a", "b", Similarity.EQUAL),
    ]
    _ = validate_words.construct(rows, complete=True)
