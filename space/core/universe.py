"""The Entities and explicit Similarity relationships of one universe."""

from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from space.core.concepts import Entity, SimilarityRelationship


@dataclasses.dataclass(eq=False, slots=True)
class Universe:
    """Entities and relationships are appended in the order established."""

    entities: list[Entity] = dataclasses.field(default_factory=list)
    relationships: list[SimilarityRelationship] = dataclasses.field(
        default_factory=list
    )
