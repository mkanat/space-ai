"""Time joint encodings, including a workload drawn from the live word demo."""

from __future__ import annotations

import concurrent.futures
import csv
import itertools
import sys
import time
from typing import TYPE_CHECKING

from space import words
from space.core.concepts import Similarity
from space.core.question import Question
from space.papers.vocabulary import joint, layers, modifiers
from space.papers.vocabulary.comparisons import Decision
from space.papers.vocabulary.joint import Problem, Recipe

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from space.papers.vocabulary.joint import Code


def make_animal_problem() -> Problem:
    """Ask every within-group triple for six kinds and six corresponding young."""
    universe, entities = words.load()
    kinds = ("dog", "wolf", "lion", "horse", "goat", "deer")
    young = ("puppy", "wolf pup", "lion cub", "foal", "kid", "fawn")
    recipes = tuple(Recipe(y, k, "young") for y, k in zip(young, kinds, strict=True))
    rows: list[Decision] = []
    unanswered: list[joint.Triple] = []
    for group in (kinds, young):
        for a in group:
            for b, c in itertools.combinations([w for w in group if w != a], 2):
                answer = universe.forced(
                    Question(entities[a], entities[b], entities[c])
                )
                if answer is None:
                    unanswered.append((a, b, c))
                else:
                    rows.append(Decision(a, b, c, answer))
    return Problem(
        (*kinds, *young, "young"), recipes, tuple(rows), keep_open=tuple(unanswered)
    )


def make_tree_problem(n: int) -> Problem:
    """Repeat the first paper's kind ordering under a single modifier."""
    kinds = tuple(modifiers.KINDS)[:n]
    names = {v: f"male {v}" for v in kinds}
    recipes = tuple(Recipe(names[v], v, "male") for v in kinds)
    base = tuple(r for r in modifiers.kind_decisions() if set(r[:3]) <= names.keys())
    other = tuple(
        Decision(names[a], names[b], names[c], answer) for a, b, c, answer in base
    )
    return Problem((*kinds, *names.values(), "male"), recipes, base + other)


def discover() -> Problem:
    """Offer every pair as a possible recipe for each of four names."""
    names = tuple("abcx")
    recipes = tuple(
        Recipe(v, i, j)
        for v in names
        for i, j in itertools.combinations([x for x in names if x != v], 2)
    )
    targets = tuple(
        Decision(a, b, "c", Similarity.FIRST) for a, b in ("ab", "ba", "ax", "bx")
    )
    return Problem(names, recipes, targets)


def make_nested_problem() -> Problem:
    """Let a stored preference imply two more through nested midpoints."""
    return Problem(
        ("a", "b", "c", "half", "quarter"),
        (Recipe("half", "a", "b"), Recipe("quarter", "a", "half")),
        tuple(
            Decision("a", v, "c", Similarity.FIRST) for v in ("b", "half", "quarter")
        ),
    )


def make_anchor_problem(count: int) -> Problem:
    """Replicate the nested example around one common Entity."""
    template = make_nested_problem()

    def label(s: str, i: int) -> str:
        return s if s == "a" else f"{s}{i}"

    return Problem(
        ("a", *(label(s, i) for i in range(count) for s in template.names[1:])),
        tuple(
            Recipe(label(v, i), label(x, i), label(y, i))
            for i in range(count)
            for v, x, y in template.recipes
        ),
        tuple(
            Decision(label(a, i), label(b, i), label(c, i), answer)
            for i in range(count)
            for a, b, c, answer in template.targets
        ),
    )


def _iter_cases() -> Iterator[
    tuple[str, Problem, str, Callable[[Problem], Code | None]]
]:
    def enumerate_plans(problem: Problem) -> Code | None:
        return layers.optimize(problem, enumerate_all=True)

    yield "blind", discover(), "general", joint.optimize
    yield "nested", make_nested_problem(), "general", joint.optimize
    animals = make_animal_problem()
    yield "known", animals._replace(keep_open=()), "graph", layers.optimize
    yield "with_open", animals, "graph", layers.optimize
    for n in (3, 6, 9, 14):
        tree = make_tree_problem(n)
        if n == 3:
            yield f"tree{n}", tree, "general", joint.optimize
        if n <= 9:
            yield f"tree{n}", tree, "enumerate", enumerate_plans
        yield f"tree{n}", tree, "bound", layers.optimize

    nested = make_anchor_problem(16)
    yield "anchor16", nested, "blocks", lambda p: joint.optimize_blocks(p, "a")
    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as pool:
        yield (
            "anchor16",
            nested,
            "workers8",
            lambda p: joint.optimize_blocks(p, "a", pool),
        )


def _replay(problem: Problem, code: Code) -> bool:
    universe, names = joint.restore(problem.names, code)
    return all(
        universe.forced(Question(names[a], names[b], names[c])) is answer
        for a, b, c, answer in problem.targets
    )


def main() -> None:
    """Emit one CSV row per measured run after verifying the decoded answers."""
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        (
            "case",
            "method",
            "trial",
            "seconds",
            "seeds",
            "recipes",
            "rows",
            "bits",
            "baseline_bits",
        )
    )
    costs: dict[str, int] = {}
    for case, problem, method, solve in _iter_cases():
        baseline = layers.reduce_table(problem, ())
        if baseline is None:
            raise ValueError(case)
        for trial in range(6):
            start = time.perf_counter()
            result = solve(problem)
            elapsed = time.perf_counter() - start
            if result is None:
                raise ValueError(case)
            bits = result.encode(problem.names)
            decoded = joint.decode(problem.names, bits)
            check = (
                _replay if case in {"blind", "nested", "anchor16"} else layers.preserves
            )
            if costs.setdefault(case, len(bits)) != len(bits) or not check(
                problem, decoded
            ):
                raise ValueError(f"Failed replay or unequal optima for {case}")
            if trial:
                out.writerow(
                    (
                        case,
                        method,
                        trial,
                        elapsed,
                        len(problem.names) - len(result.recipes),
                        len(result.recipes),
                        len(result.rows),
                        len(bits),
                        baseline.count_bits(problem.names),
                    )
                )


if __name__ == "__main__":
    main()
