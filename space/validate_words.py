"""Construct and check one exact Euclidean realization of a word CSV."""

from __future__ import annotations

import argparse
import collections
import graphlib
import itertools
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


def _rank(rows: Sequence[words.Row]) -> dict[Pair, int]:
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
    ranks: dict[Pair, int] = {}
    level = 0
    while order.is_active():
        ready = order.get_ready()
        ranks.update(dict.fromkeys(ready, level))
        order.done(*ready)
        level += 1
    return {p: ranks.get(find_root(p), 0) for p in pairs}


def construct(rows: Sequence[words.Row]) -> Drawing:
    """Build a positive definite Gram matrix and replay every original row."""
    if not rows:
        raise ValueError("Expected at least one word comparison")
    ranks = _rank(rows)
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


def main() -> None:
    """Validate the demonstration vocabulary or a supplied four-column file."""
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("path", nargs="?", type=Path, default=words.DEFAULT_PATH)
    path = parser.parse_args(namespace=_Args()).path
    try:
        rows = list(words.read_rows(path))
        drawing = construct(rows)
    except (KeyError, OSError, ValueError) as error:
        parser.error(f"{path.name} — {error}")
    n = len({word for row in rows for word in row[:3]})
    _ = sys.stdout.write(
        f"{path.name} admits a Euclidean drawing. All {len(rows):,} decisions on {n:,} words agree with one integer Gram matrix (diagonal {drawing.diagonal:,}).\n"
    )


if __name__ == "__main__":
    main()
