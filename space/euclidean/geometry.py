"""Order distances between Entities using transitivity (§23 and T4)."""

from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING

from space.core.concepts import Entity, Similarity
from space.core.observer import Observer

if TYPE_CHECKING:
    from space.core.concepts import Question, SimilarityRelationship
    from space.core.universe import Universe

type Pair = frozenset[Entity]


class ConflictError(ValueError):
    """A proposed decision conflicts with an established or implied answer."""


def _pairs(q: Question | SimilarityRelationship) -> tuple[Pair, Pair]:
    """Identify the two unordered pairs whose distances are compared."""
    if not (
        isinstance(q.subject, Entity)
        and isinstance(q.first, Entity)
        and isinstance(q.second, Entity)
    ):
        raise NotImplementedError("Geometry does not yet support Collections")
    # Distance is symmetric, so (A, B) and (B, A) must share a graph key. That
    # is why these are sets.
    return frozenset((q.subject, q.first)), frozenset((q.subject, q.second))


def _reachable(order: dict[Pair, set[Pair]], start: Pair, end: Pair) -> bool:
    """Follow comparisons from shorter to longer distances, with ties both ways."""
    pending = [start]
    seen: set[Pair] = set()
    while pending:
        pair = pending.pop()
        if pair == end:
            return True
        if pair not in seen:
            seen.add(pair)
            pending.extend(order.get(pair, ()))
    return False


@dataclasses.dataclass(eq=False)
class Geometry:
    """Determine which similarity decisions are consistent with the Universe."""

    universe: Universe

    def forced(self, question: Question) -> Similarity | None:
        """Return the established or implied answer, or None for a free choice."""
        first, second = _pairs(question)
        order: dict[Pair, set[Pair]] = {}
        for fact in self.universe.relationships:
            a, b = _pairs(fact)
            if fact.similarity is not Similarity.SECOND:
                order.setdefault(a, set()).add(b)
            if fact.similarity is not Similarity.FIRST:
                order.setdefault(b, set()).add(a)

        if _reachable(order, first, second):
            if _reachable(order, second, first):
                return Similarity.EQUAL
            return Similarity.FIRST
        if _reachable(order, second, first):
            return Similarity.SECOND
        return None

    def decide(self, question: Question, similarity: Similarity) -> None:
        """Pass the proposed answer to the Observer if the question is open.

        If the answer is forced, accept a match without changing the Universe
        and raise ConflictError on disagreement.

        By T4 (§30), every weak ordering of Entity pairs has a Euclidean realization.
        If the relative order of two distances is still undetermined, either
        distance can be shorter, or they can be equal.
        """
        forced = self.forced(question)
        if forced is None:
            Observer.decide(self.universe, question.with_answer(similarity))
        elif forced is not similarity:
            raise ConflictError("The question already has a different forced answer")
