"""Ask the same question in three consistent Universes."""

from __future__ import annotations

import sys

from space.core.concepts import Question, Similarity
from space.core.observer import Observer
from space.core.universe import Universe
from space.euclidean.geometry import Geometry


def _statement(subject: str, first: str, second: str, choice: Similarity) -> str:
    if choice is Similarity.EQUAL:
        return f"{subject} is equally like {first} and {second}."
    if choice is Similarity.SECOND:
        first, second = second, first
    return f"{subject} is more like {first} than {second}."


def run() -> None:
    """Make decisions about A and B and ask what follows for C."""
    _ = sys.stdout.write("Is C more like A or B?\n")
    for i, choice in enumerate(Similarity, 1):
        universe = Universe()
        geometry = Geometry(universe)
        a, b, c = (Observer.create(universe) for _ in range(3))
        question = Question(c, a, b)
        # An unordered pair of Entity distances admits all three comparisons (T4).
        count = len(Similarity) if geometry.forced(question) is None else 1
        _ = sys.stdout.write(f"\nUniverse {i} starts with {count} possible answers.\n")

        geometry.decide(Question(a, b, c), choice)
        geometry.decide(Question(b, c, a), choice)
        _ = sys.stdout.write(f"  {_statement('A', 'B', 'C', choice)}\n")
        _ = sys.stdout.write(f"  {_statement('B', 'C', 'A', choice)}\n")

        forced = geometry.forced(question)
        if forced is None:
            _ = sys.stdout.write("  The question is still open.\n")
        else:
            _ = sys.stdout.write(f"  Therefore {_statement('C', 'A', 'B', forced)}\n")


if __name__ == "__main__":
    run()
