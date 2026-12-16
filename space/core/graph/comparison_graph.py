"""Deduce and cache answers forced by the Universe's decisions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.concepts import Collection, Entity, Similarity
from space.core.graph import agreement, matching
from space.core.question import Question
from space.inference import exact

if TYPE_CHECKING:
    from collections.abc import Iterator

    from space.core.question import Comparison, EntityPair, Pair, SimilarityRelationship


class ComparisonGraph:
    """Index distance comparisons, with edges from shorter to longer."""

    def __init__(self, decisions: list[SimilarityRelationship]) -> None:
        """Share the new Universe's initially empty decision list."""
        self._decisions: list[SimilarityRelationship] = decisions
        self._order: dict[Pair, set[Pair]] = {}
        self._reachable_pairs: dict[EntityPair, set[Pair]] = {}
        self._only_pair_orders: bool = True
        self._pending: list[tuple[Question, Question, Similarity]] = []

    def add(self, relationship: SimilarityRelationship) -> None:
        """Record one explicit decision and propagate its consequences."""
        if self._only_pair_orders:
            self._only_pair_orders = relationship.compares_entity_distances()
        self._record(relationship)
        while (deduction := self._deduce_next_member_answer()) is not None:
            self._record(deduction)
        self._decisions.append(relationship)

    def _record(self, relationship: SimilarityRelationship) -> None:
        self._cache_answer(relationship)
        members = relationship.form_member_questions()
        if members is not None:
            self._pending.append((*members, relationship.similarity))

    def _deduce_next_member_answer(self) -> SimilarityRelationship | None:
        """Keep a Collection answer pending until either member is known."""
        for i in reversed(range(len(self._pending))):
            left, right, whole = self._pending[i]
            for member, other in ((left, right), (right, left)):
                known = self._infer_from_paths_and_agreement(member)
                if known is None:
                    continue
                del self._pending[i]
                answer = agreement.infer_member_answer(whole, known)
                if (
                    answer is not None
                    and self._infer_from_paths_and_agreement(other) is None
                ):
                    return other.with_answer(answer)
                break
        return None

    def _cache_answer(self, relationship: SimilarityRelationship) -> None:
        """Add a directed edge for a strict comparison or both directions for a tie."""
        for first, second in relationship.iter_comparisons():
            # A new edge can extend an existing path only if that path
            # already reaches one of its endpoints.
            if any(
                first in reached or second in reached
                for reached in self._reachable_pairs.values()
            ):
                self._reachable_pairs.clear()
            if relationship.similarity is not Similarity.SECOND:
                self._order.setdefault(first, set()).add(second)
            if relationship.similarity is not Similarity.FIRST:
                self._order.setdefault(second, set()).add(first)

    def forced(self, question: Question) -> Similarity | None:
        """Return the answer shared by all completions, or None for genuine choice."""
        answer = self._infer_from_paths_and_agreement(question)
        if answer is not None:
            return answer

        if question.is_about_entities():
            # With only Entity distance orders, a missing path means free choice (§30).
            if self._only_pair_orders:
                return None
        else:
            terms = question.expand_squared_distance_difference()
            for pair in terms:
                if pair not in self._reachable_pairs:
                    self._reachable_pairs[pair] = set(self._iter_reachable_pairs(pair))
            answer = matching.infer_answer(terms, self._reachable_pairs)
            if answer is None:
                answer = self._infer_midpoint_preference(question)
            if answer is None and self._only_pair_orders and self._proves_open(terms):
                return None

        if answer is None:
            answer = exact.infer_answer(self._decisions, question)
        if answer is not None:
            self._cache_answer(question.with_answer(answer))
        return answer

    def _proves_open(self, terms: Comparison) -> bool:
        """Check whether the distance orders allow an unmatched sum to take both signs."""
        total = sum(terms.values())
        if total == 0:
            # Matching is complete when a common shift cancels (§30).
            return True
        # Near an equilateral drawing the sign is that of the coefficient sum.
        # A pair with no predecessors can be arbitrarily short while every
        # other separation stays nearly equal. Does that reverse the sign?
        return any(
            total * (total - coefficient) < 0
            and not any(pair in targets for targets in self._order.values())
            for pair, coefficient in terms.items()
        )

    def _infer_midpoint_preference(self, question: Question) -> Similarity | None:
        """If C favors B over A, A favors (A,B) over C."""
        match question:
            case Question(Entity() as a, Entity() as c, Collection() as midpoint):
                choice = Similarity.SECOND
            case Question(Entity() as a, Collection() as midpoint, Entity() as c):
                choice = Similarity.FIRST
            case _:
                return None
        if midpoint.left is a:
            b = midpoint.right
        elif midpoint.right is a:
            b = midpoint.left
        else:
            return None
        # Participation of the original question gives three distinct Entities.
        # BC < AC implies AB ≤ AC + BC < 2 AC.
        if (
            isinstance(b, Entity)
            and self._infer_from_paths_and_agreement(Question(c, b, a))
            is Similarity.FIRST
        ):
            return choice
        return None

    def _infer_from_paths_and_agreement(self, question: Question) -> Similarity | None:
        """Follow existing paths and combine member answers by Agreement."""
        for first, second in question.iter_comparisons():
            if second in self._iter_reachable_pairs(first):
                if first in self._iter_reachable_pairs(second):
                    return Similarity.EQUAL
                return Similarity.FIRST
            if first in self._iter_reachable_pairs(second):
                return Similarity.SECOND
        members = question.form_member_questions()
        if members is None:
            return None
        left, right = members
        a, b = (
            self._infer_from_paths_and_agreement(left),
            self._infer_from_paths_and_agreement(right),
        )
        if a is not None and b is not None:
            answer = agreement.infer_collection_answer(a, b)
            if answer is not None:
                self._cache_answer(question.with_answer(answer))
            return answer
        return None

    def _iter_reachable_pairs(self, start: Pair) -> Iterator[Pair]:
        """Follow comparisons from shorter to longer distances, with ties both ways."""
        pending = [start]
        seen: set[Pair] = set()
        while pending:
            pair = pending.pop()
            if pair not in seen:
                yield pair
                seen.add(pair)
                pending.extend(self._order.get(pair, ()))
