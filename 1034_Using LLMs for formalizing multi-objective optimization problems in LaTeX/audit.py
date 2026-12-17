#!/usr/bin/env python3
r"""
Audit a LaTeX optimisation formulation.

Layer 1  symbol consistency : every symbol used in an equation must be declared
                              exactly once in the notation table, and every
                              declared symbol must be used.
Layer 2  index binding      : every subscript index must be bound by a \sum, a
                              \forall, or an explicit set membership.
Layer 3  ISO 80000-2 typography : operator and function names are set upright,
                              not italic; variables are italic.
"""
import re, sys, pathlib

# ISO 80000-2:2019 requires operator/function names upright. In LaTeX these have
# dedicated macros; writing them as bare letters typesets them as a product of
# italic variables.
UPRIGHT_OPS = ["max", "min", "sup", "inf", "log", "exp", "ln", "det",
               "arg", "lim", "sin", "cos", "tan"]
TEXT_PHRASES = [r"subject\\?\s*to", r"s\.t\.", r"where", r"such that"]


TEXTISH = re.compile(r"\\(?:text|mathrm|mbox|operatorname)\s*\{[^{}]*\}")

def strip_text(s):
    """Remove upright-text spans; their content is prose, not mathematics."""
    return TEXTISH.sub(" ", s)

MATH_ENV = re.compile(r"\\begin\{(align|equation|gather)\*?\}(.*?)\\end\{\1\*?\}", re.S)
TABLE = re.compile(r"\\begin\{tabular\}(.*?)\\end\{tabular\}", re.S)


def math_blocks(tex):
    return [strip_text(m.group(2)) for m in MATH_ENV.finditer(tex)]


def declared_symbols(tex):
    """Symbols listed in the notation table, as base letter -> count."""
    decl = {}
    for tbl in TABLE.findall(tex):
        for line in tbl.split(r"\\"):
            m = re.search(r"\$([^$]+)\$", line)
            if not m:
                continue
            base = base_letter(m.group(1))
            if base:
                decl[base] = decl.get(base, 0) + 1
    return decl


def base_letter(expr):
    """Strip subscripts/superscripts and macros, return the base identifier."""
    expr = expr.strip()
    expr = re.sub(r"[_^]\{[^}]*\}", "", expr)
    expr = re.sub(r"[_^].", "", expr)
    m = re.match(r"\\?([A-Za-z]+)", expr)
    return m.group(1) if m else None


def used_symbols(blocks):
    """Base identifiers appearing in math, excluding bound indices and macros."""
    used = {}
    for b in blocks:
        # keep Greek letters as symbols; drop structural macros only
        body = re.sub(r"\\(alpha|beta|gamma|delta|epsilon|zeta|eta|theta|iota|"
                      r"kappa|lambda|mu|nu|xi|rho|sigma|tau|phi|chi|psi|omega|"
                      r"Gamma|Delta|Theta|Lambda|Xi|Sigma|Phi|Psi|Omega)(?![a-zA-Z])",
                      lambda m: "\u00A7" + m.group(1) + "\u00A7", b)
        body = re.sub(r"\\[a-zA-Z]+", " ", body)
        body = body.replace("\u00A7", "")
        body = re.sub(r"\{[^{}]*\}", lambda m: m.group(0), body)
        for m in re.finditer(r"(?<![\\A-Za-z])([A-Za-z]+)(?:_\{?([A-Za-z0-9,]+)\}?)?", body):
            sym, sub = m.group(1), m.group(2)
            if len(sym) > 1 and sym not in ("alpha","beta","gamma","delta","epsilon",
                "zeta","eta","theta","iota","kappa","lambda","mu","nu","xi","rho",
                "sigma","tau","phi","chi","psi","omega","Gamma","Delta","Theta",
                "Lambda","Xi","Sigma","Phi","Psi","Omega"):
                continue
            used.setdefault(sym, set())
            if sub:
                used[sym] |= set(re.findall(r"[A-Za-z]", sub))
    return used


def bound_indices(block):
    """Indices bound by a summation, a quantifier, or set membership."""
    bound = set()
    for m in re.finditer(r"\\sum_\{?\\?([A-Za-z])\s*\\in", block):
        bound.add(m.group(1))
    # a quantifier may bind several indices: \forall i \in M, j \in S
    for m in re.finditer(r"\\forall(.{0,60})", block):
        tail = m.group(1)
        # bind only the identifier immediately preceding \in, plus bare
        # identifiers in a comma list; never the set name that follows \in
        for g in re.finditer(r"(?<![A-Za-z\\])([A-Za-z])\s*\\in", tail):
            bound.add(g.group(1))
        for g in re.finditer(r",\s*\\?;?\s*(?<![A-Za-z])([A-Za-z])(?![A-Za-z])\s*(?:\\in|,|$)", tail):
            bound.add(g.group(1))
    for m in re.finditer(r"\\sum_\{?\\?([A-Za-z])\s*=", block):
        bound.add(m.group(1))
    return bound


def free_index_report(blocks):
    """Subscript indices used but never bound, per equation line."""
    issues = []
    for b in blocks:
        for raw in b.split(r"\\"):
            line = raw.strip()
            if not line:
                continue
            bound = bound_indices(line)
            # the subscript of an optimisation operator names the decision
            # variable, not an index, so it is not an unbound index
            for m in re.finditer(r"(?:\\)?(?:min|max)_\{?([A-Za-z])", line):
                bound.add(m.group(1))
            subs = set()
            for m in re.finditer(r"[A-Za-z]_\{([A-Za-z0-9,]+)\}", line):
                subs |= set(re.findall(r"[A-Za-z]", m.group(1)))
            for m in re.finditer(r"[A-Za-z]_([A-Za-z])(?![A-Za-z])", line):
                subs.add(m.group(1))
            free = {s for s in subs if s not in bound and s.islower()}
            if free:
                snippet = re.sub(r"\s+", " ", line)[:64]
                issues.append((sorted(free), snippet))
    return issues


def typography_report(blocks):
    issues = []
    for b in blocks:
        for op in UPRIGHT_OPS:
            # bare operator name not preceded by a backslash
            for m in re.finditer(r"(?<!\\)(?<![A-Za-z])" + op + r"(?![A-Za-z])", b):
                issues.append((op, r"\%s" % op,
                               "operator name set italic; ISO 80000-2 requires upright"))
        for ph in TEXT_PHRASES:
            for m in re.finditer(ph, b):
                issues.append((m.group(0), r"\text{%s}" % m.group(0).replace("\\", ""),
                               "prose set in math italic; should be upright text"))
    # de-duplicate while preserving order
    seen, out = set(), []
    for it in issues:
        if it[0] not in seen:
            seen.add(it[0]); out.append(it)
    return out


def audit(path):
    tex = pathlib.Path(path).read_text()
    blocks = math_blocks(tex)
    decl = declared_symbols(tex)
    used = used_symbols(blocks)

    ignore = set("dxyz") | set()   # nothing ignored by default; kept explicit
    used_bases = set(used) - bound_all(blocks)

    undeclared = sorted(s for s in used_bases if s not in decl)
    unused = sorted(s for s in decl if s not in used_bases)
    duplicated = sorted(s for s, n in decl.items() if n > 1)
    free = free_index_report(blocks)
    typo = typography_report(blocks)

    print(f"=== {path} ===")
    print(f"  equations parsed        : {sum(len(b.split(chr(92)*2)) for b in blocks)}")
    print(f"  symbols declared        : {len(decl)}")
    print(f"  symbols used            : {len(used_bases)}")
    print(f"  [L1] used, not declared : {undeclared or 'none'}")
    print(f"  [L1] declared, not used : {unused or 'none'}")
    print(f"  [L1] declared twice     : {duplicated or 'none'}")
    print(f"  [L2] free indices       : {len(free)}")
    for f, s in free:
        print(f"        index {','.join(f)} unbound in: {s}")
    print(f"  [L3] typography defects : {len(typo)}")
    for bad, good, why in typo:
        print(f"        '{bad}' -> {good}  ({why})")
    total = len(undeclared) + len(unused) + len(duplicated) + len(free) + len(typo)
    print(f"  TOTAL DEFECTS           : {total}")
    return total


def bound_all(blocks):
    b = set()
    for blk in blocks:
        b |= bound_indices(blk)
    return b


if __name__ == "__main__":
    grand = 0
    for p in sys.argv[1:]:
        grand += audit(p)
        print()
    print(f"grand total across {len(sys.argv)-1} file(s): {grand}")
