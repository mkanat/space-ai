"""Infer a Collection's answer from its members or a member's answer from the whole."""

from __future__ import annotations

from space.core.concepts import Similarity


def infer_collection_answer(left: Similarity, right: Similarity) -> Similarity | None:
    """Combine member preferences when Agreement determines the answer (§28)."""
    if left is Similarity.EQUAL:
        return right
    if right is Similarity.EQUAL or left is right:
        return left
    return None


def infer_member_answer(whole: Similarity, member: Similarity) -> Similarity | None:
    """Infer the other member's answer when Agreement permits only one."""
    if member is Similarity.EQUAL:
        return whole
    if member is whole:
        return None
    # If the other member tied or agreed, the whole would favor the same side.
    return Similarity.SECOND if member is Similarity.FIRST else Similarity.FIRST
