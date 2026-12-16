"""The Observer's operations on Entities, Collections and relationships."""

from __future__ import annotations

import typing

from space.core.concepts import Collection, Entity

if typing.TYPE_CHECKING:
    from space.core.concepts import Participant, SimilarityRelationship
    from space.core.universe import Universe


@typing.final
class Observer:
    """Stateless operations. Each decision establishes a Similarity relationship."""

    __slots__ = ()

    @staticmethod
    def create(universe: Universe) -> Entity:
        """Create one Entity in the supplied universe."""
        entity = Entity()
        universe.entities.append(entity)
        return entity

    @staticmethod
    def collect(x: Participant, y: Participant) -> Collection:
        """Consider two distinct participants together without creating an Entity."""
        return Collection(x, y)

    @staticmethod
    def decide(universe: Universe, *relationships: SimilarityRelationship) -> None:
        """Record the first and only decision for each question."""
        universe.relationships.extend(relationships)
