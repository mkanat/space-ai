"""Build random consistent Universes and ask what follows from each one."""

from __future__ import annotations

import argparse
import itertools
import random
import sys
from typing import TYPE_CHECKING

from space.core.concepts import Question, Similarity
from space.core.observer import Observer
from space.core.universe import Universe

if TYPE_CHECKING:
    from space.core.concepts import Participant


def _statement(subject: str, first: str, second: str, choice: Similarity) -> str:
    if choice is Similarity.EQUAL:
        return f"{subject} is equally like {first} and {second}."
    if choice is Similarity.SECOND:
        first, second = second, first
    return f"{subject} is more like {first} than {second}."


def _random_similarity() -> Similarity:
    return random.choice(tuple(Similarity))


def _generate() -> tuple[Universe, list[tuple[Question, Similarity | None]]]:
    """Build one Universe and answer three questions held out of its givens."""
    universe = Universe()
    for _ in range(4):
        _ = Observer.create(universe)

    # Each triple has three possible subjects. Swapping alternatives repeats a question.
    questions: list[Question] = []
    for a, b, c in itertools.combinations(universe.entities, 3):
        questions.extend((Question(a, b, c), Question(b, c, a), Question(c, a, b)))
    random.shuffle(questions)
    queries, givens = questions[:3], questions[3:]

    for question in givens:
        if universe.forced(question) is None:
            Observer.decide(universe, question.with_answer(_random_similarity()))

    return universe, [(q, universe.forced(q)) for q in queries]


def _show_universe(
    universe: Universe, answers: list[tuple[Question, Similarity | None]]
) -> None:
    names: dict[Participant, str] = dict(zip(universe.entities, "ABCD", strict=True))
    _ = sys.stdout.write("Given:\n")
    for fact in universe.relationships:
        statement = _statement(
            names[fact.subject], names[fact.first], names[fact.second], fact.similarity
        )
        _ = sys.stdout.write(f"  {statement}\n")

    for question, answer in answers:
        subject = names[question.subject]
        first = names[question.first]
        second = names[question.second]
        _ = sys.stdout.write(f"\nIs {subject} more like {first} or {second}?\n")
        if answer is None:
            _ = sys.stdout.write("  The given relationships leave this open.\n")
        else:
            _ = sys.stdout.write(f"  {_statement(subject, first, second, answer)}\n")


class _Args(argparse.Namespace):
    benchmark: int | None = None


def run() -> None:
    """Show three Universes or run the same workload silently for profiling."""
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument(
        "--benchmark",
        type=int,
        metavar="COUNT",
        help="Generate COUNT Universes and answer their questions without printing.",
    )
    args = parser.parse_args(namespace=_Args())
    if args.benchmark is not None:
        if args.benchmark < 1:
            parser.error("--benchmark requires a positive count")
        for _ in range(args.benchmark):
            _ = _generate()
        return

    for number in range(1, 4):
        if number > 1:
            _ = sys.stdout.write("\n")
        _ = sys.stdout.write(f"Universe {number}\n")
        _show_universe(*_generate())


if __name__ == "__main__":
    run()
