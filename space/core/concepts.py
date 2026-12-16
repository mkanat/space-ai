"""Entities, Collections, Similarity questions and relationships."""

from __future__ import annotations

import dataclasses
import enum
import typing
from fractions import Fraction

if typing.TYPE_CHECKING:
    from collections.abc import Iterator


@typing.final
class Entity:
    """A bare reference. Each creation yields a distinct Entity."""

    __slots__ = ()


type Participant = Entity | Collection


@dataclasses.dataclass(frozen=True, slots=True)
class Collection:
    """A binary grouping that retains both of its original members."""

    left: Participant
    right: Participant


def leaves(p: Participant) -> Iterator[Entity]:
    """Visit the Entities in a description from left to right, including repeats."""
    pending = [p]
    while pending:
        node = pending.pop()
        if isinstance(node, Entity):
            yield node
        else:
            pending.extend((node.right, node.left))


def total_contributions(p: Participant) -> dict[Entity, Fraction]:
    """Sum each Entity's contributions, splitting each Collection equally (§§29 and 30)."""
    result: dict[Entity, Fraction] = {}
    pending = [(p, Fraction(1))]
    while pending:
        node, share = pending.pop()
        if isinstance(node, Entity):
            result[node] = result.get(node, Fraction()) + share
        else:
            half = share / 2
            pending.extend(((node.left, half), (node.right, half)))
    return result


class Similarity(enum.Enum):
    """The subject is more like the first, equally like both, or more like the second."""

    FIRST = enum.auto()
    EQUAL = enum.auto()
    SECOND = enum.auto()


@dataclasses.dataclass(frozen=True, slots=True)
class SimilarityRelationship:
    """A subject's similarity to two alternatives in the supplied order."""

    subject: Participant
    first: Participant
    second: Participant
    similarity: Similarity


@dataclasses.dataclass(frozen=True, slots=True)
class Question:
    """A Similarity question about a subject and two ordered alternatives."""

    subject: Participant
    first: Participant
    second: Participant

    def with_answer(self, similarity: Similarity) -> SimilarityRelationship:
        """Express an answer in the order of this question."""
        return SimilarityRelationship(self.subject, self.first, self.second, similarity)
