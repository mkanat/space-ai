"""Entities, established relationships and the answers they imply."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.comparison_graph import ComparisonGraph

if TYPE_CHECKING:
    from space.core.concepts import Entity, Question, Similarity, SimilarityRelationship


class Universe:
    """Keep the comparison graph in step with the established relationships."""

    def __init__(self) -> None:
        """Start with no Entities or relationships."""
        self.entities: list[Entity] = []
        self.relationships: list[SimilarityRelationship] = []
        self._graph: ComparisonGraph = ComparisonGraph()

    def add_relationship(self, relationship: SimilarityRelationship) -> None:
        """Record a relationship and update the comparison graph."""
        self._graph.add(relationship)
        self.relationships.append(relationship)

    def forced(self, question: Question) -> Similarity | None:
        """Return the answer implied by the comparison graph, if any."""
        return self._graph.forced(question)
