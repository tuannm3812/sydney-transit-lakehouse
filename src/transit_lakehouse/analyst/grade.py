"""Execution match: does the analyst's query return the reference result?

The eval does not compare SQL text or the wording of the answer. It
runs the reference query and the analyst's answer query on the same
data and compares the results, leniently where people differ and
strictly where the answer would change:

- column names and column order do not matter, and extra columns in
  the analyst's result are allowed; each reference column must match
  one of the analyst's columns, value for value;
- the number of rows must be the same; row order matters only when the
  question says so (``ordered: true``, for "top 5" questions);
- whole numbers must be equal; other numbers may differ by 1% or by
  0.0006 (a share rounded to 0.1%), or be the reference rounded to 1
  to 3 decimals; a share (a fraction from 0 to 1) may be given as a
  percentage (x100), nothing else may;
- unordered rows are paired as multisets under these tolerances;
- dates and text compare as text, so 2026-11-30 matches '2026-11-30'.
"""

from __future__ import annotations

import datetime as dt
import decimal
from collections.abc import Sequence

REL_TOL = 0.01
ABS_TOL = 0.0006


def _num(v: object) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float, decimal.Decimal)):
        return float(v)
    return None


def _text(v: object) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, (dt.datetime, dt.date, dt.time)):
        return v.isoformat()
    return str(v).strip()


def value_equal(ref: object, got: object, scale: float = 1.0) -> bool:
    if ref is None or got is None:
        return ref is None and got is None
    r, g = _num(ref), _num(got)
    if r is None or g is None:
        # text, dates, or a number against text: compare the text forms
        return _text(ref) == _text(got)
    g = g / scale
    if isinstance(ref, int):
        # counts are exact, and never a percentage
        return scale == 1.0 and r == g
    if abs(r - g) <= max(REL_TOL * abs(r), ABS_TOL):
        return True
    return _rounded_from(r, g)


def _rounded_from(r: float, g: float) -> bool:
    """g is r rounded to g's own decimals (at least one), e.g. 0.3 from
    0.303: the 1% band is too tight for small values shown to 0.1."""
    text = repr(g)
    if "e" in text or "." not in text:
        return False
    places = len(text.split(".")[1].rstrip("0"))
    return 1 <= places <= 3 and abs(round(r, places) - g) < 1e-9


def _sort_key(v: object, scale: float = 1.0) -> tuple:
    n = _num(v)
    if v is None:
        return (0, 0.0, "")
    if n is not None:
        return (1, round(n / scale, 6), "")
    return (2, 0.0, _text(v))


def _scales(ref: list[object]) -> tuple[float, ...]:
    """A column may be read as a percentage only if it is a share: every
    value a non-integer number from 0 to 1. Delays, counts and averages
    get no x100 (Codex review, 11 Dec)."""
    values = [v for v in ref if v is not None]
    if values and all(
        isinstance(v, (float, decimal.Decimal)) and 0 <= v <= 1 for v in values
    ):
        return (1.0, 100.0)
    return (1.0,)


def _pair_up(ref: list, got: list, equal, key_ref, key_got) -> bool:
    """Match two equal-length lists as multisets under a tolerant
    ``equal``. Both are sorted, then each reference item takes the first
    free item near its own position that it equals, so values within
    tolerance that sort in a different order still pair up."""
    ref = sorted(ref, key=key_ref)
    got = sorted(got, key=key_got)
    free = [True] * len(got)
    window = 8
    for i, r in enumerate(ref):
        lo, hi = max(0, i - window), min(len(got), i + window + 1)
        for k in range(lo, hi):
            if free[k] and equal(r, got[k]):
                free[k] = False
                break
        else:
            # The quick pass can fail on a right answer: with many values
            # within tolerance of each other, an early item may take the
            # partner a later one needed, or sit beyond the window
            # (Codex review, 14 Dec). Settle it with a full matching.
            return _full_match(ref, got, equal)
    return True


MAX_FULL_MATCH = 3000  # rows; larger results keep the quick pass only


def _full_match(ref: list, got: list, equal) -> bool:
    """Whether every ref item can pair with its own got item (Kuhn's
    augmenting paths over the ``equal`` relation)."""
    n = len(ref)
    if n > MAX_FULL_MATCH:
        return False
    edges = [[k for k in range(n) if equal(r, got[k])] for r in ref]
    owner = [-1] * n  # got index -> ref index paired with it

    def augment(i: int, seen: list[bool]) -> bool:
        # iterative depth-first search, so long chains need no recursion
        stack = [(i, iter(edges[i]))]
        path: list[tuple[int, int]] = []
        while stack:
            node, it = stack[-1]
            for k in it:
                if seen[k]:
                    continue
                seen[k] = True
                path.append((node, k))
                if owner[k] == -1:
                    for a, b in path:
                        owner[b] = a
                    return True
                stack.append((owner[k], iter(edges[owner[k]])))
                break
            else:
                stack.pop()
                if path:
                    path.pop()
        return False

    for i in range(n):
        if not edges[i] or not augment(i, [False] * n):
            return False
    return True


def _column_match(
    ref: list[object], got: list[object], ordered: bool
) -> float | None:
    """The scale at which a got column matches a ref column, or None."""
    for scale in _scales(ref):
        if ordered:
            ok = all(
                value_equal(r, g, scale) for r, g in zip(ref, got, strict=True)
            )
        else:
            ok = _pair_up(
                ref,
                got,
                lambda r, g, s=scale: value_equal(r, g, s),
                _sort_key,
                lambda v, s=scale: _sort_key(v, s),
            )
        if ok:
            return scale
    return None


def compare(
    ref_rows: Sequence[Sequence[object]],
    got_rows: Sequence[Sequence[object]],
    ordered: bool = False,
) -> tuple[bool, str]:
    """(match, reason). ``reason`` is empty on a match."""
    if len(ref_rows) != len(got_rows):
        return False, f"{len(got_rows)} rows, expected {len(ref_rows)}"
    if not ref_rows:
        return True, ""
    n_ref, n_got = len(ref_rows[0]), len(got_rows[0])
    ref_cols = [[r[j] for r in ref_rows] for j in range(n_ref)]
    got_cols = [[r[k] for r in got_rows] for k in range(n_got)]
    options: list[list[tuple[int, float]]] = []
    for j in range(n_ref):
        opts = [
            (k, s)
            for k in range(n_got)
            if (s := _column_match(ref_cols[j], got_cols[k], ordered))
            is not None
        ]
        if not opts:
            return False, f"no column matches reference column {j + 1}"
        options.append(opts)

    def rows_match(mapping: list[tuple[int, float]]) -> bool:
        ref_t = [tuple(r) for r in ref_rows]
        got_t = [tuple(r[k] for k, _ in mapping) for r in got_rows]
        scales = [s for _, s in mapping]

        def equal(rt: tuple, gt: tuple) -> bool:
            return all(
                value_equal(r, g, s)
                for r, g, s in zip(rt, gt, scales, strict=True)
            )

        if ordered:
            return all(
                equal(rt, gt) for rt, gt in zip(ref_t, got_t, strict=True)
            )
        return _pair_up(
            ref_t,
            got_t,
            equal,
            lambda t: [_sort_key(v) for v in t],
            lambda t: [
                _sort_key(v, s) for v, s in zip(t, scales, strict=True)
            ],
        )

    def search(j: int, used: set[int], mapping: list) -> bool:
        if j == n_ref:
            return rows_match(mapping)
        for k, s in options[j]:
            if k not in used and search(j + 1, used | {k}, [*mapping, (k, s)]):
                return True
        return False

    if search(0, set(), []):
        return True, ""
    return False, "columns match one by one but not row by row"
