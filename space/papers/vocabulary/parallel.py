"""Pipeline XML parsing and search a shared reduced graph with independent policies."""

from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import csv
import statistics
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from space.papers.vocabulary import seeds

if TYPE_CHECKING:
    from concurrent.futures import Executor

type Policy = tuple[int, int]
WEIGHTS = (0, 1, 2, 3, 5, 8, 16, 64)
POLICIES = tuple((a, b) for a in WEIGHTS for b in WEIGHTS)


class Candidate(NamedTuple):
    """Compare by size, then policy, so completion order has no influence."""

    size: int
    policy: Policy
    chosen: set[str]


def search_policies(
    graph: seeds.Definitions, policies: tuple[Policy, ...]
) -> Candidate:
    """Try each policy in one batch on the same graph."""

    def evaluate(weights: Policy) -> Candidate:
        chosen, _ = seeds.reduce_graph(graph, weights)
        kept = seeds.prune_seeds(graph, chosen)
        return Candidate(len(kept), weights, kept)

    return min(map(evaluate, policies))


def search(graph: seeds.Definitions, pool: Executor | None, workers: int) -> Candidate:
    """Transfer the residual graph once per batch and return only each batch winner."""
    if pool is None:
        return search_policies(graph, POLICIES)
    jobs = [
        pool.submit(search_policies, graph, POLICIES[i::workers])
        for i in range(workers)
    ]
    return min(job.result() for job in jobs)


def run(
    archive: Path, workers: int, *, tuned: bool
) -> tuple[list[tuple[str, ...]], tuple[float, ...]]:
    """Measure elapsed time through reconstruction, including worker startup and exit."""
    start = time.perf_counter()
    with (
        concurrent.futures.ProcessPoolExecutor(max_workers=workers)
        if workers > 1
        else contextlib.nullcontext()
    ) as pool:
        definitions = seeds.read_glosses(archive, pool)
        loaded = time.perf_counter()
        fixed, graph = seeds.reduce_graph(definitions)
        reduced = time.perf_counter()
        best = (
            search_policies(graph, ((2, 3),)) if tuned else search(graph, pool, workers)
        )
        searched = time.perf_counter()
        chosen = fixed | best.chosen
        schedule = seeds.construction_rounds(definitions, chosen)
    end = time.perf_counter()
    _ = sys.stdout.write(
        f"{workers} worker(s), policy {best.policy}, {len(chosen):,} seeds, {sum(map(len, schedule)):,} senses, depth {len(schedule) - 1}.\n"
    )
    return schedule, (
        loaded - start,
        reduced - loaded,
        searched - reduced,
        end - searched,
        end - start,
    )


class _Args(argparse.Namespace):
    archive: Path = Path()
    workers: list[int] | None = None
    repeat: int = 1
    tuned: bool = False
    schedule: Path | None = None


def main() -> None:
    """Compare fixed workloads and require the same seeds at every worker count."""
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("archive", type=Path)
    _ = parser.add_argument("--workers", type=int, nargs="+")
    _ = parser.add_argument("--repeat", type=int)
    _ = parser.add_argument(
        "--tuned", action="store_true", help="reuse the winning policy (2, 3)"
    )
    _ = parser.add_argument(
        "--schedule", type=Path, help="save all rounds, with seeds in round zero"
    )
    args = parser.parse_args(namespace=_Args())
    counts = args.workers or [1, 4, 8, 16]
    if args.repeat < 1 or any(n < 1 or n > len(POLICIES) for n in counts):
        parser.error("Use positive repetitions and 1 to 64 workers.")
    expected = None
    for workers in counts:
        observations: list[tuple[float, ...]] = []
        for _trial in range(args.repeat):
            schedule, times = run(args.archive, workers, tuned=args.tuned)
            observations.append(times)
            if expected is not None and schedule != expected:
                raise ValueError("Search results differ")
            expected = schedule
        medians = (
            statistics.median(row[i] for row in observations)
            for i in range(len(observations[0]))
        )
        _ = sys.stdout.write(
            "Median seconds (load, reduce, search, replay and exit, total) "
            + " ".join(f"{t:.3f}" for t in medians)
            + "\n"
        )

    if args.schedule and expected is not None:
        with args.schedule.open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(("round", "sense"))
            for depth, batch in enumerate(expected):
                writer.writerows((depth, sense) for sense in batch)


if __name__ == "__main__":
    main()
