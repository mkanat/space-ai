"""Enumerate attainable polynomial signs by eliminating one real variable at a time."""

from __future__ import annotations

from typing import TYPE_CHECKING

lazy import sympy

if TYPE_CHECKING:
    from collections.abc import Iterator

    from sympy import Expr

type Row = dict[Expr, int]
type Cell = tuple[Expr | None, Row]


class _Projection:
    """Lower-degree polynomials needed to find signs between and at real roots."""

    def __init__(self, expressions: list[Expr], x: Expr) -> None:
        self._variable: Expr = x
        self._by_degree: dict[int, list[Expr]] = {}
        self._lead: dict[Expr, Expr] = {}
        self._tail: dict[Expr, Expr] = {}
        self._remainders: dict[tuple[Expr, Expr], Expr] = {}
        self.expressions: list[Expr] = [self._register(expr) for expr in expressions]
        dividends: list[tuple[Expr, int]] = []
        for degree in range(max(self._by_degree), 0, -1):
            # Each new polynomial has lower degree than the current divisor.
            current = self._by_degree.get(degree, [])
            dividends.extend((f, degree) for f in current)
            for g in current:
                self._tail[g] = self._register(g - self._lead[g] * x**degree)
                _ = self._register(g.diff(x))
                for f, f_degree in dividends:
                    if f != g:
                        remainder = self._compute_remainder(f, g, f_degree, degree)
                        self._remainders[(f, g)] = self._register(remainder)
        self.coefficients: list[Expr] = list(dict.fromkeys(self._lead.values()))

    def _register(self, expr: Expr) -> Expr:
        expr = sympy.expand(expr)
        if expr not in self._lead:
            polynomial = sympy.Poly(expr, self._variable)
            degree = 0 if polynomial.is_zero else int(polynomial.degree())
            self._by_degree.setdefault(degree, []).append(expr)
            self._lead[expr] = polynomial.LC()
        return expr

    def _compute_remainder(self, f: Expr, g: Expr, f_degree: int, g_degree: int) -> Expr:
        """Preserve the sign of f at roots of g without dividing by a variable."""
        x = self._variable
        lead = self._lead[g]
        steps = f_degree - g_degree + 1
        result = f
        for shift in reversed(range(steps)):
            result = sympy.expand(
                lead * result - result.coeff(x, g_degree + shift) * x**shift * g
            )
        # Multiplying by an even power of the nonzero leading coefficient
        # preserves the sign even when that coefficient is negative.
        return result * lead if steps % 2 else result

    def lift(self, base: Row) -> Iterator[Row]:
        """Extend one coefficient sign pattern to every attainable sign pattern in x."""
        cells: list[Cell] = [(None, base)]
        for degree in sorted(self._by_degree):
            if degree == 0:
                continue
            for f in self._by_degree[degree]:
                lead = base[self._lead[f]]
                if not lead:
                    for _, row in cells:
                        row[f] = row[self._tail[f]]
                    continue
                # All derivative roots have already split the line. At each
                # earlier root the corresponding remainder gives the new sign.
                for root, row in cells:
                    if root is not None:
                        row[f] = row[self._remainders[(f, root)]]
                cells = _split_intervals(cells, f, lead, degree)
        for _, row in cells:
            yield row


def _split_intervals(cells: list[Cell], f: Expr, lead: int, degree: int) -> list[Cell]:
    """Insert the unique interior root wherever the endpoint signs differ strictly."""
    result: list[Cell] = []
    for i, (root, row) in enumerate(cells):
        if root is not None:
            result.append((root, row))
            continue
        left = cells[i - 1][1][f] if i else (-lead if degree % 2 else lead)
        right = cells[i + 1][1][f] if i + 1 < len(cells) else lead
        if left * right < 0:
            result.extend(
                ((None, row | {f: left}), (f, row | {f: 0}), (None, row | {f: right}))
            )
        else:
            row[f] = left or right
            result.append((None, row))
    return result


def _scan_roots(expressions: list[Expr], x: Expr) -> Iterator[tuple[int, ...]]:
    """Cross the real roots in order, flipping signs at odd multiplicities."""
    row: list[int] = []
    for expr in expressions:
        p = sympy.Poly(expr, x)
        lead = int(sympy.sign(p.LC()))
        row.append(-lead if lead and int(p.degree()) % 2 else lead)
    yield tuple(row)
    for _, multiplicities in sympy.intervals(expressions):
        at_root = row.copy()
        for i, multiplicity in multiplicities.items():
            at_root[i] = 0
            if multiplicity % 2:
                row[i] = -row[i]
        yield tuple(at_root)
        yield tuple(row)


def enumerate_signs(
    expressions: list[Expr], variables: list[Expr]
) -> Iterator[tuple[int, ...]]:
    """Yield simultaneous signs, including zero at every boundary."""
    while variables and not any(variables[-1] in e.free_symbols for e in expressions):
        variables = variables[:-1]
    if not variables:
        yield tuple(int(sympy.sign(e)) for e in expressions)
    elif len(variables) == 1:
        yield from _scan_roots(expressions, variables[0])
    else:
        projection = _Projection(expressions, variables[-1])
        for vector in enumerate_signs(projection.coefficients, variables[:-1]):
            base = dict(zip(projection.coefficients, vector, strict=True))
            for row in projection.lift(base):
                yield tuple(row[f] for f in projection.expressions)
