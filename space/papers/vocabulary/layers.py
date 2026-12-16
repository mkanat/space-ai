"""Exact joint compression for comparisons within kinds and within one modifier."""

from __future__ import annotations

import graphlib
import itertools
import math
from typing import TYPE_CHECKING

from space.core.observer import Observer
from space.core.question import Question
from space.core.universe import Universe
from space.papers.vocabulary import comparisons
from space.papers.vocabulary.comparisons import Decision
from space.papers.vocabulary.joint import Code

if TYPE_CHECKING:
    from space.papers.vocabulary.joint import Problem, Recipe


def _project(row: Decision, kinds: dict[str, str]) -> Decision:
    a, b, c, answer = row
    return Decision(kinds.get(a, a), kinds.get(b, b), kinds.get(c, c), answer)


def preserves(problem: Problem, code: Code) -> bool:
    """Replay the lifted comparisons, including questions that must stay open."""
    kinds = {r.name: r.left for r in code.recipes}
    universe = Universe()
    labels = {s: Observer.create(universe, s) for s in problem.names if s not in kinds}

    def make_question(a: str, b: str, c: str) -> Question:
        return Question(*(labels[kinds.get(v, v)] for v in (a, b, c)))

    for a, b, c, answer in code.rows:
        Observer.decide(universe, make_question(a, b, c).with_answer(answer))
    return all(
        universe.forced(make_question(a, b, c)) is answer
        for a, b, c, answer in problem.targets
    ) and all(universe.forced(make_question(*q)) is None for q in problem.keep_open)


def reduce_table(problem: Problem, recipes: tuple[Recipe, ...]) -> Code | None:
    """Find the minimum table for a fixed subset of one layer's recipes."""
    kinds = {r.name: r.left for r in recipes}
    original = {_project(row, kinds): row for row in reversed(problem.targets)}
    try:
        minimal = comparisons.compress(list(original))
    except graphlib.CycleError:
        return None
    code = Code(recipes, tuple(original[row] for row in minimal))
    if problem.keep_open and not preserves(problem, code):
        return None
    return code


def _validate(problem: Problem) -> None:
    derived = {r.name for r in problem.recipes}
    kinds = {r.left for r in problem.recipes}
    modifiers = {r.right for r in problem.recipes}
    if problem.extra:
        raise ValueError("Use the general optimizer for optional external judgments")
    if (
        len(modifiers) != 1
        or derived & kinds
        or modifiers & (derived | kinds)
        or len(derived) != len(problem.recipes)
        or len(kinds) != len(derived)
    ):
        raise ValueError("Expected one modifier and one distinct kind per recipe")
    for row in (*problem.targets, *problem.keep_open):
        triple = set(row[:3])
        if len(triple) != 3 or not (triple <= kinds or triple <= derived):
            raise ValueError("Each triple must lie entirely in one layer")


def _can_skip_mixtures(problem: Problem) -> bool:
    # Identical complete comparisons and a connected minimum basis attain the
    # endpoint bound from §4. No intermediate recipe count can improve it.
    n = len(problem.recipes)
    if problem.keep_open or n < 3:
        return False
    kinds = {r.name: r.left for r in problem.recipes}
    base = {row for row in problem.targets if row.subject not in kinds}
    layer = {_project(row, kinds) for row in problem.targets if row.subject in kinds}
    questions = {(a, frozenset((b, c))) for a, b, c, _ in base}
    if base != layer or len(questions) != n * math.comb(n - 1, 2):
        return False
    try:
        return len(comparisons.compress(list(base))) == math.comb(n, 2) - 1
    except graphlib.CycleError:
        return False


def optimize(problem: Problem, *, enumerate_all: bool = False) -> Code | None:
    """Check both extremes and search mixtures only when they could improve the cost."""
    _validate(problem)
    recipes = problem.recipes
    best = reduce_table(problem, ())
    whole = reduce_table(problem, recipes)
    if whole is not None and (
        best is None or whole.count_bits(problem.names) < best.count_bits(problem.names)
    ):
        best = whole
    if not enumerate_all and _can_skip_mixtures(problem):
        return best
    # One selected recipe renames a vertex, without merging any distance pairs.
    for k in range(1 if enumerate_all else 2, len(recipes)):
        for selected in itertools.combinations(recipes, k):
            code = reduce_table(problem, selected)
            if code is not None and (
                best is None
                or code.count_bits(problem.names) < best.count_bits(problem.names)
            ):
                best = code
    return best
