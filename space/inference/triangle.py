"""Decide triangle comparisons by intersecting a line with the possible squared sides."""

from __future__ import annotations

from fractions import Fraction
from typing import TYPE_CHECKING

from space.core.concepts import Similarity

if TYPE_CHECKING:
    from space.core.question import Comparison, EntityPair


def infer_answer(
    pairs: list[EntityPair],
    facts: list[tuple[Comparison, Similarity]],
    terms: Comparison,
) -> Similarity | None:
    """Infer an unbalanced comparison from givens invariant under a common shift.

    Adding the same constant to all squared sides preserves the givens and
    eventually gives the sign of the coefficient sum (§30). Any other answer
    must therefore admit a tie along the way.
    """
    a, b, c = (terms.get(pair, 0) for pair in pairs)
    total = a + b + c
    norm_squared = a * a + b * b + c * c
    # For squared sides x, a tie means (a,b,c) · x = 0. Fix sum(x) to
    # 3*norm_squared - total² to remove scale. The line is x = center + t*direction.
    center = {pair: norm_squared - total * terms.get(pair, 0) for pair in pairs}
    direction = dict(zip(pairs, (b - c, c - a, a - b), strict=True))
    # Heron's inequality sum(x)² >= 2 sum(x_i²) then becomes t² <= limit.
    limit = -(a * b + b * c + c * a)

    # Each squared side must stay positive, including at a collinear tie.
    positive = [(center[pair], direction[pair]) for pair in pairs]
    zeros: list[tuple[int, int]] = []
    for fact, choice in facts:
        offset = sum(n * center[pair] for pair, n in fact.items())
        slope = sum(n * direction[pair] for pair, n in fact.items())
        match choice:
            case Similarity.FIRST:
                positive.append((-offset, -slope))
            case Similarity.SECOND:
                positive.append((offset, slope))
            case Similarity.EQUAL:
                zeros.append((offset, slope))

    if _can_satisfy_bounds(limit, positive, zeros):
        return None
    return Similarity.FIRST if total < 0 else Similarity.SECOND


def _can_satisfy_bounds(
    limit: int, positive: list[tuple[int, int]], zeros: list[tuple[int, int]]
) -> bool:
    """Check signs of offset + slope*t for some t with t² <= limit."""
    # A nonconstant equality fixes t, possibly at a collinear endpoint.
    for offset, slope in zeros:
        if slope:
            t = Fraction(-offset, slope)
            return (
                t * t <= limit
                and all(a + b * t == 0 for a, b in zeros)
                and all(a + b * t > 0 for a, b in positive)
            )
        if offset:
            return False

    # Only strict inequalities remain. Start outside the closed area bound.
    lower, upper = Fraction(-limit - 1), Fraction(limit + 1)
    for offset, slope in positive:
        if slope > 0:
            lower = max(lower, Fraction(-offset, slope))
        elif slope < 0:
            upper = min(upper, Fraction(-offset, slope))
        elif offset <= 0:
            return False
    return (
        lower < upper
        and (lower < 0 or lower * lower < limit)
        and (upper > 0 or upper * upper < limit)
    )
