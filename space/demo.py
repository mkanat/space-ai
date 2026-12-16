"""Ask what follows from random decisions or the judgments in words.csv."""

from __future__ import annotations

import argparse
import itertools
import random
import sys
from typing import TYPE_CHECKING

from space import words
from space.core.concepts import Collection, Similarity
from space.core.observer import Observer
from space.core.question import Question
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


def _name(p: Participant) -> str:
    if isinstance(p, Collection):
        return f"({_name(p.left)}, {_name(p.right)})"
    return str(p.symbol)


def _show_answer(question: Question, answer: Similarity | None) -> None:
    subject = _name(question.subject)
    first = _name(question.first)
    second = _name(question.second)
    _ = sys.stdout.write(f"\nIs {subject} more like {first} or {second}?\n")
    if answer is None:
        _ = sys.stdout.write("  I can't deduce an answer.\n")
    else:
        _ = sys.stdout.write(f"  {_statement(subject, first, second, answer)}\n")


def _show_words(labels: list[str], parser: argparse.ArgumentParser) -> None:
    universe, entities = words.load()
    if labels and (
        len(labels) != 3
        or len(set(labels)) != 3
        or any(word not in entities for word in labels)
    ):
        parser.error(f"Choose three distinct words from {', '.join(entities)}")

    _ = sys.stdout.write(
        f"{len(entities)} words, {len(universe.decisions)} decisions in words.csv\n"
    )
    if labels:
        subject, first, second = (entities[label] for label in labels)
        queries = [Question(subject, first, second)]
    else:
        cat = entities["cat"]
        dog = entities["dog"]
        man = entities["man"]
        car = entities["car"]
        truck = entities["truck"]
        kitten = entities["kitten"]
        queries = [
            Question(cat, dog, man),
            Question(car, entities["bus"], truck),
            Question(entities["woman"], cat, dog),
            Question(Observer.collect(cat, kitten), entities["lion"], man),
            Question(
                Observer.collect(cat, car),
                Observer.collect(dog, truck),
                Observer.collect(man, entities["bicycle"]),
            ),
            Question(cat, kitten, Observer.collect(cat, dog)),
        ]
        _ = sys.stdout.write("These questions were left out of the file.\n")
    for question in queries:
        _show_answer(question, universe.forced(question))


def _generate() -> tuple[Universe, list[tuple[Question, Similarity | None]]]:
    """Build one Universe and answer three questions held out of its givens."""
    universe = Universe()
    for symbol in "ABCD":
        _ = Observer.create(universe, symbol)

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
    _ = sys.stdout.write("Given:\n")
    for fact in universe.decisions:
        statement = _statement(
            _name(fact.subject), _name(fact.first), _name(fact.second), fact.similarity
        )
        _ = sys.stdout.write(f"  {statement}\n")

    for question, answer in answers:
        _show_answer(question, answer)


class _Args(argparse.Namespace):
    benchmark: int | None = None
    words: list[str] | None = None


def run() -> None:
    """Run the word demo, random Universes, or a silent benchmark."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    _ = mode.add_argument(
        "--words",
        nargs="*",
        metavar="WORD",
        help="Ask questions absent from words.csv or supply a subject and two alternatives.",
    )
    _ = mode.add_argument(
        "--benchmark",
        type=int,
        metavar="COUNT",
        help="Generate COUNT Universes and answer their questions without printing.",
    )
    args = parser.parse_args(namespace=_Args())
    if args.words is not None:
        _show_words(args.words, parser)
        return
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
