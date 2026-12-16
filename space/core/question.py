"""Similarity questions and the comparisons they express."""

from __future__ import annotations

import dataclasses
import itertools
from fractions import Fraction
from typing import TYPE_CHECKING

from space.core import contribution
from space.core.concepts import Collection, Entity, Participant

if TYPE_CHECKING:
    from collections.abc import Iterator

    from space.core.concepts import Similarity

type EntityPair = frozenset[Entity]
type Comparison = dict[EntityPair, int]
type _Shares = dict[Entity, int]
type _NormalizedShares = frozenset[tuple[Entity, Fraction]]
type Pair = frozenset[Participant] | frozenset[_NormalizedShares]


@dataclasses.dataclass(frozen=True)
class Question:
    """A Similarity question about a subject and two ordered alternatives."""

    subject: Participant
    first: Participant
    second: Participant

    def is_about_entities(self) -> bool:
        """Return whether all three participants are individual Entities."""
        return (
            isinstance(self.subject, Entity)
            and isinstance(self.first, Entity)
            and isinstance(self.second, Entity)
        )

    def with_answer(self, similarity: Similarity) -> SimilarityRelationship:
        """Express an answer in the order of this question."""
        return SimilarityRelationship(self.subject, self.first, self.second, similarity)

    def form_member_questions(self) -> tuple[Question, Question] | None:
        """Form both Agreement premises only when Participation allows them (§27)."""
        subject = self.subject
        if not isinstance(subject, Collection):
            return None
        first, second = self.first, self.second
        units = contribution.units(subject, first, second)
        alternatives = (
            contribution.totals(first, units),
            contribution.totals(second, units),
        )
        entities = alternatives[0].keys() | alternatives[1].keys()
        for member in (subject.left, subject.right):
            shares = contribution.totals(member, units)
            if shares in alternatives or len(shares.keys() | entities) < 3:
                return None
        return (
            Question(subject.left, first, second),
            Question(subject.right, first, second),
        )

    def _compute_contribution_differences(self) -> tuple[int, _Shares, _Shares]:
        """Subtract each alternative from the subject using one common denominator."""
        units = contribution.units(self.subject, self.first, self.second)
        subject = contribution.totals(self.subject, units)
        first = _subtract(subject, contribution.totals(self.first, units))
        second = _subtract(subject, contribution.totals(self.second, units))
        return units, first, second

    def compares_entity_distances(self) -> bool:
        """Check whether both distances reduce to Entity pairs at the same scale."""
        if self.is_about_entities():
            return True
        _, first, second = self._compute_contribution_differences()
        if len(first) != 2 or len(second) != 2:
            return False
        # Each difference sums to zero, so two entries must be +k and -k.
        return max(first.values()) == max(second.values())

    def iter_comparisons(self) -> Iterator[tuple[Pair, Pair]]:
        """Yield normalized distance keys, then the original keys if the scale changed."""
        if self.is_about_entities():
            yield (
                frozenset((self.subject, self.first)),
                frozenset((self.subject, self.second)),
            )
            return

        units, first, second = self._compute_contribution_differences()
        # For example, (A,C) to (B,C) and (A,C) to (A,D) compare AB/2 with CD/2.
        # Divide both by the same factor to preserve their relative lengths.
        scale = max(abs(v) for diff in (first, second) for v in diff.values())
        yield _make_pair(first, scale), _make_pair(second, scale)
        if scale != units:
            # Keep the original lengths for chains involving other scales.
            yield _make_pair(first, units), _make_pair(second, units)

    def expand_squared_distance_between_alternatives(self) -> Comparison:
        """Expand the alternatives' squared separation after clearing denominators."""
        units = contribution.units(self.first, self.second)
        first = contribution.totals(self.first, units)
        second = contribution.totals(self.second, units)
        return _expand_squared_distance(_subtract(first, second))

    def expand_squared_distance_difference(self) -> Comparison:
        """Expand the first squared distance minus the second into Entity pairs.

        Each pair maps to the integer coefficient of its squared distance after
        clearing denominators. For A comparing (A, B) with C, the result represents
        AB² - 4 AC². A negative sum favors the first alternative.
        """
        _, first, second = self._compute_contribution_differences()
        return _subtract(
            _expand_squared_distance(first), _expand_squared_distance(second)
        )


@dataclasses.dataclass(frozen=True)
class SimilarityRelationship(Question):
    """An answered similarity question."""

    similarity: Similarity


def _subtract[K](left: dict[K, int], right: dict[K, int]) -> dict[K, int]:
    """Subtract contributions or distance coefficients, dropping cancelled terms."""
    result = left.copy()
    for key, value in right.items():
        result[key] = result.get(key, 0) - value
    return {key: value for key, value in result.items() if value}


def _make_pair(difference: _Shares, scale: int) -> Pair:
    """Give a distance the same key in either direction."""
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


def _expand_squared_distance(difference: _Shares) -> Comparison:
    """Express a squared contribution difference as a sum over Entity pairs."""
    # The entries sum to zero, so |sum c_i p_i|² equals
    # -sum_{i<j} c_i c_j |p_i-p_j|².
    return {
        frozenset((i, j)): -x * y
        for (i, x), (j, y) in itertools.combinations(difference.items(), 2)
    }
