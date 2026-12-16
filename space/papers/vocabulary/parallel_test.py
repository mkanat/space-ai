"""Compare grouped and sequential search on the same cyclic definitions."""

from __future__ import annotations

import concurrent.futures

from space.papers.vocabulary import parallel, seeds


def test_grouped_search() -> None:
    """Uneven batches must produce the same seeds and a feasible schedule."""
    graph = {x: set("abcd") - {x} for x in "abcd"}
    graph["leaf"] = {"a"}
    fixed, residual = seeds.reduce_graph(graph)
    serial = parallel.search(residual, None, 1)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        grouped = parallel.search(residual, pool, 3)
    assert serial == grouped
    assert serial.size == 3
    rounds = seeds.construction_rounds(graph, fixed | serial.chosen)
    assert sum(map(len, rounds)) == len(graph)
