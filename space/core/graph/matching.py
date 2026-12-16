"""Compare sums of squared Entity distances using the graph's distance ordering."""

from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING

from space.core.concepts import Similarity

if TYPE_CHECKING:
    from collections.abc import Container, Mapping

    from space.core.question import Comparison, EntityPair

type Order = Mapping[EntityPair, Container[EntityPair]]


def _can_match_all_terms(left: Comparison, right: Comparison, order: Order) -> bool:
    """Check whether each left term can be paired with a right term at least as large.

    The counts give the number of copies of each term. Each right copy can
    be used once. A path from P to Q permits matching a copy of P to one of Q.
    """
    # A nested Collection can give a pair a large coefficient. Move whole
    # batches along augmenting paths instead of creating one vertex per unit.
    residual: dict[EntityPair, Comparison] = {pair: {} for pair in right}
    for pair, count in left.items():
        residual[pair] = {other: count for other in right if other in order[pair]}

    available = right.copy()
    for start, count in left.items():
        needed = count
        while needed:
            # Reverse edges let later pairs reassign an earlier match.
            pending = deque([start])
            parent = {start: start}
            while pending:
                end = pending.popleft()
                if available.get(end, 0):
                    break
                for other, capacity in residual[end].items():
                    if capacity and other not in parent:
                        parent[other] = end
                        pending.append(other)
            else:
                return False

            amount = min(needed, available[end])
            path: list[tuple[EntityPair, EntityPair]] = []
            node = end
            while node != start:
                prev = parent[node]
                amount = min(amount, residual[prev][node])
                path.append((prev, node))
                node = prev
            for a, b in path:
                residual[a][b] -= amount
                residual[b][a] = residual[b].get(a, 0) + amount
            available[end] -= amount
            needed -= amount
    return True


def infer_answer(terms: Comparison, order: Order) -> Similarity | None:
    """Deduce a preference or tie from the signed coefficients and graph order.

    Matching every positive term to a negative term of at least the same
    magnitude proves the first alternative is at least as close. Matching
    both ways proves a tie. If neither direction works, return None.
    """
    # A match that cannot be reversed has a strict inequality or a leftover
    # term. Every squared distance between distinct Entities is positive.
    left = {pair: n for pair, n in terms.items() if n > 0}
    right = {pair: -n for pair, n in terms.items() if n < 0}
    forward = _can_match_all_terms(left, right, order)
    backward = _can_match_all_terms(right, left, order)
    if forward and backward:
        return Similarity.EQUAL
    if forward:
        return Similarity.FIRST
    if backward:
        return Similarity.SECOND
    return None
