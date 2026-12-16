"""Reconstruct the two-modifier experiment using Space's Observer and Universe."""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

from space.core.concepts import Similarity
from space.core.observer import Observer
from space.core.question import Question
from space.core.universe import Universe
from space.papers.vocabulary import comparisons
from space.papers.vocabulary.comparisons import Decision

if TYPE_CHECKING:
    from collections.abc import Iterator

# Branches of the selected Open English WordNet paths. Suppress unary nodes.
# A terminal character represents a leaf, including the sense "relative".
KINDS = {
    "cat": "aaabaa",
    "domestic ass": "aaabba",
    "goat": "aaabbb",
    "jungle fowl": "aaaaa",
    "red grouse": "aaaab",
    "relative": "aabaa",
    "grandchild": "aababa",
    "godchild": "aababb",
    "poster child": "aabb",
    "gametoecium": "ab",
    "massager": "ba",
    "singer": "bb",
    "slave": "bc",
    "spokesperson": "bd",
}
MODIFIERS = ("male", "female")


def _common_depth(a: str, b: str) -> int:
    if a == b:
        return len(KINDS[a])
    return next(i for i, c in enumerate(KINDS[a]) if c != KINDS[b][i])


def _triples[T](participants: list[T]) -> Iterator[tuple[T, T, T]]:
    for a in participants:
        for b, c in itertools.combinations([x for x in participants if x != a], 2):
            yield a, b, c


def _compare[T: (int, tuple[bool, int])](first: T, second: T) -> Similarity:
    if first == second:
        return Similarity.EQUAL
    return Similarity.FIRST if first > second else Similarity.SECOND


def kind_decisions() -> list[Decision]:
    """Compare kinds by the depth of their common ancestor."""
    return [
        Decision(a, b, c, _compare(_common_depth(a, b), _common_depth(a, c)))
        for a, b, c in _triples(list(KINDS))
    ]


def make_basis() -> list[Decision]:
    """Add the bisector ties and the two comparisons that set modifier priority."""
    rows = comparisons.compress(kind_decisions())
    x, y = MODIFIERS
    rows.extend(Decision(a, x, y, Similarity.EQUAL) for a in KINDS)
    i, j = min(itertools.combinations(KINDS, 2), key=lambda p: _common_depth(*p))
    rows.append(Decision(i, j, x, Similarity.FIRST))
    rows.append(Decision(x, i, y, Similarity.FIRST))
    return rows


def replay(rows: list[Decision]) -> int:
    """Check every Collection query against the modifier-first tree rule."""
    universe = Universe()
    entities = {k: Observer.create(universe, k) for k in (*KINDS, *MODIFIERS)}
    for a, b, c, answer in rows:
        q = Question(entities[a], entities[b], entities[c])
        Observer.decide(universe, q.with_answer(answer))
    pairs = {
        (k, m): Observer.collect(entities[k], entities[m])
        for k, m in itertools.product(KINDS, MODIFIERS)
    }
    checked = 0
    for a, b, c in _triples(list(pairs)):
        expected = _compare(
            (a[1] == b[1], _common_depth(a[0], b[0])),
            (a[1] == c[1], _common_depth(a[0], c[0])),
        )
        actual = universe.forced(Question(pairs[a], pairs[b], pairs[c]))
        if actual is not expected:
            raise ValueError(f"{a}, {b}, {c} gave {actual}, expected {expected}")
        checked += 1
    return checked
