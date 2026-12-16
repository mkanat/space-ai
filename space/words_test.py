"""Check the word judgments and the comparisons they imply."""

from __future__ import annotations

import itertools

import pytest

from space import words
from space.core.concepts import Question, Similarity

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_word_orderings() -> None:
    """The judgments agree with one another and settle every word comparison."""
    universe, _ = words.load()
    for fact in universe.decisions:
        question = Question(fact.subject, fact.first, fact.second)
        assert universe.forced(question) is fact.similarity

    for subject in universe.entities:
        others = (word for word in universe.entities if word is not subject)
        for first, second in itertools.combinations(others, 2):
            assert universe.forced(Question(subject, first, second)) is not None


@pytest.mark.parametrize(
    ("subject", "first", "second", "expected"),
    [
        ("cat", "dog", "man", Similarity.FIRST),
        ("car", "bus", "truck", Similarity.SECOND),
        ("woman", "cat", "dog", Similarity.EQUAL),
    ],
)
def test_unstated_comparisons(
    subject: str, first: str, second: str, expected: Similarity
) -> None:
    """None of these answers is supplied in either order of the alternatives."""
    universe, entities = words.load()
    question = Question(entities[subject], entities[first], entities[second])
    for fact in universe.decisions:
        if fact.subject is question.subject:
            assert {fact.first, fact.second} != {question.first, question.second}
    assert universe.forced(question) is expected
