"""Choose primitive senses for a vocabulary with one dependency set per sense."""

from __future__ import annotations

import collections
import graphlib
import hashlib
import tarfile
import xml.etree.ElementTree as ET  # noqa: S405
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator
    from concurrent.futures import Executor
    from pathlib import Path

type Definitions = dict[str, set[str]]


def _normalize(key: str) -> str:
    # Satellite adjectives use %5 in WordNet keys, sometimes %3 in annotations.
    return key.replace("%3:", "%5:") if "%3:" in key and key.split(":")[-2] else key


def _chunks(archive: Path) -> Iterator[bytes]:
    """Split the pinned XML at complete synset boundaries as gzip streams in."""
    with tarfile.open(archive) as corpus:
        for member in corpus:
            if "/merged/" not in member.name or not member.name.endswith(".xml"):
                continue
            stream = corpus.extractfile(member)
            if stream is None:
                continue
            pending = b""
            while chunk := stream.read(1024 * 1024):
                pending += chunk
                body, end, tail = pending.rpartition(b"</synset>")
                if end:
                    yield body[body.index(b"<synset ") :] + end
                    pending = tail


def _parse_chunk(chunk: bytes) -> tuple[dict[str, str], Definitions]:
    senses: dict[str, str] = {}
    tags: Definitions = {}
    for node in ET.fromstring(b"<root>" + chunk + b"</root>"):  # noqa: S314
        sense = node.attrib["id"]
        for key in node.findall("./keys/sk"):
            senses[_normalize(str(key.text))] = sense
        tags[sense] = {
            _normalize(tag.attrib["sk"])
            for definition in node.findall("./gloss[@desc='wsd']/def")
            for token in definition.iter()
            if token.tag in {"wf", "glob"} and token.get("tag") != "ignore"
            for tag in token.findall("id")
            if tag.get("sk") and not tag.attrib["sk"].startswith("purposefully_ignored")
        }
    return senses, tags


def read_glosses(archive: Path, pool: Executor | None = None) -> Definitions:
    """Read all recorded tags in definition spans of the Princeton Gloss Corpus."""
    # Only parse the exact archive used for this experiment.
    with archive.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != (
            "34bae648a5a9d7d7bf81e1489a5783b69585cb0523876b7b9449b84e93fd7a87"
        ):
            raise ValueError("Expected the Princeton WordNet 3.0 Gloss Corpus archive")
    chunks = _chunks(archive)
    batches = (
        map(_parse_chunk, chunks)
        if pool is None
        else pool.map(_parse_chunk, chunks, buffersize=16)
    )
    senses: dict[str, str] = {}
    tags: Definitions = {}
    for keys, refs in batches:
        senses.update(keys)
        tags.update(refs)
    return {v: {senses[tag] for tag in refs} for v, refs in tags.items()}


def reduce_graph(
    definitions: Definitions, weights: tuple[int, int] | None = None
) -> tuple[set[str], Definitions]:
    """Bypass simple vertices. Stop before guessing unless given pivot weights."""
    chosen = {v for v, deps in definitions.items() if not deps}
    inputs = {v: deps.copy() for v, deps in definitions.items()}
    users: Definitions = {v: set() for v in inputs}
    for v, deps in inputs.items():
        for w in deps:
            users[w].add(v)

    def remove(v: str) -> None:
        before, after = inputs[v] - {v}, users[v] - {v}
        # Bypass a low-degree vertex unless it will be available as a seed.
        for w in before:
            users[w].discard(v)
            if v not in chosen:
                users[w].update(after)
        for w in after:
            inputs[w].discard(v)
            if v not in chosen:
                inputs[w].update(before)
        pending.extend(sorted(before | after))
        del inputs[v], users[v]

    def score(v: str) -> tuple[int, str]:
        i, j = len(inputs[v]), len(users[v])
        if weights is not None and weights != (0, 0):
            reciprocal = len(inputs[v] & users[v])
            i += weights[0] * reciprocal
            j += weights[1] * reciprocal
        return i * j, v

    pending = collections.deque(sorted(inputs))
    while inputs:
        while pending:
            v = pending.popleft()
            if v not in inputs:
                continue
            if v in inputs[v]:
                chosen.add(v)
            elif min(len(inputs[v]), len(users[v])) > 1:
                continue
            remove(v)
        if not inputs or weights is None:
            break
        pivot = max(inputs, key=score)
        chosen.add(pivot)
        remove(pivot)
    return chosen, inputs


def construction_rounds(
    definitions: Definitions, seeds: set[str]
) -> list[tuple[str, ...]]:
    """Schedule each sense at the first round when all inputs are available."""
    graph = graphlib.TopologicalSorter[str]()
    for v, deps in definitions.items():
        if v in seeds:
            graph.add(v)
        elif deps:
            graph.add(v, *sorted(deps))
        else:
            raise ValueError(f"Missing primitive {v}")
    graph.prepare()
    rounds: list[tuple[str, ...]] = []
    while graph.is_active():
        ready = graph.get_ready()
        rounds.append(ready)
        graph.done(*ready)
    return rounds


def prune_seeds(definitions: Definitions, seeds: set[str]) -> set[str]:
    """Restore a seed's inputs whenever this creates no cycle through that seed."""
    kept = seeds.copy()
    for v in sorted(seeds):
        if not definitions[v]:
            continue
        pending = list(definitions[v])
        visited: set[str] = set()
        while pending:
            w = pending.pop()
            if w == v:
                break
            if w not in kept and w not in visited:
                visited.add(w)
                pending.extend(definitions[w])
        else:
            kept.remove(v)
    return kept
