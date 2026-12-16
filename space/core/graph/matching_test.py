"""Check the matching of weighted Entity distances."""

from __future__ import annotations

from space.core.concepts import Entity, Similarity
from space.core.graph import matching


def test_reassign_units() -> None:
    """The second pair needs the first partner, so move part of the first match."""
    a, b, c, d, e = (Entity() for _ in range(5))
    ab, ac, ad, ae = (frozenset((a, x)) for x in (b, c, d, e))
    terms = {ab: 3, ac: 1, ad: -2, ae: -2}
    order: matching.Order = {ab: {ab, ad, ae}, ac: {ac, ad}, ad: {ad}, ae: {ae}}
    assert matching.infer_answer(terms, order) is Similarity.FIRST

    # Every left term still has a partner, but three units cannot fit into two.
    terms = {ab: 1, ac: 3, ad: -2, ae: -2}
    assert matching.infer_answer(terms, order) is None
