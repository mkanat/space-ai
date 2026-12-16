"""Entities, Collections, Similarity questions and relationships."""

from __future__ import annotations

import dataclasses
import enum
import typing

if typing.TYPE_CHECKING:
    from collections.abc import Iterator


@typing.final
@dataclasses.dataclass(eq=False)
class Entity:
    """An individual Entity whose optional symbol has no bearing on identity."""

    symbol: str | None = None


type Participant = Entity | Collection


@dataclasses.dataclass(frozen=True)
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


class Similarity(enum.Enum):
    """The subject is more like the first, equally like both, or more like the second."""

    FIRST = enum.auto()
    EQUAL = enum.auto()
    SECOND = enum.auto()


@dataclasses.dataclass(frozen=True)
class SimilarityRelationship:
    """A subject's similarity to two alternatives in the supplied order."""

    subject: Participant
    first: Participant
    second: Participant
    similarity: Similarity


@dataclasses.dataclass(frozen=True)
class Question:
    """A Similarity question about a subject and two ordered alternatives."""

    subject: Participant
    first: Participant
    second: Participant

    def with_answer(self, similarity: Similarity) -> SimilarityRelationship:
        """Express an answer in the order of this question."""
        return SimilarityRelationship(self.subject, self.first, self.second, similarity)
