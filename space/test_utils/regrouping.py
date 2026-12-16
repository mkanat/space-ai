"""Test utility for checking Collection equivalence by matching leaves (§§8 and 13)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.concepts import Collection, Entity

if TYPE_CHECKING:
    from space.core.concepts import Participant


def equivalent(x: Participant, y: Participant) -> bool:
    """Compare valid descriptions by total contribution without arithmetic."""
    if x is y:
        return True
    if isinstance(x, Entity) or isinstance(y, Entity):
        return False
    left: list[Participant] = [x]
    right: list[Participant] = [y]
    # Padding doubles both lists at each level. At maximum depth k this
    # takes exponential time and space (2**k references per side), even
    # when the original descriptions share subtrees.
    while _has_branch(left) or _has_branch(right):
        left = _expand(left)
        right = _expand(right)

    # Both sides have the same number of slots. Match each reference once.
    for leaf in left:
        if leaf not in right:
            return False
        right.remove(leaf)
    return True


def _has_branch(layer: list[Participant]) -> bool:
    return any(isinstance(node, Collection) for node in layer)


def _expand(layer: list[Participant]) -> list[Participant]:
    """Open each branch. Pad a leaf by repeating its reference in both slots."""
    result: list[Participant] = []
    for node in layer:
        if isinstance(node, Entity):
            result.extend((node, node))
        else:
            result.extend((node.left, node.right))
    return result
