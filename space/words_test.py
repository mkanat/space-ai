"""Check the word judgments and the comparisons they imply."""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

import pytest

from space import words
from space.core.concepts import Collection, Similarity
from space.core.question import Question
from space.test_utils import geometry

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_numbered_senses(tmp_path: Path) -> None:
    """Only the explicit first sense shares the bare spelling's comparisons."""
    path = tmp_path / "words.csv"
    _ = path.write_text(
        """subject,first,second,similarity
spring,summer,fall,FIRST
spring[1],fall,snow,FIRST
spring[2],bounce,fall,FIRST
""",
        encoding="utf-8",
    )
    universe, entities = words.load(path)
    season = entities["spring"]
    jump = entities["spring[2]"]
    assert season.symbol == jump.symbol == "spring"
    snow = entities["snow"]
    assert (
        universe.forced(Question(season, entities["summer"], snow)) is Similarity.FIRST
    )
    assert universe.forced(Question(jump, entities["bounce"], snow)) is None


def test_word_orderings() -> None:
    """The judgments settle every comparison within each group of words."""
    universe, entities = words.load()
    for fact in universe.decisions:
        assert fact.is_about_entities()
        question = Question(fact.subject, fact.first, fact.second)
        assert universe.forced(question) is fact.similarity

    groups = (
        "cat kitten lion dog puppy wolf man woman car truck bus bicycle",
        "black white gray",
        "breakfast noon midnight",
        "cat dog cattle deer goat horse pig sheep female male young",
    )
    for names in groups:
        group = {entities[name] for name in names.split()}
        for subject in group:
            for first, second in itertools.combinations(group - {subject}, 2):
                assert universe.forced(Question(subject, first, second)) is not None


@pytest.mark.parametrize(
    ("subject", "first", "second", "expected"),
    [
        ("cat", "dog", "man", Similarity.FIRST),
        ("car", "bus", "truck", Similarity.SECOND),
        ("woman", "cat", "dog", Similarity.EQUAL),
        ("white", "gray", "black", Similarity.FIRST),
        ("noon", "breakfast", "midnight", Similarity.FIRST),
        ("sheep", "goat", "pig", Similarity.FIRST),
        ("young", "kitten", "horse", Similarity.FIRST),
        ("apple", "pear", "meat", Similarity.FIRST),
        ("spill the beans", "let the cat out of the bag", "cook", Similarity.FIRST),
        ("cat", "kitten", "sheep", Similarity.FIRST),
        ("cat", "man", "sheep", None),
        ("gray", "cat", "dog", None),
    ],
)
def test_unstated_comparisons(
    subject: str, first: str, second: str, expected: Similarity | None
) -> None:
    """None of these answers is supplied in either order of the alternatives."""
    universe, entities = words.load()
    question = Question(entities[subject], entities[first], entities[second])
    for fact in universe.decisions:
        if fact.subject is question.subject:
            assert {fact.first, fact.second} != {question.first, question.second}
    assert universe.forced(question) is expected


def test_word_collections() -> None:
    """Combine separate word judgments, including three disjoint Collections."""
    u, words_by_name = words.load()
    cat, kitten, lion, dog, puppy, man, car, truck, bicycle = (
        words_by_name[name]
        for name in (
            "cat",
            "kitten",
            "lion",
            "dog",
            "puppy",
            "man",
            "car",
            "truck",
            "bicycle",
        )
    )
    assert u.forced(Question(Collection(cat, kitten), lion, man)) is Similarity.FIRST
    assert u.forced(Question(cat, Collection(kitten, lion), dog)) is Similarity.FIRST
    q = Question(Collection(cat, car), Collection(dog, truck), Collection(man, bicycle))
    assert u.forced(q) is Similarity.FIRST
    assert u.forced(Question(q.subject, q.second, q.first)) is Similarity.SECOND
    tie = Question(
        Collection(cat, kitten),
        Collection(man, car),
        Collection(words_by_name["woman"], truck),
    )
    assert u.forced(tie) is Similarity.EQUAL
    open_question = Question(
        Collection(cat, dog), Collection(kitten, dog), Collection(cat, puppy)
    )
    for question in (open_question, Question(cat, kitten, Collection(cat, dog))):
        assert u.forced(question) is None
        assert geometry.possible(u.decisions, question) == tuple(Similarity)


def test_imported_senses() -> None:
    """A comparison about jumping cannot supply a premise about spring weather."""
    universe, entities = words.load()

    def ask(a: str, b: str, c: str) -> Similarity | None:
        return universe.forced(Question(entities[a], entities[b], entities[c]))

    assert ask("spring[2]", "bounce", "fall[2]") is Similarity.FIRST
    assert ask("spring", "fall", "snow") is Similarity.FIRST
    assert ask("spring", "bounce", "snow") is None
    assert ask("spring[2]", "bounce", "snow") is None
    assert ask("kid", "goat", "sheep") is Similarity.FIRST
    assert ask("kid[2]", "child", "parent") is Similarity.FIRST
    assert ask("pen[2]", "pencil", "paper") is None
