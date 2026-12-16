"""Check real boundary cases in the polynomial sign enumeration."""

from __future__ import annotations

import sympy

from space.inference import signs


def test_constant_signs() -> None:
    """Substitution can leave no variables or a variable absent from every term."""
    (x,) = sympy.symbols("x:1")
    constants = [-sympy.S.One, sympy.S.Zero, sympy.S.One]
    assert list(signs.enumerate_signs(constants, [])) == [(-1, 0, 1)]
    assert list(signs.enumerate_signs(constants, [x])) == [(-1, 0, 1)]


def test_negative_leading_coefficient() -> None:
    """A negative leading coefficient reverses both signs between the roots."""
    x, y = sympy.symbols("x:2")
    rows = set(signs.enumerate_signs([x, x * y, x * y - x, y], [x, y]))
    assert {row[1:] for row in rows if row[0] == -1} == {
        (1, 1, -1),
        (0, 1, 0),
        (-1, 1, 1),
        (-1, 0, 1),
        (-1, -1, 1),
    }


def test_repeated_and_shared_roots() -> None:
    """Retain zero signs, including shared irrational roots of even multiplicity."""
    (x,) = sympy.symbols("x:1")
    p = x**2 - 2 * sympy.S.One
    assert set(signs.enumerate_signs([p, p**2, sympy.S.Zero], [x])) == {
        (1, 1, 0),
        (-1, 1, 0),
        (0, 0, 0),
    }


def test_leading_coefficient_vanishes() -> None:
    """A polynomial can specialize to a constant or vanish on a whole line."""
    x, y = sympy.symbols("x:2")
    rows = set(signs.enumerate_signs([x, y, x * y, x * y + sympy.S.One], [x, y]))
    assert {row for row in rows if row[0] == 0} == {(0, s, 0, 1) for s in (-1, 0, 1)}
    assert {row[-1] for row in rows if row[:2] == (1, -1)} == {-1, 0, 1}
    assert all(product == a * b for a, b, product, _ in rows)


def test_singular_boundary() -> None:
    """Only a tie and SECOND survive the two Gram blocks in the Stability example."""
    b, c = sympy.symbols("d:2")
    rows = signs.enumerate_signs(
        [b, c, 2 * sympy.S.One - b**2, b * c - sympy.S.One, 2 * c - b], [b, c]
    )
    assert {s for x, y, p, q, s in rows if x > 0 and y > 0 and p >= 0 and q >= 0} == {
        0,
        1,
    }
