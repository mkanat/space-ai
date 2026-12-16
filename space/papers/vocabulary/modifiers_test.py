"""Check the complete two-modifier example in the paper."""

from __future__ import annotations

from space.papers.vocabulary import modifiers


def test_two_modifiers() -> None:
    """All three-way answers follow from the base comparisons alone."""
    basis = modifiers.make_basis()
    assert len(basis) == 106
    assert modifiers.replay(basis) == 9828
