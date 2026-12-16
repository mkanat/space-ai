# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["highspy==1.16.1", "networkx==3.7", "numpy==2.4.6"]
# ///
"""Compare seed selection on one loaded graph. See §8 of the paper."""

from __future__ import annotations

import collections
import concurrent.futures
import csv
import gc
import itertools
import math
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING

import highspy
import networkx as nx

from space.papers.vocabulary import parallel, seeds

if TYPE_CHECKING:
    from collections.abc import Iterator

WORKERS = 32


def _cycles(graph: nx.DiGraph) -> Iterator[tuple[str, ...]]:
    """Find short cycles, preferring both directions of a reciprocal edge."""
    for component in nx.strongly_connected_components(graph):
        if len(component) == 1:
            continue  # The shared reduction already removed self-loops.
        sub = graph.subgraph(component).copy()
        for v in sorted(component):
            both = sub[v].keys() & sub.pred[v].keys()
            if both:
                for w in both:
                    yield tuple(sorted((v, w)))
            else:
                yield _shortest_cycle(sub, v)


def _shortest_cycle(sub: nx.DiGraph, v: str) -> tuple[str, ...]:
    # A breadth-first tree gives one shortest path back to v.
    parent = {v: v}
    queue = collections.deque([v])
    while queue:
        w = queue.popleft()
        if v in sub[w]:
            path = [w]
            while w != v:
                w = parent[w]
                path.append(w)
            return tuple(sorted(path))
        for u in sub[w]:
            if u not in parent:
                parent[u] = w
                queue.append(u)
    raise ValueError("Expected a vertex in a cyclic component")


def _presolve(graph: nx.DiGraph) -> set[str]:
    """Reduce reciprocal cliques and discard edges needed only by longer, redundant cycles."""
    fixed: set[str] = set()
    while True:
        size = len(graph), graph.number_of_edges()
        # Every cycle using a reciprocal edge is hit by its two-cycle constraint.
        one_way = nx.DiGraph((u, v) for u, v in graph.edges if u not in graph[v])
        parts = nx.strongly_connected_components(one_way)
        block = {u: i for i, part in enumerate(parts) for u in part}
        graph.remove_edges_from(
            (u, v) for u, v in one_way.edges if block[u] != block[v]
        )
        for v in sorted(graph):
            if v not in graph:
                continue
            peers = graph[v].keys() & graph.pred[v].keys()
            if not peers or len(peers) != min(len(graph[v]), len(graph.pred[v])):
                continue
            # Every cycle through v uses a peer. The clique already costs |peers|.
            if all(a in graph[b] for a, b in itertools.permutations(peers, 2)):
                fixed.update(peers)
                graph.remove_nodes_from(peers | {v})
        if size == (len(graph), graph.number_of_edges()):
            return fixed
        # Vertices with no remaining inputs here are free, unlike missing definitions.
        active = {v: set(graph[v]) for v in graph}
        more, smaller = seeds.reduce_graph(active)
        fixed.update(v for v in more if active[v])
        graph.clear()
        graph.add_edges_from(
            (v, w) for v in sorted(smaller) for w in sorted(smaller[v])
        )


def _exact(residual: seeds.Definitions) -> set[str]:
    """Demand a matching integer lower bound and a cycle-free remainder."""
    graph = nx.DiGraph()
    graph.add_edges_from((v, w) for v in sorted(residual) for w in sorted(residual[v]))
    fixed = _presolve(graph)
    solver = highspy.Highs()
    solver.silent()
    solver.setOptionValue("threads", 1)
    solver.setOptionValue("mip_rel_gap", 0.0)
    select = {v: solver.addBinary(obj=1.0) for v in sorted(graph)}
    seen: set[tuple[str, ...]] = set()
    remaining = graph
    while not nx.is_directed_acyclic_graph(remaining):
        for cycle in sorted(set(_cycles(remaining)) - seen):
            solver.addConstr(solver.qsum(select[v] for v in cycle) >= 1)
            seen.add(cycle)
        solver.run()
        if solver.getModelStatus() != highspy.HighsModelStatus.kOptimal:
            raise RuntimeError("The solver did not certify optimality")
        chosen = {v for v, x in select.items() if solver.val(x) > 0.5}
        if math.ceil(solver.getInfo().mip_dual_bound - 1e-5) != len(chosen):
            raise RuntimeError("Integer bounds differ")
        remaining = graph.copy()
        remaining.remove_nodes_from(chosen)
    return fixed | (set(graph) - set(remaining))


def main() -> None:
    """Rotate the order after warming up and audit every proposal on the original graph."""
    graph = seeds.read_glosses(Path(sys.argv[1]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        ("trial", "method", "seeds", "depth", "reduce", "select", "replay", "total")
    )
    with concurrent.futures.ProcessPoolExecutor(max_workers=WORKERS) as pool:
        methods = {
            "tuned": lambda g: parallel.search_policies(g, ((2, 3),)).chosen,
            "parallel": lambda g: parallel.search(g, pool, WORKERS).chosen,
            "exact": _exact,
        }
        winners: dict[str, set[str]] = {}
        orders = itertools.chain([tuple(methods)], itertools.permutations(methods))
        for trial, order in enumerate(orders):
            for name in order:
                gc.collect()
                start = time.perf_counter()
                fixed, residual = seeds.reduce_graph(graph)
                reduced = time.perf_counter()
                chosen = fixed | methods[name](residual)
                selected = time.perf_counter()
                rounds = seeds.construction_rounds(graph, chosen)
                end = time.perf_counter()
                if (
                    sum(map(len, rounds)) != len(graph)
                    or winners.setdefault(name, chosen) != chosen
                ):
                    raise ValueError("Incomplete or unstable solution")
                writer.writerow(
                    (
                        trial,
                        name,
                        len(chosen),
                        len(rounds) - 1,
                        reduced - start,
                        selected - reduced,
                        end - selected,
                        end - start,
                    )
                )
                sys.stdout.flush()
                del rounds, residual, fixed
        if winners["parallel"] != winners["tuned"]:
            raise ValueError("The heuristics chose different seeds")


if __name__ == "__main__":
    main()
