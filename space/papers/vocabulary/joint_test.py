"""Check exact joint optimization against small exhaustive searches."""

from __future__ import annotations

import itertools

from space.core.concepts import Similarity
from space.core.question import Question
from space.papers.vocabulary import joint, joint_benchmark
from space.papers.vocabulary.comparisons import Decision
from space.papers.vocabulary.joint import Code, Problem, Recipe


def _list_subsets[T](items: tuple[T, ...]) -> list[tuple[T, ...]]:
    return [
        subset
        for n in range(len(items) + 1)
        for subset in itertools.combinations(items, n)
    ]


def test_nested() -> None:
    """The bit string alone, given names, restores both unstated answers."""
    problem = joint_benchmark.make_nested_problem()
    code = joint.optimize(problem)
    assert code is not None
    assert code.recipes == problem.recipes
    assert code.rows == (problem.targets[0],)
    bits = code.encode(problem.names)
    assert len(bits) == code.count_bits(problem.names) == 30
    decoded = joint.decode(problem.names, bits)
    assert decoded == code
    universe, p = joint.restore(problem.names, decoded)
    for a, b, c, answer in problem.targets:
        assert universe.forced(Question(p[a], p[b], p[c])) is answer


def test_against_all_codes() -> None:
    """Include alternative recipes, a cycle, an inadmissible comparison and extra evidence."""
    problem = Problem(
        tuple("abcxy"),
        (Recipe("x", "a", "b"), Recipe("x", "a", "y"), Recipe("y", "a", "x")),
        (
            Decision("a", "x", "c", Similarity.FIRST),
            Decision("a", "y", "c", Similarity.FIRST),
        ),
        (Decision("a", "b", "c", Similarity.FIRST),),
        (("x", "a", "b"),),
    )
    code = joint.optimize(problem)
    assert code is not None
    assert joint.check(problem, code)
    for choices in _list_subsets(problem.recipes):
        if len({r.name for r in choices}) != len(choices):
            continue
        for rows in _list_subsets(problem.targets + problem.extra):
            candidate = Code(choices, rows)
            if candidate.count_bits(problem.names) < code.count_bits(problem.names):
                assert not joint.check(problem, candidate)


def test_nonvacuous() -> None:
    """A contradiction gives no code even if it would imply every answer."""
    problem = joint_benchmark.make_nested_problem()
    opposite = problem.targets[0]._replace(similarity=Similarity.SECOND)
    assert (
        joint.optimize(problem._replace(targets=(*problem.targets, opposite))) is None
    )
    assert joint.optimize(problem._replace(keep_open=(("a", "b", "c"),))) is None


def test_partition() -> None:
    """Local optima combine at global address width."""
    problem = joint_benchmark.make_anchor_problem(2)
    split = joint.optimize_blocks(problem, "a")
    assert split is not None
    assert split == joint.optimize(problem)
    assert joint.check(problem, split)


def test_blind_discovery() -> None:
    """Find a shortest midpoint representation without supplying a preferred recipe."""
    problem = joint_benchmark.discover()
    winner = joint.optimize(problem)
    assert winner is not None
    assert joint.check(problem, winner)
    assert winner.count_bits(problem.names) == 18
    assert len(winner.rows) == len(winner.recipes) == 1
    assert winner.recipes[0] in {Recipe("b", "a", "x"), Recipe("a", "b", "x")}
