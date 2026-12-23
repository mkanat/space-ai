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
    from space.core.concepts import Entity, Participant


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


def _show_answer(
    question: Question, answer: Similarity | None, labels: list[str] | None = None
) -> None:
    # An Entity's symbol alone omits the sense number supplied at the command line.
    subject, first, second = labels or (
        _name(question.subject),
        _name(question.first),
        _name(question.second),
    )
    _ = sys.stdout.write(f"\nIs {subject} more like {first} or {second}?\n")
    if answer is None:
        _ = sys.stdout.write("  I can't deduce an answer.\n")
    else:
        _ = sys.stdout.write(f"  {_statement(subject, first, second, answer)}\n")


def _make_midpoint_questions(a: Entity, b: Entity, c: Entity) -> list[Question]:
    midpoint = Observer.collect(a, b)
    return [
        Question(a, c, midpoint),
        Question(a, Observer.collect(a, midpoint), c),
        Question(midpoint, c, a),
        Question(b, c, Observer.collect(b, midpoint)),
    ]


def _make_word_questions(entities: dict[str, Entity]) -> list[Question]:
    cat, kitten, dog, puppy = (entities[w] for w in ("cat", "kitten", "dog", "puppy"))
    man, woman, car, truck = (entities[w] for w in ("man", "woman", "car", "truck"))
    cats = Observer.collect(cat, kitten)
    dogs = Observer.collect(dog, puppy)
    pets = Observer.collect(cats, dogs)
    people = Observer.collect(man, woman)
    return [
        Question(cat, dog, man),
        Question(car, entities["bus"], truck),
        Question(woman, cat, dog),
        Question(entities["white"], entities["gray"], entities["black"]),
        Question(entities["noon"], entities["breakfast"], entities["midnight"]),
        Question(entities["young"], entities["kitten"], entities["horse"]),
        Question(entities["apple"], entities["pear"], entities["meat"]),
        Question(
            entities["spill the beans"],
            entities["let the cat out of the bag"],
            entities["cook"],
        ),
        Question(entities["gray"], cat, dog),
        Question(cats, entities["lion"], man),
        Question(cats, man, woman),
        Question(pets, man, car),
        Question(cat, Observer.collect(kitten, entities["lion"]), dog),
        Question(cats, dogs, people),
        Question(pets, Observer.collect(entities["lion"], entities["wolf"]), people),
        Question(cats, Observer.collect(man, car), Observer.collect(woman, truck)),
        Question(
            Observer.collect(cat, car),
            Observer.collect(dog, truck),
            Observer.collect(man, entities["bicycle"]),
        ),
        Question(cat, kitten, Observer.collect(cat, dog)),
        # Keep these triangles independent so exact midpoint inference only
        # needs to consider the three distances in each example.
        *_make_midpoint_questions(
            entities["ice cold"], entities["piping hot"], entities["lukewarm"]
        ),
        *_make_midpoint_questions(
            entities["free of charge"],
            entities["worth a fortune"],
            entities["dirt cheap"],
        ),
    ]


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
        queries = _make_word_questions(entities)
        _ = sys.stdout.write("These questions were left out of the file.\n")
    for question in queries:
        _show_answer(question, universe.forced(question), labels)


def _generate() -> tuple[Universe, list[tuple[Question, Similarity | None]]]:
    """Build one Universe from Entity judgments and ask about Entities and Collections."""
    universe = Universe()
    for symbol in "ABCD":
        _ = Observer.create(universe, symbol)

    # Each triple has three possible subjects. Swapping alternatives repeats a question.
    questions: list[Question] = []
    for x, y, z in itertools.combinations(universe.entities, 3):
        questions.extend((Question(x, y, z), Question(y, z, x), Question(z, x, y)))
    random.shuffle(questions)
    for question in questions[2:]:
        if universe.forced(question) is None:
            Observer.decide(universe, question.with_answer(_random_similarity()))

    a, b, c, d = random.sample(universe.entities, 4)
    ac = Observer.collect(a, c)
    held = questions[1]
    queries = [
        questions[0],
        # Halving both distances preserves the second held-out question.
        Question(
            held.subject,
            Observer.collect(held.subject, held.first),
            Observer.collect(held.subject, held.second),
        ),
        # Compare AB/2 with CD/2, two distances that share no Entity (§28).
        Question(ac, Observer.collect(b, c), Observer.collect(a, d)),
        Question(ac, b, d),
        Question(Observer.collect(ac, Observer.collect(b, d)), a, b),
    ]
    queries.append(_make_triangle_question(universe))
    return universe, [(q, universe.forced(q)) for q in queries]


def _make_triangle_question(universe: Universe) -> Question:
    """Add an independent triangle and ask about an unjudged midpoint distance."""
    a, b, c = random.sample([Observer.create(universe, symbol) for symbol in "EFG"], 3)
    # BC < AC < AB, consistent with C lying between the midpoint and B.
    Observer.decide(universe, Question(c, b, a).with_answer(Similarity.FIRST))
    Observer.decide(universe, Question(a, c, b).with_answer(Similarity.FIRST))

    midpoint = Observer.collect(a, b)
    return random.choice(
        (
            Question(a, Observer.collect(a, midpoint), c),
            Question(midpoint, c, a),
        )
    )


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
