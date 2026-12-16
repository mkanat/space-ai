"""Derive forced answers from the order of distances between Entities."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.concepts import Participant, Similarity

if TYPE_CHECKING:
    from space.core.concepts import Question, SimilarityRelationship

type Pair = frozenset[Participant]


def _pairs(q: Question | SimilarityRelationship) -> tuple[Pair, Pair]:
    """Identify the two unordered pairs whose distances are compared."""
    # Distance is symmetric, so (A, B) and (B, A) must share a graph key.
    return frozenset((q.subject, q.first)), frozenset((q.subject, q.second))


class ComparisonGraph:
    """Index distance comparisons, with edges from shorter to longer."""

    def __init__(self) -> None:
        """Start with no comparisons."""
        self._order: dict[Pair, set[Pair]] = {}

    def add(self, relationship: SimilarityRelationship) -> None:
        """Add one directed edge for a strict comparison or both for a tie."""
        first, second = _pairs(relationship)
        if relationship.similarity is not Similarity.SECOND:
            self._order.setdefault(first, set()).add(second)
        if relationship.similarity is not Similarity.FIRST:
            self._order.setdefault(second, set()).add(first)

    def forced(self, question: Question) -> Similarity | None:
        """Return the answer implied by the graph, or None if neither pair is reachable.

        For Entity-only comparisons, T4 (§30) guarantees that None allows
        either strict order or a tie.
        """
        first, second = _pairs(question)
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
