"""Entities, Collections, Similarity questions and relationships (§§3, 5 and 7)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import TYPE_CHECKING, final

if TYPE_CHECKING:
    from collections.abc import Iterator


@final
class Entity:
    """A bare reference. Each creation yields a distinct Entity."""

    __slots__ = ()


type Participant = Entity | Collection


@dataclass(frozen=True, slots=True)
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


class Similarity(Enum):
    """The subject is more like the first, equally like both, or more like the second."""

    FIRST = auto()
    EQUAL = auto()
    SECOND = auto()


@dataclass(frozen=True, slots=True)
class SimilarityRelationship:
    """A subject's similarity to two alternatives in the supplied order."""

    subject: Participant
    first: Participant
    second: Participant
    similarity: Similarity


@dataclass(frozen=True, slots=True)
class Question:
    """A Similarity question about a subject and two ordered alternatives."""

    subject: Participant
    first: Participant
    second: Participant

    def with_answer(self, similarity: Similarity) -> SimilarityRelationship:
        """Express an answer in the order of this question."""
        return SimilarityRelationship(self.subject, self.first, self.second, similarity)
