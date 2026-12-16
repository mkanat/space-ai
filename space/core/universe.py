"""The Entities and explicit Similarity relationships of one universe."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from space.core.concepts import Entity, SimilarityRelationship


@dataclass(eq=False, slots=True)
class Universe:
    """List order has no axiomatic meaning. Conflicting relationships can coexist."""

    entities: list[Entity] = field(default_factory=list)
    relationships: list[SimilarityRelationship] = field(default_factory=list)
