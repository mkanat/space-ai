"""Build a Universe from the word demo's similarity judgments."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from space.core.concepts import Similarity
from space.core.observer import Observer
from space.core.question import Question
from space.core.universe import Universe

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import TextIO

    from space.core.concepts import Entity


DEFAULT_PATH = Path(__file__).with_name("words.csv")
type Row = tuple[str, str, str, Similarity]


class Decision(NamedTuple):
    """One admissible input row, with the original order of alternatives."""

    subject: str
    first: str
    second: str
    similarity: Similarity


def read_rows(path: Path = DEFAULT_PATH) -> Iterator[Decision]:
    """Read judgments in order, using the bare spelling for sense one."""
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            yield Decision(
                row["subject"].removesuffix("[1]"),
                row["first"].removesuffix("[1]"),
                row["second"].removesuffix("[1]"),
                Similarity[row["similarity"]],
            )


def write_rows(file: TextIO, rows: Iterable[Decision]) -> None:
    """Write decisions in the four-column vocabulary format."""
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(Decision._fields)
    writer.writerows((a, b, c, answer.name) for a, b, c, answer in rows)


def load(path: Path = DEFAULT_PATH) -> tuple[Universe, dict[str, Entity]]:
    """Create one Entity per label, retaining the spelling as its symbol."""
    universe = Universe()
    words: dict[str, Entity] = {}

    def entity(word: str) -> Entity:
        if word not in words:
            spelling = re.sub(r"\[\d+\]$", "", word)
            words[word] = Observer.create(universe, spelling)
        return words[word]

    for a, b, c, answer in read_rows(path):
        question = Question(entity(a), entity(b), entity(c))
        Observer.decide(universe, question.with_answer(answer))
    return universe, words
