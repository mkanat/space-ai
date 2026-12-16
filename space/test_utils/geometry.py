"""Shared fixtures for tests of Entity relationships."""

from __future__ import annotations

from typing import TYPE_CHECKING

from space.core.observer import Observer
from space.core.universe import Universe

if TYPE_CHECKING:
    from space.core.concepts import Entity


def four_entities() -> tuple[Universe, Entity, Entity, Entity, Entity]:
    """Four Entities with no relationships."""
    s = Universe()
    a = Observer.create(s)
    b = Observer.create(s)
    c = Observer.create(s)
    d = Observer.create(s)
    return s, a, b, c, d
