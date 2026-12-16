"""Equal Contribution for Entities and Collections (§§29 and 30)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.concepts import Collection, Entity

if TYPE_CHECKING:
    from space.core.concepts import Participant


def units(*participants: Participant) -> int:
    """Return the smallest common denominator for all leaf contributions."""
    depth = 0
    pending = [(p, 0) for p in participants]
    while pending:
        node, level = pending.pop()
        if isinstance(node, Collection):
            depth = max(depth, level + 1)
            pending.extend(((node.left, level + 1), (node.right, level + 1)))
    # A leaf at depth d receives 1/2**d of the whole (§3).
    return 1 << depth


def totals(p: Participant, units: int) -> dict[Entity, int]:
    """Count each Entity's shares using the common scale for the question."""
    result: dict[Entity, int] = {}
    pending = [(p, units)]
    while pending:
        node, share = pending.pop()
        if isinstance(node, Entity):
            result[node] = result.get(node, 0) + share
        else:
            half = share // 2
            pending.extend(((node.left, half), (node.right, half)))
    return result
