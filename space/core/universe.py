"""Entities, explicit decisions and the answers they imply."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.graph.comparison_graph import ComparisonGraph

if TYPE_CHECKING:
    from space.core.concepts import Entity, Similarity
    from space.core.question import Question, SimilarityRelationship


class Universe:
    """Keep explicit decisions and a graph of known comparisons."""

    def __init__(self) -> None:
        """Start with no Entities or decisions."""
        self.entities: list[Entity] = []
        self.decisions: list[SimilarityRelationship] = []
        self._graph: ComparisonGraph = ComparisonGraph(self.decisions)

    def add_decision(self, relationship: SimilarityRelationship) -> None:
        """Record a decision and update the comparison graph."""
        self._graph.add(relationship)

    def forced(self, question: Question) -> Similarity | None:
        """Return the answer shared by every completion, or None for genuine choice."""
        return self._graph.forced(question)
