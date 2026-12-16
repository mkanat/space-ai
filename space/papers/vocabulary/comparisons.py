"""Compress a consistent table of three-Entity judgments in words.csv format."""

from __future__ import annotations

import graphlib
from typing import NamedTuple

from space.core.concepts import Similarity


class Decision(NamedTuple):
    """One admissible input row, with the original order of alternatives."""

    subject: str
    first: str
    second: str
    similarity: Similarity


type Pair = frozenset[str]


def compress(rows: list[Decision]) -> list[Decision]:
    """Keep a spanning tree per tie class and a witness per strict cover."""
    parent: dict[Pair, Pair] = {}

    def root(pair: Pair) -> Pair:
        while pair in parent:
            pair = parent[pair]
        return pair

    kept: list[Decision] = []
    strict: list[tuple[Pair, Pair, Decision]] = []
    for row in rows:
        a, b, c, answer = row
        left, right = frozenset((a, b)), frozenset((a, c))
        if answer is Similarity.EQUAL:
            x, y = root(left), root(right)
            if x != y:
                parent[y] = x
                kept.append(row)
        elif answer is Similarity.FIRST:
            strict.append((left, right, row))
        else:
            strict.append((right, left, row))

    # Process each larger distance before those pointing to it.
    order = graphlib.TopologicalSorter[Pair]()
    edges: dict[Pair, dict[Pair, Decision]] = {}
    for left, right, row in strict:
        x, y = root(left), root(right)
        order.add(x, y)
        edges.setdefault(x, {})[y] = row

    reached: dict[Pair, set[Pair]] = {}
    for x in order.static_order():
        outgoing = edges.get(x, {})
        indirect = {z for y in outgoing for z in reached[y]}
        kept.extend(row for y, row in outgoing.items() if y not in indirect)
        reached[x] = indirect.union(outgoing)
    return kept
