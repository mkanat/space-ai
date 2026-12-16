"""Entities, explicit decisions and the answers they imply."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.comparison_graph import ComparisonGraph

if TYPE_CHECKING:
    from space.core.concepts import Entity, Question, Similarity, SimilarityRelationship


class Universe:
    """Keep the comparison graph in step with the explicit decisions."""

    def __init__(self) -> None:
        """Start with no Entities or decisions."""
        self.entities: list[Entity] = []
        self.decisions: list[SimilarityRelationship] = []
        self._graph: ComparisonGraph = ComparisonGraph()

    def add_decision(self, relationship: SimilarityRelationship) -> None:
        """Record a decision and update the comparison graph."""
        self._graph.add(relationship)
        self.decisions.append(relationship)

    def forced(self, question: Question) -> Similarity | None:
        """Return the answer implied by the comparison graph, if any."""
        return self._graph.forced(question)
