"""Construct and check one exact Euclidean realization of a word CSV."""

from __future__ import annotations

import argparse
import collections
import graphlib
import itertools
import math
import sys
import typing
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from space import words
from space.core.concepts import Similarity

if TYPE_CHECKING:
    from collections.abc import Sequence

type Pair = tuple[str, str]


def _order_pair(x: str, y: str) -> Pair:
    return (x, y) if x < y else (y, x)


class Drawing(NamedTuple):
    """A sparse Gram matrix with a common diagonal and nonpositive off-diagonal."""

    diagonal: int
    ranks: dict[Pair, int]

    def dot(self, x: str, y: str) -> int:
        """Return the inner product of the two word vectors."""
        return self.diagonal if x == y else -self.ranks.get(_order_pair(x, y), 0)

    def measure_squared_distance(self, x: str, y: str) -> int:
        """Return the squared Euclidean distance without rounding."""
        return self.dot(x, x) + self.dot(y, y) - 2 * self.dot(x, y)


def _require_complete(
    classes: dict[Pair, Pair],
    levels: dict[Pair, int],
    strict: list[tuple[Pair, Pair, int]],
) -> None:
    """Check adjacent distances in each subject's ordering, including implied ties."""
    names = sorted({word for pair in classes for word in pair})
    missing = math.comb(len(names), 2) - len(classes)
    if missing:
        # An unused distance can be inserted anywhere in the order (§30).
        a, b = next(p for p in itertools.combinations(names, 2) if p not in classes)
        c = next(x for x in names if x not in {a, b})
        raise ValueError(
            f"{missing:,} word pairs never occur as distances. Open question — is {a!r} closer to {b!r} or {c!r}?"
        )

    longer: dict[Pair, set[Pair]] = collections.defaultdict(set)
    for x, y, _ in strict:
        longer[classes[x]].add(classes[y])

    def reaches(start: Pair, end: Pair) -> bool:
        if start == end:
            return True
        pending = [start]
        seen = {start}
        while pending:
            for other in longer[pending.pop()]:
                if other == end:
                    return True
                if other not in seen and levels[other] < levels[end]:
                    seen.add(other)
                    pending.append(other)
        return False

    for a in names:
        # The drawing only suggests an order. Each adjacent comparison must
        # follow from the record itself. Transitivity then covers every pair.
        order = [(classes[_order_pair(a, b)], b) for b in names if b != a]
        order.sort(key=lambda item: levels[item[0]])
        for (left, b), (right, c) in itertools.pairwise(order):
            if not reaches(left, right):
                raise ValueError(f"Open question — is {a!r} closer to {b!r} or {c!r}?")


def _rank(rows: Sequence[words.Row], *, complete: bool) -> dict[Pair, int]:
    parent: dict[Pair, Pair] = {}

    def find_root(p: Pair) -> Pair:
        while p in parent:
            p = parent[p]
        return p

    strict: list[tuple[Pair, Pair, int]] = []
    pairs: set[Pair] = set()
    for line, (a, b, c, answer) in enumerate(rows, 2):
        if not all((a, b, c)) or len({a, b, c}) != 3:
            raise ValueError(f"Row {line} needs three distinct words")
        x, y = _order_pair(a, b), _order_pair(a, c)
        pairs.update((x, y))
        if answer is Similarity.EQUAL:
            if find_root(x) != find_root(y):
                parent[find_root(x)] = find_root(y)
        else:
            if answer is Similarity.SECOND:
                x, y = y, x
            strict.append((x, y, line))

    order = graphlib.TopologicalSorter[Pair]()
    for x, y, _ in strict:
        order.add(find_root(y), find_root(x))
    try:
        order.prepare()
    except graphlib.CycleError as error:
        cycle = typing.cast("list[Pair]", error.args[1])
        edges = set(itertools.pairwise(cycle))
        lines = [line for x, y, line in strict if (find_root(x), find_root(y)) in edges]
        raise ValueError(
            f"Strict order cycle after merging ties at CSV rows {lines}"
        ) from error
    classes = {p: find_root(p) for p in pairs}
    ranks = dict.fromkeys(classes.values(), 0)
    level = 0
    while order.is_active():
        ready = order.get_ready()
        ranks.update(dict.fromkeys(ready, level))
        order.done(*ready)
        level += 1
    if complete:
        _require_complete(classes, ranks, strict)
    return {p: ranks[root] for p, root in classes.items()}


def construct(rows: Sequence[words.Row], *, complete: bool = False) -> Drawing:
    """Build a positive definite Gram matrix and replay every original row."""
    if not rows:
        raise ValueError("Expected at least one word comparison")
    ranks = _rank(rows, complete=complete)
    incident: collections.Counter[str] = collections.Counter()
    for (x, y), rank in ranks.items():
        incident[x] += rank
        incident[y] += rank

    # Give each pair an axis with opposite coordinates ±sqrt(rank). Fill each
    # vector's remaining squared norm on its own private axis. Every private
    # coordinate is positive, so all word vectors are distinct.
    drawing = Drawing(1 + max(incident.values()), ranks)
    for a, b, c, answer in rows:
        first = drawing.measure_squared_distance(a, b)
        second = drawing.measure_squared_distance(a, c)
        actual = Similarity.EQUAL
        if first != second:
            actual = Similarity.FIRST if first < second else Similarity.SECOND
        if actual is not answer:
            raise RuntimeError(f"Drawing disagrees on {a}, {b}, {c}")
    return drawing


class _Args(argparse.Namespace):
    path: Path = words.DEFAULT_PATH
    complete: bool = False


def main() -> None:
    """Validate the demonstration vocabulary or a supplied four-column file."""
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("path", nargs="?", type=Path, default=words.DEFAULT_PATH)
    _ = parser.add_argument(
        "--complete",
        action="store_true",
        help="require a forced answer for each subject in every triple of distinct Entities",
    )
    args = parser.parse_args(namespace=_Args())
    path = args.path
    try:
        rows = list(words.read_rows(path))
        drawing = construct(rows, complete=args.complete)
    except (KeyError, OSError, ValueError) as error:
        parser.error(f"{path.name} — {error}")
    n = len({word for row in rows for word in row[:3]})
    _ = sys.stdout.write(
        f"{path.name} admits a Euclidean drawing. All {len(rows):,} decisions on {n:,} words agree with one integer Gram matrix (diagonal {drawing.diagonal:,}).\n"
    )
    if args.complete:
        _ = sys.stdout.write(
            f"All {n * math.comb(n - 1, 2):,} Entity comparisons are forced.\n"
        )


if __name__ == "__main__":
    main()
