"""Build a Universe from the word demo's similarity judgments."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import TYPE_CHECKING

from space.core.concepts import Similarity
from space.core.observer import Observer
from space.core.question import Question
from space.core.universe import Universe

if TYPE_CHECKING:
    from collections.abc import Iterator

    from space.core.concepts import Entity


DEFAULT_PATH = Path(__file__).with_name("words.csv")
type Row = tuple[str, str, str, Similarity]


def read_rows(path: Path = DEFAULT_PATH) -> Iterator[Row]:
    """Read the judgments in file order, preserving both alternatives."""
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            yield (
                row["subject"],
                row["first"],
                row["second"],
                Similarity[row["similarity"]],
            )


def load() -> tuple[Universe, dict[str, Entity]]:
    """Read words.csv, using one Entity per distinct spelling in this demo."""
    universe = Universe()
    words: dict[str, Entity] = {}

    def entity(word: str) -> Entity:
        if word not in words:
            words[word] = Observer.create(universe, word)
        return words[word]

    for a, b, c, answer in read_rows():
        question = Question(entity(a), entity(b), entity(c))
        Observer.decide(universe, question.with_answer(answer))
    return universe, words
