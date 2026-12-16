"""Check the common-modifier shortcut and the open-question contract."""

from __future__ import annotations

import itertools

from space import validate_words
from space.core.concepts import Similarity
from space.papers.vocabulary import joint, joint_benchmark, layers


def test_complete_layer() -> None:
    """Compare enumeration with the endpoint bound and the unrestricted geometric oracle."""
    problem = joint_benchmark.make_tree_problem(3)
    optimum = layers.optimize(problem)
    assert optimum is not None
    assert optimum.count_bits(problem.names) == 50
    assert joint.check(problem, optimum)
    general = joint.optimize(problem)
    assert general is not None
    assert general.count_bits(problem.names) == optimum.count_bits(problem.names)
    for n in range(4):
        for recipes in itertools.combinations(problem.recipes, n):
            code = layers.reduce_table(problem, recipes)
            assert code is not None
            assert joint.check(problem, code)
    larger = joint_benchmark.make_tree_problem(6)
    assert layers.optimize(larger) == layers.optimize(larger, enumerate_all=True)


def _check_size(problem: joint.Problem, expected: int) -> None:
    best = layers.optimize(problem)
    assert best is not None
    assert best.count_bits(problem.names) == expected
    assert best == layers.optimize(problem, enumerate_all=True)
    assert layers.preserves(
        problem, joint.decode(problem.names, best.encode(problem.names))
    )


def test_open_questions() -> None:
    """The demo contains conflicting layers. Preserving uncertainty changes the winner."""
    problem = joint_benchmark.make_animal_problem()
    assert len(problem.targets) == len(problem.keep_open) == 60
    assert layers.reduce_table(problem, problem.recipes) is None
    known = problem._replace(keep_open=())
    _check_size(known, 294)
    _check_size(problem, 338)
    shorter = layers.optimize(known)
    assert shorter is not None
    assert (
        sum(
            not layers.preserves(problem._replace(keep_open=(q,)), shorter)
            for q in problem.keep_open
        )
        == 33
    )


def test_animal_drawings() -> None:
    """Check all targets on actual midpoints in a single drawing per winning code."""
    animals = joint_benchmark.make_animal_problem()
    for problem in (animals, animals._replace(keep_open=())):
        code = layers.optimize(problem)
        assert code is not None
        _check_midpoints(problem, code)


def _check_midpoints(problem: joint.Problem, code: joint.Code) -> None:
    kinds = {r.name: r.left for r in code.recipes}
    drawing = validate_words.construct(
        [
            (kinds.get(a, a), kinds.get(b, b), kinds.get(c, c), answer)
            for a, b, c, answer in code.rows
        ]
    )
    # Each pair sums to twice the actual point. A free young animal uses its
    # own independent lifted vector, while a recipe uses the base kind.
    marks = {v: (v, v) for v in problem.names}
    for name, _, modifier in problem.recipes:
        marks[name] = (kinds.get(name, name), modifier)

    def dot(x: str, y: str) -> int:
        return sum(drawing.dot(i, j) for i in marks[x] for j in marks[y])

    def measure_squared_distance(x: str, y: str) -> int:
        return dot(x, x) + dot(y, y) - 2 * dot(x, y)

    for a, b, c, answer in problem.targets:
        difference = measure_squared_distance(a, b) - measure_squared_distance(a, c)
        assert (difference == 0) == (answer is Similarity.EQUAL)
        assert (difference < 0) == (answer is Similarity.FIRST)
