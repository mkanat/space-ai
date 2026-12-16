"""Run the paper's examples or compress an Entity CSV to standard output."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from space.core.concepts import Similarity
from space.papers.vocabulary import comparisons, modifiers, seeds
from space.papers.vocabulary.comparisons import Decision


def _compress_file(path: Path) -> None:
    with path.open(encoding="utf-8", newline="") as source:
        rows = [
            Decision(r["subject"], r["first"], r["second"], Similarity[r["similarity"]])
            for r in csv.DictReader(source)
        ]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(Decision._fields)
    for a, b, c, answer in comparisons.compress(rows):
        writer.writerow((a, b, c, answer.name))


class _Args(argparse.Namespace):
    glosses: Path | None = None
    compress: Path | None = None


def main() -> None:
    """Demonstrate the reductions without writing to the input files."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    _ = mode.add_argument("--glosses", type=Path, help="WordNet-3.0-glosstag.tar.gz")
    _ = mode.add_argument(
        "--compress", type=Path, help="consistent words.csv to reduce"
    )
    args = parser.parse_args(namespace=_Args())
    if args.compress:
        _compress_file(args.compress)
        return
    definitions: seeds.Definitions = (
        seeds.read_glosses(args.glosses)
        if args.glosses
        else {
            "young": set(),
            "dog": {"canine"},
            "canine": {"dog"},
            "puppy": {"young", "dog"},
        }
    )
    chosen, _ = seeds.reduce_graph(definitions, (0, 0))
    kept = seeds.prune_seeds(definitions, chosen)
    rounds = seeds.construction_rounds(definitions, kept)
    _ = sys.stdout.write(
        f"{len(chosen):,} seeds before pruning, {len(kept):,} after, {sum(map(len, rounds)):,} senses constructed at depth {len(rounds) - 1}.\n"
    )
    basis = modifiers.make_basis()
    count = modifiers.replay(basis)
    _ = sys.stdout.write(
        f"{len(basis)} decisions forced {count:,} Collection answers.\n"
    )


if __name__ == "__main__":
    main()
