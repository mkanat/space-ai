"""Audit Collection formation, Participation and new relationships in tests."""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

import pytest

from space.core import concepts
from space.core.concepts import Collection
from space.core.observer import Observer
from space.core.question import Question, SimilarityRelationship
from space.test_utils import regrouping

if TYPE_CHECKING:
    from space.core.concepts import Participant, Similarity
    from space.core.universe import Universe


def _audit(subject: Participant, first: Participant, second: Participant) -> None:
    if any(
        itertools.starmap(
            regrouping.equivalent, itertools.combinations((subject, first, second), 2)
        )
    ):
        pytest.fail("A comparison reused a participant")
    triples = itertools.product(
        concepts.leaves(subject), concepts.leaves(first), concepts.leaves(second)
    )
    if not any(len(set(triple)) == 3 for triple in triples):
        pytest.fail("A comparison needs three distinct participating Entities")


def _same_question(a: SimilarityRelationship, b: SimilarityRelationship) -> bool:
    return regrouping.equivalent(a.subject, b.subject) and (
        (
            regrouping.equivalent(a.first, b.first)
            and regrouping.equivalent(a.second, b.second)
        )
        or (
            regrouping.equivalent(a.first, b.second)
            and regrouping.equivalent(a.second, b.first)
        )
    )


@pytest.fixture
def audit_questions(monkeypatch: pytest.MonkeyPatch) -> None:
    """Check Participation and catch repeated decisions."""
    collection_init = Collection.__init__
    question_init = Question.__init__
    relationship_init = SimilarityRelationship.__init__
    decide = Observer.decide
    entity_questions: set[tuple[Universe, Participant, frozenset[Participant]]] = set()

    def establish(universe: Universe, fact: SimilarityRelationship) -> None:
        # Scanning all prior rows for each word comparison makes the CSV audit quadratic.
        if fact.is_about_entities():
            key = (universe, fact.subject, frozenset((fact.first, fact.second)))
            if key in entity_questions:
                pytest.fail("Attempted to decide the same question twice")
            entity_questions.add(key)
        elif any(_same_question(fact, old) for old in universe.decisions):
            pytest.fail("Attempted to decide the same question twice")
        decide(universe, fact)

    def collection(self: Collection, left: Participant, right: Participant) -> None:
        if regrouping.equivalent(left, right):
            pytest.fail("A Collection needs two distinct participants")
        collection_init(self, left, right)

    def question(
        self: Question, subject: Participant, first: Participant, second: Participant
    ) -> None:
        _audit(subject, first, second)
        question_init(self, subject, first, second)

    def relationship(
        self: SimilarityRelationship,
        subject: Participant,
        first: Participant,
        second: Participant,
        similarity: Similarity,
    ) -> None:
        _audit(subject, first, second)
        relationship_init(self, subject, first, second, similarity)

    monkeypatch.setattr(Collection, "__init__", collection)
    monkeypatch.setattr(Question, "__init__", question)
    monkeypatch.setattr(SimilarityRelationship, "__init__", relationship)
    monkeypatch.setattr(Observer, "decide", staticmethod(establish))
