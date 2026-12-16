"""Build random consistent Universes and ask what follows from each one."""

from __future__ import annotations

import itertools
import random
import sys
from typing import TYPE_CHECKING

from space.core.concepts import Question, Similarity
from space.core.observer import Observer
from space.core.universe import Universe
from space.euclidean.geometry import Geometry

if TYPE_CHECKING:
    from space.core.concepts import Participant


def _statement(subject: str, first: str, second: str, choice: Similarity) -> str:
    if choice is Similarity.EQUAL:
        return f"{subject} is equally like {first} and {second}."
    if choice is Similarity.SECOND:
        first, second = second, first
    return f"{subject} is more like {first} than {second}."


def _show_universe() -> None:
    universe = Universe()
    geometry = Geometry(universe)
    names: dict[Participant, str] = {Observer.create(universe): name for name in "ABCD"}

    # Each triple has three possible subjects. Swapping alternatives repeats a question.
    questions: list[Question] = []
    for a, b, c in itertools.combinations(universe.entities, 3):
        questions.extend((Question(a, b, c), Question(b, c, a), Question(c, a, b)))
    rng = random.SystemRandom()
    rng.shuffle(questions)
    queries, givens = questions[:3], questions[3:]

    for question in givens:
        if geometry.forced(question) is None:
            geometry.decide(question, rng.choice(tuple(Similarity)))

    _ = sys.stdout.write("Given:\n")
    for fact in universe.relationships:
        statement = _statement(
            names[fact.subject], names[fact.first], names[fact.second], fact.similarity
        )
        _ = sys.stdout.write(f"  {statement}\n")

    for question in queries:
        subject = names[question.subject]
        first = names[question.first]
        second = names[question.second]
        _ = sys.stdout.write(f"\nIs {subject} more like {first} or {second}?\n")
        answer = geometry.forced(question)
        if answer is None:
            _ = sys.stdout.write("  The given relationships leave this open.\n")
        else:
            _ = sys.stdout.write(f"  {_statement(subject, first, second, answer)}\n")


def run() -> None:
    """Show three independent Universes with random decisions and questions."""
    for number in range(1, 4):
        if number > 1:
            _ = sys.stdout.write("\n")
        _ = sys.stdout.write(f"Universe {number}\n")
        _show_universe()


if __name__ == "__main__":
    run()
