#!/usr/bin/env python3
r"""
Layer 4: dimensional consistency.

Layers 1 to 3 are syntactic. They cannot see that a constraint compares a
quantity in FLOP*J/s against a capacity in FLOP/s, because that formulation is
perfectly well-formed LaTeX with every symbol declared. Catching it requires
the notation table to carry units, which ISO 80000-1 asks for anyway.

Units are read from parentheses in the notation table, e.g.
    $q_i$ & compute demand of model $i$ (FLOP/s) \\
"""
import re, sys, pathlib
from collections import Counter

TABLE = re.compile(r"\\begin\{tabular\}(.*?)\\end\{tabular\}", re.S)
MATH = re.compile(r"\\begin\{(align|equation|gather)\*?\}(.*?)\\end\{\1\*?\}", re.S)
REL = re.compile(r"\\leq|\\geq|\\le\b|\\ge\b|=|<|>")


def parse_unit(s):
    """'FLOP/s' -> Counter({'FLOP':1,'s':-1}); '' or 'dimensionless' -> empty."""
    s = s.strip()
    if not s or s.lower().startswith("dimension"):
        return Counter()
    num, _, den = s.partition("/")
    u = Counter()
    for tok in re.findall(r"[A-Za-z]+", num):
        u[tok] += 1
    for tok in re.findall(r"[A-Za-z]+", den):
        u[tok] -= 1
    return Counter({k: v for k, v in u.items() if v})


def fmt(u):
    if not u:
        return "dimensionless"
    num = [k if v == 1 else f"{k}^{v}" for k, v in sorted(u.items()) if v > 0]
    den = [k if v == -1 else f"{k}^{-v}" for k, v in sorted(u.items()) if v < 0]
    return ("*".join(num) or "1") + ("/" + "*".join(den) if den else "")


def symbol_units(tex):
    """base symbol -> unit Counter, from the notation table."""
    out = {}
    for tbl in TABLE.findall(tex):
        for line in tbl.split(r"\\"):
            m = re.search(r"\$([^$]+)\$", line)
            if not m:
                continue
            base = re.match(r"\\?([A-Za-z]+)", re.sub(r"[_^].*", "", m.group(1).strip()))
            if not base:
                continue
            unit = re.search(r"\(([^)]*)\)\s*$", line.strip())
            if unit:
                out[base.group(1)] = parse_unit(unit.group(1))
    return out


def side_unit(expr, units):
    """Multiply the units of every declared symbol appearing on one side."""
    total, seen = {}, []
    body = re.sub(r"\\sum_\{[^}]*\}", " ", expr)
    body = re.sub(r"\\(?:quad|forall|in|leq|geq|le|ge|left|right|bigl|bigr)\b", " ", body)
    for m in re.finditer(r"\\?([A-Za-z]+)(?:_\{?[A-Za-z0-9,]*\}?)?", body):
        s = m.group(1)
        if s in units:
            # Counter's += drops non-positive counts, which would silently
            # delete every denominator; accumulate exponents manually
            for k, v in units[s].items():
                total[k] = total.get(k, 0) + v
            seen.append(s)
    return total, seen


def check(path):
    tex = pathlib.Path(path).read_text()
    units = symbol_units(tex)
    if not units:
        print(f"=== {path} ===\n  no units declared; layer 4 cannot run\n")
        return None
    print(f"=== {path} ===")
    print(f"  symbols carrying units : {len(units)}")
    bad = 0
    for _, blk in [(m.group(1), m.group(2)) for m in MATH.finditer(tex)]:
        for raw in blk.split(r"\\"):
            line = raw.strip().lstrip("&").strip()
            if not line or not REL.search(line):
                continue
            parts = REL.split(line)
            if len(parts) < 2:
                continue
            lhs, rhs = parts[0], parts[-1]
            lu, ls = side_unit(lhs, units)
            ru, rs = side_unit(rhs, units)
            if not ls or not rs:
                continue
            lu = {k: v for k, v in lu.items() if v}
            ru = {k: v for k, v in ru.items() if v}
            if lu != ru:
                bad += 1
                print(f"  MISMATCH  {fmt(lu)}  vs  {fmt(ru)}")
                print("            in: " + re.sub(r"\s+", " ", line)[:70])
                print(f"            lhs symbols {ls} / rhs symbols {rs}")
    print(f"  dimensional mismatches : {bad}\n")
    return bad


if __name__ == "__main__":
    tot = 0
    for p in sys.argv[1:]:
        r = check(p)
        tot += r or 0
    print(f"total mismatches: {tot}")
