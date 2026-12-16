"""Derive forced answers from the order of distances between participants."""

from __future__ import annotations

from fractions import Fraction
from typing import TYPE_CHECKING

from space.core import contribution
from space.core.concepts import Entity, Similarity

if TYPE_CHECKING:
    from collections.abc import Iterator

    from space.core.concepts import Question, SimilarityRelationship

type Contributions = frozenset[tuple[Entity, Fraction]]
type Pair = frozenset[Entity] | frozenset[Contributions]


def _difference(
    subject: dict[Entity, int], other: dict[Entity, int]
) -> dict[Entity, int]:
    """Cancel the contributions shared by two participants (§23.1)."""
    result = subject.copy()
    for entity, share in other.items():
        result[entity] = result.get(entity, 0) - share
    return {entity: share for entity, share in result.items() if share}


def _pair(difference: dict[Entity, int], scale: int) -> Pair:
    # Two remaining contributions sum to zero. If they are +scale and
    # -scale, this is exactly the distance between those two Entities.
    if len(difference) == 2 and scale in difference.values():
        return frozenset(difference)

    # Swapping the participants exchanges the positive and negative parts.
    # Distance is symmetric, so both orders must share a graph key.
    positive = frozenset(
        (e, Fraction(v, scale)) for e, v in difference.items() if v > 0
    )
    negative = frozenset(
        (e, Fraction(-v, scale)) for e, v in difference.items() if v < 0
    )
    return frozenset((positive, negative))


def _pairs(q: Question | SimilarityRelationship) -> Iterator[tuple[Pair, Pair]]:
    """Compare the distances at their original scale and cancel any common factor."""
    if (
        isinstance(q.subject, Entity)
        and isinstance(q.first, Entity)
        and isinstance(q.second, Entity)
    ):
        yield frozenset((q.subject, q.first)), frozenset((q.subject, q.second))
        return

    units = contribution.units(q.subject, q.first, q.second)
    subject = contribution.totals(q.subject, units)
    first = _difference(subject, contribution.totals(q.first, units))
    second = _difference(subject, contribution.totals(q.second, units))
    # For example, (A,C) to (B,C) and (A,C) to (A,D) compare AB/2 with CD/2.
    # Divide both by the same factor to preserve their relative lengths.
    scale = max(abs(v) for diff in (first, second) for v in diff.values())
    yield _pair(first, scale), _pair(second, scale)
    if scale != units:
        # Keep the original lengths for chains involving other scales.
        yield _pair(first, units), _pair(second, units)


class ComparisonGraph:
    """Index distance comparisons, with edges from shorter to longer."""

    def __init__(self) -> None:
        """Start with no comparisons."""
        self._order: dict[Pair, set[Pair]] = {}

    def add(self, relationship: SimilarityRelationship) -> None:
        """Add a directed edge for a strict comparison or both directions for a tie."""
        for first, second in _pairs(relationship):
            if relationship.similarity is not Similarity.SECOND:
                self._order.setdefault(first, set()).add(second)
            if relationship.similarity is not Similarity.FIRST:
                self._order.setdefault(second, set()).add(first)

    def forced(self, question: Question) -> Similarity | None:
        """Return the answer implied by the graph, if any.

        T4 (§30) guarantees free choice only when every comparison reduces to
        ordering distances between Entities. Other Collections can impose
        constraints beyond graph reachability.
        """
        for first, second in _pairs(question):
            if self._reachable(first, second):
                if self._reachable(second, first):
                    return Similarity.EQUAL
                return Similarity.FIRST
            if self._reachable(second, first):
                return Similarity.SECOND
        return None

    def _reachable(self, start: Pair, end: Pair) -> bool:
        """Follow comparisons from shorter to longer distances, with ties both ways."""
        pending = [start]
        seen: set[Pair] = set()
        while pending:
            pair = pending.pop()
            if pair == end:
                return True
            if pair not in seen:
                seen.add(pair)
                pending.extend(self._order.get(pair, ()))
        return False
