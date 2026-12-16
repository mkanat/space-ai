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
    from space.core.concepts import Entity


def load() -> tuple[Universe, dict[str, Entity]]:
    """Read words.csv, using one Entity per distinct spelling in this demo."""
    universe = Universe()
    words: dict[str, Entity] = {}

    def entity(word: str) -> Entity:
        if word not in words:
            words[word] = Observer.create(universe, word)
        return words[word]

    path = Path(__file__).with_name("words.csv")
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            question = Question(
                entity(row["subject"]), entity(row["first"]), entity(row["second"])
            )
            Observer.decide(
                universe, question.with_answer(Similarity[row["similarity"]])
            )
    return universe, words
