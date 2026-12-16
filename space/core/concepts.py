"""Entities, Collections and Similarity relationships (§§3, 5 and 7)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import final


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
