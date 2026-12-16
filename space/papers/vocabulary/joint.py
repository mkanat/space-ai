"""Minimum-bit encodings of named senses and a finite comparison workload."""

from __future__ import annotations

import graphlib
import itertools
from typing import TYPE_CHECKING, NamedTuple

from space.core import concepts
from space.core.concepts import Similarity
from space.core.observer import Observer
from space.core.question import Question
from space.core.universe import Universe
from space.papers.vocabulary.comparisons import Decision
from space.test_utils import geometry, regrouping, verify

if TYPE_CHECKING:
    from collections.abc import Iterator
    from concurrent.futures import ProcessPoolExecutor

    from space.core.concepts import Participant
    from space.core.question import SimilarityRelationship

type Triple = tuple[str, str, str]


class Recipe(NamedTuple):
    """Interpret a name as a binary Collection of two other names."""

    name: str
    left: str
    right: str


class Problem(NamedTuple):
    """A shared name list, candidate definitions, required rows and optional evidence."""

    names: tuple[str, ...]
    recipes: tuple[Recipe, ...]
    targets: tuple[Decision, ...]
    extra: tuple[Decision, ...] = ()
    keep_open: tuple[Triple, ...] = ()


class Code(NamedTuple):
    """A selected definition forest and a basis of comparisons."""

    recipes: tuple[Recipe, ...]
    rows: tuple[Decision, ...]

    def count_bits(self, names: tuple[str, ...]) -> int:
        """Count bits excluding the shared ordered list of labels."""
        width = (len(names) - 1).bit_length()
        return (
            len(names)
            + 1
            + 2 * width * len(self.recipes)
            + (3 * width + 3) * len(self.rows)
        )

    def encode(self, names: tuple[str, ...]) -> str:
        """Emit a self-delimiting bit string with one tag per sense."""
        width = (len(names) - 1).bit_length()
        index = {s: f"{i:0{width}b}" for i, s in enumerate(names)}
        definitions = {v: "1" + index[a] + index[b] for v, a, b in self.recipes}
        header = "".join(definitions.get(v, "0") for v in names)
        rows = "".join(
            "1"
            + index[a]
            + index[b]
            + index[c]
            + f"{tuple(Similarity).index(answer):02b}"
            for a, b, c, answer in self.rows
        )
        return header + rows + "0"


def decode(names: tuple[str, ...], bits: str) -> Code:
    """Read a code using only its bits and the agreed name list."""
    width = (len(names) - 1).bit_length()
    stream = iter(bits)

    def read_number(size: int) -> int:
        return int("".join(itertools.islice(stream, size)), 2)

    def read_name() -> str:
        return names[read_number(width)]

    recipes = tuple(
        Recipe(s, read_name(), read_name()) for s in names if next(stream) == "1"
    )
    rows: list[Decision] = []
    while next(stream) == "1":
        rows.append(
            Decision(
                read_name(), read_name(), read_name(), tuple(Similarity)[read_number(2)]
            )
        )
    return Code(recipes, tuple(rows))


def _build(
    names: tuple[str, ...], recipes: tuple[Recipe, ...], universe: Universe
) -> dict[str, Participant] | None:
    definitions = {v: (a, b) for v, a, b in recipes}
    order = graphlib.TopologicalSorter(definitions)
    marks: dict[str, Participant] = {
        s: Observer.create(universe, s) for s in names if s not in definitions
    }
    try:
        for v in order.static_order():
            if v in definitions:
                a, b = definitions[v]
                if regrouping.equivalent(marks[a], marks[b]):
                    return None
                marks[v] = Observer.collect(marks[a], marks[b])
    except graphlib.CycleError:
        return None
    return marks


def _make_question(marks: dict[str, Participant], triple: Triple) -> Question | None:
    a, b, c = (marks[v] for v in triple)
    if any(
        itertools.starmap(regrouping.equivalent, itertools.combinations((a, b, c), 2))
    ):
        return None
    if (
        len(set(itertools.chain.from_iterable(concepts.leaves(v) for v in (a, b, c))))
        < 3
    ):
        return None
    return Question(a, b, c)


def _make_facts(
    marks: dict[str, Participant], rows: tuple[Decision, ...]
) -> list[SimilarityRelationship] | None:
    result: list[SimilarityRelationship] = []
    for a, b, c, answer in rows:
        question = _make_question(marks, (a, b, c))
        if question is None:
            return None
        result.append(question.with_answer(answer))
    return result


def _preserves_open(
    marks: dict[str, Participant],
    rows: list[SimilarityRelationship],
    keep_open: tuple[Triple, ...],
) -> bool:
    for triple in keep_open:
        question = _make_question(marks, triple)
        if question is None or len(geometry.possible(rows, question)) < 2:
            return False
    return True


def restore(
    names: tuple[str, ...], code: Code
) -> tuple[Universe, dict[str, Participant]]:
    """Reconstruct the Universe and the named participants from a valid code."""
    universe = Universe()
    marks = _build(names, code.recipes, universe)
    if marks is None:
        raise ValueError("Invalid Collection definitions")
    facts = _make_facts(marks, code.rows)
    if facts is None:
        raise ValueError("Invalid comparison")
    for row in facts:
        Observer.decide(universe, row)
    return universe, marks


def check(problem: Problem, code: Code) -> bool:
    """Check the decoded record against all required answers in Euclidean geometry."""
    marks = _build(problem.names, code.recipes, Universe())
    if marks is None:
        return False
    rows = _make_facts(marks, code.rows)
    targets = _make_facts(marks, problem.targets)
    return (
        rows is not None
        and targets is not None
        and verify.feasible(rows)
        and all(geometry.possible(rows, t) == (t.similarity,) for t in targets)
        and _preserves_open(marks, rows, problem.keep_open)
    )


def _minimize_rows(
    required: list[SimilarityRelationship], extra: list[SimilarityRelationship]
) -> tuple[int, ...]:
    """Search equivalent subsets using deletion tests at each branch."""
    best = tuple(range(len(required)))

    def visit(kept: tuple[int, ...], pending: tuple[int, ...]) -> None:
        nonlocal best
        if len(kept) >= len(best):
            return
        if not pending:
            best = kept
            return
        i, rest = pending[0], pending[1:]
        others = [*extra, *(required[j] for j in kept + rest)]
        if geometry.possible(others, required[i]) == (required[i].similarity,):
            visit(kept, rest)
        visit((*kept, i), rest)

    visit((), best)
    return best


def _iter_plans(problem: Problem) -> Iterator[tuple[Recipe, ...]]:
    options: dict[str, list[Recipe | None]] = {}
    for recipe in problem.recipes:
        options.setdefault(recipe.name, [None]).append(recipe)
    for choices in itertools.product(
        *(options[s] for s in problem.names if s in options)
    ):
        yield tuple(r for r in choices if r is not None)


def optimize(problem: Problem) -> Code | None:
    """Find a shortest consistent encoding over all legal forests and allowed rows."""
    best: Code | None = None
    for recipes in _iter_plans(problem):
        marks = _build(problem.names, recipes, Universe())
        if marks is None:
            continue
        targets = _make_facts(marks, problem.targets)
        if targets is None:
            continue
        for evidence in itertools.chain.from_iterable(
            itertools.combinations(problem.extra, n)
            for n in range(len(problem.extra) + 1)
        ):
            if best is not None and Code(recipes, evidence).count_bits(
                problem.names
            ) >= best.count_bits(problem.names):
                break
            extra = _make_facts(marks, evidence)
            if extra is None or not verify.feasible(targets + extra):
                continue
            if not _preserves_open(marks, targets + extra, problem.keep_open):
                continue
            keep = _minimize_rows(targets, extra)
            rows = evidence + tuple(problem.targets[i] for i in keep)
            proposal = Code(recipes, rows)
            if best is None or proposal.count_bits(problem.names) < best.count_bits(
                problem.names
            ):
                best = proposal
    return best


def _split_blocks(problem: Problem, anchor: str) -> list[Problem]:
    """Join every pair of non-anchor labels occurring together in a constraint."""
    if any(r.name == anchor for r in problem.recipes):
        raise ValueError("The shared anchor must always be primitive")
    parent: dict[str, str] = {}

    def find_root(s: str) -> str:
        while s in parent:
            s = parent[s]
        return s

    def find_group(row: Triple) -> str:
        return find_root(next(s for s in row if s != anchor))

    triples = [*problem.recipes, *problem.keep_open]
    triples.extend((a, b, c) for a, b, c, _ in problem.targets + problem.extra)
    for row in triples:
        for s in row:
            if s != anchor and find_root(s) != find_group(row):
                parent[find_root(s)] = find_group(row)
    # Retain the global name list. Local indices would underprice larger records.
    return [
        Problem(
            problem.names,
            tuple(r for r in problem.recipes if find_group(r) == key),
            tuple(r for r in problem.targets if find_group(r[:3]) == key),
            tuple(r for r in problem.extra if find_group(r[:3]) == key),
            tuple(q for q in problem.keep_open if find_group(q) == key),
        )
        for key in sorted({find_group(row) for row in triples})
    ]


def optimize_blocks(
    problem: Problem, anchor: str, pool: ProcessPoolExecutor | None = None
) -> Code | None:
    """Optimize independent blocks that share at most one fixed Entity."""
    parts = _split_blocks(problem, anchor)
    results = map(optimize, parts) if pool is None else pool.map(optimize, parts)
    recipes: list[Recipe] = []
    rows: list[Decision] = []
    for result in results:
        if result is None:
            return None
        recipes.extend(result.recipes)
        rows.extend(result.rows)
    return Code(tuple(recipes), tuple(rows))
