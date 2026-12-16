"""The Observer's operations on Entities, Collections and relationships."""

from __future__ import annotations

import typing

from space.core.concepts import Collection, Entity

if typing.TYPE_CHECKING:
    from space.core.concepts import Participant
    from space.core.question import SimilarityRelationship
    from space.core.universe import Universe


@typing.final
class Observer:
    """Stateless operations. Each decision establishes a Similarity relationship."""

    @staticmethod
    def create(universe: Universe, symbol: str | None = None) -> Entity:
        """Create a distinct Entity with an optional symbol."""
        entity = Entity(symbol)
        universe.entities.append(entity)
        return entity

    @staticmethod
    def collect(x: Participant, y: Participant) -> Collection:
        """Consider two distinct participants together without creating an Entity."""
        return Collection(x, y)

    @staticmethod
    def decide(universe: Universe, relationship: SimilarityRelationship) -> None:
        """Record the decision for one new question."""
        universe.add_decision(relationship)
