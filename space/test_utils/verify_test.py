"""Check how the test solver handles inconclusive results."""

from __future__ import annotations

from unittest import mock

import pytest
import z3

from space.core.concepts import Entity, Similarity
from space.core.question import Question
from space.test_utils import verify
from space.test_utils.verify import InconclusiveError

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_unknown() -> None:
    """A solver timeout cannot exclude an answer."""
    fact = Question(Entity(), Entity(), Entity()).with_answer(Similarity.FIRST)
    with (
        mock.patch.object(z3.Solver, "check", return_value=z3.unknown),
        mock.patch.object(z3.Solver, "reason_unknown", return_value="timeout"),
        pytest.raises(InconclusiveError, match="timeout"),
    ):
        _ = verify.feasible([fact])
