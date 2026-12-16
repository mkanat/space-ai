"""Check seed selection and reconstruction on the original definitions."""

from __future__ import annotations

from space.papers.vocabulary import seeds


def test_overlapping_cycles() -> None:
    """A shared prerequisite breaks both cycles. Missing and recursive entries remain."""
    graph: seeds.Definitions = {
        "a": {"b", "c"},
        "b": {"a"},
        "c": {"a"},
        "d": set(),
        "e": {"d", "e"},
        "f": {"b", "c", "e"},
    }
    chosen, _ = seeds.reduce_graph(graph, (0, 0))
    assert chosen == {"a", "d", "e"}
    assert seeds.prune_seeds(graph, chosen | {"b", "f"}) == chosen
    rounds = seeds.construction_rounds(graph, chosen)
    assert [set(batch) for batch in rounds] == [chosen, {"b", "c"}, {"f"}]


def test_dense_core() -> None:
    """A complete reciprocal graph on four senses requires three seeds."""
    graph = {x: set("abcd") - {x} for x in "abcd"}
    chosen, _ = seeds.reduce_graph(graph, (0, 0))
    assert len(chosen) == 3
    assert seeds.prune_seeds(graph, chosen) == chosen
    assert len(seeds.construction_rounds(graph, chosen)) == 2
