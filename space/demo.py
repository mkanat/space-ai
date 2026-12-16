"""Build random consistent Universes and ask what follows from each one."""

from __future__ import annotations

import argparse
import itertools
import random
import sys
from typing import TYPE_CHECKING

from space.core.concepts import Collection, Question, Similarity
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

    # These Collections compare AB/2 with CD/2. This lets us decide the order
    # of two distances that share no Entity (§28).
    a, b, c, d = random.sample(universe.entities, 4)
    ac = Observer.collect(a, c)
    bc = Observer.collect(b, c)
    ad = Observer.collect(a, d)
    bd = Observer.collect(b, d)
    disjoint = Question(ac, bc, ad)
    Observer.decide(universe, disjoint.with_answer(_random_similarity()))

    # Each triple has three possible subjects. Swapping alternatives repeats a question.
    questions: list[Question] = []
    for x, y, z in itertools.combinations(universe.entities, 3):
        questions.extend((Question(x, y, z), Question(y, z, x), Question(z, x, y)))
    random.shuffle(questions)
    for question in questions[2:]:
        if universe.forced(question) is None:
            Observer.decide(universe, question.with_answer(_random_similarity()))

    # Halving both distances preserves the second held-out question. Changing
    # the subject from (A,C) to (B,D) gives a new way to compare AB and CD.
    held = questions[1]
    queries = [
        questions[0],
        Question(
            held.subject,
            Observer.collect(held.subject, held.first),
            Observer.collect(held.subject, held.second),
        ),
        Question(bd, ad, bc),
    ]
    return universe, [(q, universe.forced(q)) for q in queries]


def _show_universe(
    universe: Universe, answers: list[tuple[Question, Similarity | None]]
) -> None:
    names: dict[Participant, str] = dict(zip(universe.entities, "ABCD", strict=True))

    def name(p: Participant) -> str:
        if isinstance(p, Collection):
            return f"({name(p.left)}, {name(p.right)})"
        return names[p]

    _ = sys.stdout.write("Given:\n")
    for fact in universe.decisions:
        statement = _statement(
            name(fact.subject), name(fact.first), name(fact.second), fact.similarity
        )
        _ = sys.stdout.write(f"  {statement}\n")

    for question, answer in answers:
        subject = name(question.subject)
        first = name(question.first)
        second = name(question.second)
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
