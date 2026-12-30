#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Build 5,000 verified UGC NET Code 87 Computer Science & Applications
(plus CSIR/GATE-depth) questions across 10 units, 10 study guides, 155 high-yield
mnemonics, and 4 A4 print cheat sheets."""

import ipaddress
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from subject_pack_utils import BankBuilder, nfc

SUBJECT = "computer-science"
TRACK = "ugc-net-cs"

UNITS = [
    {"number": 1, "title_en": "Discrete Structures & Optimization", "title_hi": "विविक्त संरचनाएँ एवं इष्टतमीकरण", "title_sa": "विविक्त-संरचनाः इष्टतमीकरणञ्च", "subtopics": ["Logic, Sets & Relations", "Combinatorics & Recurrences", "Graph Theory & Trees", "Boolean Algebra & LPP/PERT"]},
    {"number": 2, "title_en": "Computer System Architecture", "title_hi": "कम्प्यूटर तंत्र स्थापत्य", "title_sa": "सङ्गणक-तन्त्र-स्थापत्यम्", "subtopics": ["Digital Logic & IEEE-754", "Pipelining & Speedup", "Cache Mapping & EMAT", "Virtual Memory, I/O & Flynn"]},
    {"number": 3, "title_en": "Programming Languages & Computer Graphics", "title_hi": "प्रोग्रामिंग भाषाएँ एवं कम्प्यूटर ग्राफिक्स", "title_sa": "प्रोग्रामिंग-भाषाः चित्रक्रीडा च", "subtopics": ["C/C++, OOP & JVM", "Parameter Passing & Scoping", "2D/3D Transformations & Clipping", "Rasterization, Curves & Z-Buffer"]},
    {"number": 4, "title_en": "Database Management Systems (DBMS)", "title_hi": "डेटाबेस प्रबन्धन प्रणाली", "title_sa": "दत्तांशकोश-प्रबन्धन-प्रणाली", "subtopics": ["Relational Algebra & SQL", "Normalization & Functional Dependencies", "B/B+ Trees & Hashing", "Transactions, 2PL, Recovery & Mining"]},
    {"number": 5, "title_en": "System Software & Operating Systems", "title_hi": "सिस्टम सॉफ्टवेयर एवं ऑपरेटिंग सिस्टम", "title_sa": "तन्त्र-सॉफ्टवेयर प्रचालन-तन्त्रञ्च", "subtopics": ["CPU Scheduling", "Synchronization & Deadlocks", "Paging & Page Replacement", "Disk Scheduling, Files & Unix"]},
    {"number": 6, "title_en": "Software Engineering", "title_hi": "सॉफ्टवेयर अभियांत्रिकी", "title_sa": "सॉफ्टवेयर-अभियान्त्रिकी", "subtopics": ["Process Models & Agile", "Cohesion, Coupling & UML", "Cyclomatic Complexity, FP & COCOMO", "Testing, CMMI & Reliability"]},
    {"number": 7, "title_en": "Data Structures & Algorithms", "title_hi": "डेटा संरचनाएँ एवं कलनविधि", "title_sa": "दत्तांश-संरचनाः कलनविधयश्च", "subtopics": ["Asymptotics & Master Theorem", "Trees, Heaps & Hashing", "Greedy, DP & Graph Algorithms", "String Matching & NP-Completeness"]},
    {"number": 8, "title_en": "Theory of Computation & Compilers", "title_hi": "संगणना सिद्धान्त एवं कम्पाइलर", "title_sa": "सङ्गणना-सिद्धान्तः कम्पाइलरश्च", "subtopics": ["Chomsky Hierarchy & Automata", "Closure, Pumping Lemma & Decidability", "LL(1)/LR Parsers & FIRST/FOLLOW", "SDT, Optimization & Code Gen"]},
    {"number": 9, "title_en": "Data Communication & Computer Networks", "title_hi": "डेटा संचार एवं कम्प्यूटर नेटवर्क", "title_sa": "दत्तांश-सञ्चारः सङ्गणक-जालञ्च", "subtopics": ["Shannon/Nyquist & Error Control", "Flow Control & MAC Protocols", "CIDR Subnetting & Routing", "TCP/UDP, DNS & Cryptography"]},
    {"number": 10, "title_en": "Artificial Intelligence & Soft Computing", "title_hi": "कृत्रिम बुद्धिमत्ता एवं सॉफ्ट कम्प्यूटिंग", "title_sa": "कृत्रिम-बुद्धिमत्ता मृदु-सङ्गणनञ्च", "subtopics": ["Search, A* & Alpha-Beta", "Logic, Bayes & CSPs", "Fuzzy Logic & Genetic Algorithms", "Neural Networks, CNN & ML/RL"]},
]

TARGETS = {i: 500 for i in range(1, 11)}
assert sum(TARGETS.values()) == 5000

REF = {
    1: "Rosen — Discrete Mathematics and Its Applications",
    2: "Morris Mano / Hennessy & Patterson — Computer Architecture",
    3: "Sebesta / Hearn & Baker — Computer Graphics",
    4: "Silberschatz, Korth & Sudarshan — Database System Concepts",
    5: "Silberschatz, Galvin & Gagne — Operating System Concepts",
    6: "Pressman / Sommerville — Software Engineering",
    7: "Cormen, Leiserson, Rivest & Stein (CLRS) — Introduction to Algorithms",
    8: "Sipser — Theory of Computation / Aho, Lam, Sethi & Ullman (Dragon Book)",
    9: "Tanenbaum / Kurose & Ross — Computer Networking",
    10: "Russell & Norvig — Artificial Intelligence: A Modern Approach",
}


def fmt(x: float, dec: int = 3) -> str:
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.{dec}f}".rstrip("0").rstrip(".")


def build_unit1(b: BankBuilder):
    U = 1
    T = UNITS[U - 1]["title_en"]
    # Generator 1: Planar graph Euler formula V - E + F = 2, max edges 3V - 6
    for v in range(4, 24):
        for extra in range(0, min(v - 2, 12)):
            e = v - 1 + extra
            if e > 3 * v - 6: continue
            f = e - v + 2
            b.add_q(
                U, T, "Graph Theory & Trees", "Paper 2", 2, "numerical_mcq",
                f"A connected simple planar graph has $V = {v}$ vertices and $E = {e}$ edges. Using Euler's formula, how many regions (faces, including the outer infinite face) $F$ does it partition the plane into?",
                f"${f}$",
                [f"${f-1}$", f"${f+1}$", f"${v + e - 2}$"],
                f"By Euler's formula $V - E + F = 2 \\implies F = E - V + 2 = {e} - {v} + 2 = {f}$.",
                "V minus E plus F equals 2 (outer face counts as 1!).",
                "Forgetting to count the unbounded outer face (subtracting 1).",
                "$V - E + F = 2$", REF[U], "Ch. 10", ["graph-theory", "euler"],
            )

    # Generator 2: Complete graph K_n edges & Cayley labeled trees n^(n-2)
    for n in range(3, 25):
        edges = n * (n - 1) // 2
        b.add_q(
            U, T, "Graph Theory & Trees", "Paper 2", 1, "numerical_mcq",
            f"How many edges exist in the complete undirected simple graph $K_{{{n}}}$?",
            f"${edges}$",
            [f"${n*(n-1)}$", f"${n*n}$", f"${edges + n}$"],
            f"$|E(K_n)| = \\binom{{{n}}}{{2}} = \\frac{{{n}({n}-1)}}{{2}} = {edges}$.",
            "Handshake: sum of degrees $= 2E = n(n-1) \\implies E = n(n-1)/2$.",
            "Forgetting to divide by $2$ gives directed complete edges.",
            "$|E(K_n)|=n(n-1)/2$", REF[U], "Ch. 10", ["graph-theory", "complete"],
        )
    for n in range(3, 10):
        trees = n ** (n - 2)
        b.add_q(
            U, T, "Graph Theory & Trees", "Paper 2", 3, "numerical_mcq",
            f"By Cayley's formula, how many distinct labeled spanning trees exist in the complete graph $K_{{{n}}}$?",
            f"${trees:,}$",
            [f"${n**(n-1):,}$", f"${math.factorial(n):,}$", f"${max(1, n**(n-3)):,}$"],
            f"Cayley's formula gives $n^{{n-2}} = {n}^{{{n-2}}} = {trees:,}$ labeled spanning trees.",
            "Cayley power is $n - 2$ (for $K_3$: $3^1=3$; for $K_4$: $4^2=16$!).",
            "Using $n^{n-1}$ or $n!$ instead of $n^{n-2}$.",
            "$T(K_n) = n^{n-2}$", REF[U], "Ch. 11", ["cayley", "spanning-tree"],
        )

    # Generator 3: Pigeonhole Principle ceil(n / k)
    for k in range(3, 16):
        for m in range(2, 18):
            min_n = k * (m - 1) + 1
            b.add_q(
                U, T, "Combinatorics & Recurrences", "Paper 2", 2, "numerical_mcq",
                f"To guarantee by the generalized Pigeonhole Principle that at least ${m}$ items share the same bin among ${k}$ bins, what is the minimum number of items required?",
                f"${min_n}$",
                [f"${k*m}$", f"${k*(m-1)}$", f"${min_n + 1}$"],
                f"Worst case places ${m-1}$ items in every bin ($k(m-1)={k*(m-1)}$). One more guarantees $\\ge {m}$ in some bin: ${k*(m-1)} + 1 = {min_n}$.",
                "Worst-case balance: $k(m-1) + 1$!",
                "Answering $k \\cdot m$ instead of $k(m-1) + 1$.",
                "$n = k(m-1)+1$", REF[U], "Ch. 6", ["pigeonhole", "combinatorics"],
            )

    # Generator 4: Reflexive/Symmetric relations count on n elements
    for n in range(2, 9):
        ref_c = 2 ** (n * (n - 1))
        sym_c = 2 ** (n * (n + 1) // 2)
        b.add_q(
            U, T, "Logic, Sets & Relations", "Paper 2", 3, "mcq",
            f"On a finite set of $n = {n}$ elements, how many **reflexive** binary relations and **symmetric** binary relations exist respectively (as powers of 2)?",
            f"$2^{{{n*(n-1)}}}$ and $2^{{{n*(n+1)//2}}}$",
            [f"$2^{{{n*n}}}$ and $2^{{{n*(n-1)}}}$", f"$2^{{{n*(n+1)//2}}}$ and $2^{{{n*(n-1)}}}$", f"$2^{{{n}}}$ and $2^{{{n*(n-1)//2}}}$"],
            f"Reflexive fixes all ${n}$ diagonal entries to $1$, leaving $n^2-n={n*(n-1)}$ free bits. Symmetric pairs off-diagonals, leaving $n(n+1)/2={n*(n+1)//2}$ free bits.",
            "Diagonal locked for Reflexive ($n^2-n$); Upper+Diag free for Symmetric ($n(n+1)/2$).",
            "Don't forget diagonal bits are free in symmetric relations!",
            "$2^{n^2-n}$ & $2^{n(n+1)/2}$", REF[U], "Ch. 9", ["relations", "counting"],
        )

    # Generator 5: Number of Boolean functions on k variables = 2^(2^k) and minterms
    for v_cnt in range(2, 16):
        b.add_q(
            U, T, "Boolean Algebra & LPP/PERT", "Paper 2", 1, "mcq",
            f"How many distinct minterms exist in the canonical Sum-of-Products (SOP) form for a Boolean function of ${v_cnt}$ variables?",
            f"${2**v_cnt:,}$",
            [f"${v_cnt*2}$", f"${2**(v_cnt-1):,}$", f"${v_cnt*v_cnt}$"],
            f"Each variable appears either complemented or uncomplemented, giving $2^{{{v_cnt}}} = {2**v_cnt:,}$ truth-table rows (minterms).",
            "Minterms = $2^n$; total Boolean functions = $2^{2^n}$.",
            "Confusing minterm count ($2^n$) with total function count ($2^{2^n}$).",
            "Minterms $= 2^n$", REF[U], "Ch. 12", ["boolean", "minterms"],
        )

    # Generator 6: Inclusion-Exclusion |A U B| = |A| + |B| - |A ∩ B|
    for a in range(20, 90, 10):
        for b_sz in range(15, 75, 10):
            for ov in (5, 10, 15):
                if ov >= min(a, b_sz): continue
                uni = a + b_sz - ov
                b.add_q(
                    U, T, "Logic, Sets & Relations", "Paper 2", 1, "numerical_mcq",
                    f"If $|A| = {a}$, $|B| = {b_sz}$, and $|A \\cap B| = {ov}$, compute $|A \\cup B|$:",
                    f"${uni}$",
                    [f"${a + b_sz}$", f"${a + b_sz + ov}$", f"${uni - ov}$"],
                    f"By inclusion-exclusion, $|A \\cup B| = |A| + |B| - |A \\cap B| = {a} + {b_sz} - {ov} = {uni}$.",
                    "Subtract overlap once so intersection isn't double-counted.",
                    "Adding $|A \\cap B|$ instead of subtracting.",
                    "$|A\\cup B|=|A|+|B|-|A\\cap B|$", REF[U], "Ch. 8", ["sets", "inclusion-exclusion"],
                )
    assert b.unit_count(U) >= TARGETS[U], f"Unit 1 got {b.unit_count(U)}"


def build_unit2(b: BankBuilder):
    U = 2
    T = UNITS[U - 1]["title_en"]
    # Generator 1: Cache EMAT = hit * tc + (1 - hit) * (tc + tm) or tc + (1-hit)*tm
    for h_pct in (80, 85, 90, 92, 95, 96, 98, 99):
        for tc in (1, 2, 4, 5, 10):
            for tm in (40, 50, 60, 80, 100, 120, 200):
                h = h_pct / 100.0
                emat = tc + (1 - h) * tm
                b.add_q(
                    U, T, "Cache Mapping & EMAT", "Paper 2", 2, "numerical_mcq",
                    f"A CPU cache has hit ratio $h = {h_pct}\\%$, cache access time $t_c = {tc}\\,\\text{{ns}}$, and main-memory miss penalty $t_m = {tm}\\,\\text{{ns}}$ (simultaneous/hierarchical look-up: $t_c + (1-h)t_m$). What is the Effective Memory Access Time (EMAT)?",
                    f"${fmt(emat, 2)}\\,\\text{{ns}}$",
                    [f"${fmt(h*tc + (1-h)*tm, 2)}\\,\\text{{ns}}$", f"${fmt(tc + h*tm, 2)}\\,\\text{{ns}}$", f"${fmt(emat*2, 2)}\\,\\text{{ns}}$"],
                    f"$\\text{{EMAT}} = t_c + (1-h)t_m = {tc} + ({fmt(1-h, 2)})({tm}) = {fmt(emat, 2)}\\,\\text{{ns}}$.",
                    "Miss penalty always adds on top of checking the cache first: $t_c + (1-h)t_m$!",
                    "Using miss rate $h$ instead of $1-h$, or ignoring $t_c$ on misses.",
                    "$\\text{EMAT} = t_c + (1-h)t_m$", REF[U], "Ch. 5", ["cache", "emat"],
                )

    # Generator 2: Pipeline speedup S = k * n / (k + n - 1)
    for k in (3, 4, 5, 6, 8):
        for n in (10, 20, 50, 100, 200, 500):
            sp = (k * n) / (k + n - 1)
            b.add_q(
                U, T, "Pipelining & Speedup", "Paper 2", 2, "numerical_mcq",
                f"An ideal $k = {k}$-stage uniform pipeline executes $n = {n}$ independent instructions (no stalls). Calculate the speedup $S$ over an unpipelined processor of identical stage sum:",
                f"${fmt(sp, 3)}\\times$",
                [f"${k}\\times$", f"${fmt((k*n)/(k+n), 3)}\\times$", f"${fmt(sp/2, 3)}\\times$"],
                f"Total cycles $= k + (n - 1) = {k + n - 1}$ vs non-pipelined $kn = {k*n}$. Speedup $= {k*n}/{k+n-1} = {fmt(sp, 3)}\\times$.",
                "Ideal asymptotic speedup approaches $k$ as $n \\to \\infty$.",
                "Forgetting the $-1$ in fill-drain cycles $k + n - 1$.",
                "$S = \\frac{kn}{k+n-1}$", REF[U], "Ch. 4", ["pipeline", "speedup"],
            )

    # Generator 3: Direct-mapped / K-way set-associative TAG bit split
    for addr_bits in (16, 20, 24, 32, 36):
        for cache_kb in (4, 8, 16, 32, 64):
            for blk_b in (16, 32, 64):
                for assoc in (1, 2, 4, 8):
                    cache_bytes = cache_kb * 1024
                    sets = cache_bytes // (blk_b * assoc)
                    if sets < 2: continue
                    off = int(round(math.log2(blk_b)))
                    idx = int(round(math.log2(sets)))
                    tag = addr_bits - idx - off
                    if tag <= 0: continue
                    lbl = "direct-mapped" if assoc == 1 else f"{assoc}-way set-associative"
                    b.add_q(
                        U, T, "Cache Mapping & EMAT", "Paper 2", 3, "mcq",
                        f"A byte-addressable CPU uses ${addr_bits}$-bit addresses with a ${cache_kb}\\,\\text{{KB}}$ {lbl} cache and ${blk_b}$-byte blocks. Find the (Tag, Index, Offset) bit split:",
                        f"$({tag}, {idx}, {off})$",
                        [f"$({tag+1}, {idx-1}, {off})$", f"$({tag-1 if tag>1 else tag+2}, {idx+1}, {off})$", f"$({tag}, {off}, {idx})$"],
                        f"Offset $= \\log_2({blk_b}) = {off}$ bits. Sets $= ({cache_kb}\\times1024)/({blk_b}\\times{assoc}) = {sets} \\implies$ Index $= {idx}$ bits. Tag $= {addr_bits} - {idx} - {off} = {tag}$ bits.",
                        "Always compute Offset first → Sets (divide by ways!) → Tag last!",
                        "Forgetting to divide number of lines by associativity $k$.",
                        "Tag = Addr - Set - Offset", REF[U], "Ch. 5", ["cache", "address-bits"],
                    )

    # Generator 4: 2's complement signed range
    for bits in range(4, 33):
        lo = -(2 ** (bits - 1))
        hi = (2 ** (bits - 1)) - 1
        b.add_q(
            U, T, "Digital Logic & IEEE-754", "Paper 2", 1, "mcq",
            f"What is the exact signed integer range representable in ${bits}$-bit **2's complement** binary arithmetic?",
            f"$[{lo:,},\\; {hi:,}]$",
            [f"$[{-hi:,},\\; {hi:,}]$", f"$[{lo:,},\\; {-lo:,}]$", f"$[0,\\; {2**bits - 1:,}]$"],
            f"2's complement eliminates duplicate $-0$, giving $[-2^{{{bits-1}}},\\; 2^{{{bits-1}}}-1] = [{lo:,},\\; {hi:,}]$.",
            "Negative side reaches ONE step further than positive side!",
            "Symmetric range belongs to 1's complement / sign-magnitude.",
            "$[-2^{n-1}, 2^{n-1}-1]$", REF[U], "Ch. 3", ["twos-complement", "binary"],
        )
    assert b.unit_count(U) >= TARGETS[U], f"Unit 2 got {b.unit_count(U)}"


def build_unit3(b: BankBuilder):
    U = 3
    T = UNITS[U - 1]["title_en"]
    # Generator 1: 2D affine transformations (translation, scaling, rotation by 90/180/270)
    for x in range(-6, 9, 2):
        for y in range(-6, 9, 2):
            for tx in (2, 4, -3):
                for ty in (1, 5, -2):
                    # Translate then rotate 90° CCW: (x+tx, y+ty) -> (-(y+ty), x+tx)
                    xp, yp = x + tx, y + ty
                    xr, yr = -yp, xp
                    b.add_q(
                        U, T, "2D/3D Transformations & Clipping", "Paper 2", 2, "mcq",
                        f"Point $P({x}, {y})$ undergoes translation $T({tx}, {ty})$ followed by a $90^\\circ$ counter-clockwise rotation about the origin. What are the final coordinates?",
                        f"$({xr}, {yr})$",
                        [f"$({yp}, {-xp})$", f"$({-xr}, {-yr})$", f"$({x - ty}, {y + tx})$"],
                        f"After translation: $({xp}, {yp})$. Rotating $90^\\circ$ CCW maps $(u, v) \\mapsto (-v, u) = ({xr}, {yr})$.",
                        "90° CCW swaps axes and negates new x: $(x, y) \\to (-y, x)$.",
                        "Reversing transformation order changes the result (matrix multiplication is non-commutative!).",
                        "$R_{90^\\circ}(x,y)=(-y,x)$", REF[U], "Ch. 5", ["graphics", "transform"],
                    )
            for sx in (2, 3):
                for sy in (2, 4):
                    b.add_q(
                        U, T, "2D/3D Transformations & Clipping", "Paper 2", 2, "mcq",
                        f"Scaling point $P({x}, {y})$ by $(s_x={sx}, s_y={sy})$ followed by reflection across the $x$-axis produces:",
                        f"$({x*sx}, {-y*sy})$",
                        [f"$({-x*sx}, {y*sy})$", f"$({x*sy}, {-y*sx})$", f"$({x*sx}, {y*sy})$"],
                        f"Scaling yields $({x*sx}, {y*sy})$; reflection across the $x$-axis negates $y$, giving $({x*sx}, {-y*sy})$.",
                        "Reflect across X-axis → flip Y sign!",
                        "Flipping the X sign instead of the Y sign.",
                        "Reflect X: $(x,y)\\to(x,-y)$", REF[U], "Ch. 5", ["graphics", "scaling"],
                    )

    # Curated PL / OOP / Graphics concepts
    pl_items = [
        ("Dynamic Dispatch (Virtual Function)", "Resolved at runtime via vtable/vptr based on actual object type", "Polymorphism in C++/Java"),
        ("Static Scoping (Lexical)", "Variable binding determined by textual block nesting at compile time", "Used in C, Java, Python"),
        ("Dynamic Scoping", "Variable binding follows the runtime call stack of active invocations", "Classic Lisp / Bash"),
        ("Call-by-Reference", "Passes the l-value (address) so callee mutates caller's variable directly", "Aliasing side effects"),
        ("Call-by-Value-Result", "Copies value in at entry and copies modified value back on return", "Differs from reference under aliasing"),
        ("Cohen-Sutherland Clipping", "Uses 4-bit region outcodes (TBRL) for fast trivial accept/reject", "Bitwise AND != 0 ⇒ trivial reject"),
        ("Bresenham Line Algorithm", "Pure integer incremental decision parameter — zero floating-point arithmetic", "Faster than DDA"),
        ("Z-Buffer Algorithm", "Stores depth per pixel in image space; handles arbitrary intersecting polygons", "O(1) per fragment lookup"),
        ("Painter's Algorithm", "Sorts polygons back-to-front by depth; fails on cyclic overlapping polygons", "Object-space sorting"),
        ("Bézier Curve", "Always interpolates first & last control points and lies inside their convex hull", "Bernstein polynomials"),
    ]
    for i, (nm, fn, note) in enumerate(pl_items):
        b.add_q(U, T, "C/C++, OOP & JVM", "Paper 2", 2, "mcq", f"Which statement accurately describes **{nm}**?", fn, [pl_items[(i+1)%len(pl_items)][1], pl_items[(i+3)%len(pl_items)][1], pl_items[(i+5)%len(pl_items)][1]], f"**{nm}**: {fn} ({note}).", f"{nm.split()[0]} → {fn[:32]}.", "Check TBRL outcode bitwise rules in Cohen-Sutherland.", note, REF[U], "Ch. 3–8", ["pl", "graphics"])

    # Generator 2: Positive distinct 2D affine translate/rotate/scale/shear (guarantees unique stems + distractors)
    for x in range(1, 14):
        for y in range(2, 16):
            if x == y: continue
            tx, ty = (x % 4) + 1, (y % 3) + 2
            xp, yp = x + tx, y + ty
            xr, yr = -yp, xp
            b.add_q(
                U, T, "2D/3D Transformations & Clipping", "Paper 2", 2, "mcq",
                f"Apply translation by $({tx}, {ty})$ then $90^\\circ$ clockwise rotation to point $Q({x}, {y})$:",
                f"$({yp}, {-xp})$",
                [f"$({xr}, {yr})$", f"$({xp}, {yp})$", f"$({-xp}, {-yp})$"],
                f"Translation gives $({xp}, {yp})$. Rotating $90^\\circ$ CW maps $(u,v) \\mapsto (v, -u) = ({yp}, {-xp})$.",
                "90° CW: $(x, y) \\to (y, -x)$; 90° CCW: $(x, y) \\to (-y, x)$.",
                "Mixing up clockwise vs counter-clockwise rotation sign.",
                "$R_{-90^\\circ}(x,y)=(y,-x)$", REF[U], "Ch. 5", ["graphics", "rotation"],
            )
            shx = (x % 3) + 1
            b.add_q(
                U, T, "2D/3D Transformations & Clipping", "Paper 2", 2, "mcq",
                f"An x-direction shear with factor $sh_x = {shx}$ maps point $P({x}, {y})$ to:",
                f"$({x + shx * y}, {y})$",
                [f"$({x}, {y + shx * x})$", f"$({x * shx}, {y})$", f"$({x + y}, {y + shx})$"],
                f"Horizontal shear preserves $y$ and sets $x' = x + sh_x \\cdot y = {x} + {shx}\\cdot{y} = {x + shx*y}$.",
                "X-shear leaves Y untouched: $x' = x + sh_x y$.",
                "Applying shear factor to $x$ instead of $y$.",
                "$x'=x+sh_x y$", REF[U], "Ch. 5", ["graphics", "shear"],
            )

    # Generator 3: DDA line steps max(|dx|, |dy|)
    for x1 in (0, 2, 5):
        for y1 in (1, 3, 6):
            for dx in range(4, 24, 2):
                for dy in range(3, 21, 2):
                    steps = max(dx, dy)
                    b.add_q(
                        U, T, "Rasterization, Curves & Z-Buffer", "Paper 2", 1, "numerical_mcq",
                        f"In the DDA line-drawing algorithm from $({x1},{y1})$ to $({x1+dx},{y1+dy})$, how many sampling steps are executed?",
                        f"${steps}$",
                        [f"${min(dx, dy)}$", f"${dx + dy}$", f"${steps + 2}$"],
                        f"DDA uses `steps = max(|Δx|, |Δy|) = max({dx}, {dy}) = {steps}`.",
                        "DDA steps along the dominant axis so pixels never gap!",
                        "Adding $|\\Delta x| + |\\Delta y|$ instead of taking `max`.",
                        "steps = max(|Δx|,|Δy|)", REF[U], "Ch. 3", ["dda", "graphics"],
                    )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 3 got {b.unit_count(U)}"


def build_unit4(b: BankBuilder):
    U = 4
    T = UNITS[U - 1]["title_en"]
    # Generator 1: B+ tree node order (max keys / pointers)
    for blk_b in (512, 1024, 2048, 4096, 8192):
        for key_b in (8, 12, 16, 20, 32):
            for ptr_b in (4, 6, 8):
                # p * ptr_b + (p - 1) * key_b <= blk_b
                p = (blk_b + key_b) // (ptr_b + key_b)
                if p < 3: continue
                assert p * ptr_b + (p - 1) * key_b <= blk_b
                assert (p + 1) * ptr_b + p * key_b > blk_b
                b.add_q(
                    U, T, "B/B+ Trees & Hashing", "Paper 2", 3, "numerical_mcq",
                    f"A $B^+$-tree internal node fits in a ${blk_b}$-byte disk block with key size $K = {key_b}$ bytes and block pointer size $P = {ptr_b}$ bytes. Find the maximum node order $p$ (max block pointers):",
                    f"${p}$",
                    [f"${p + 1}$", f"${p - 1}$", f"${blk_b // (key_b + ptr_b)}$"],
                    f"Solve $pP + (p-1)K \\le B \\implies p({ptr_b}+{key_b}) \\le {blk_b + key_b} \\implies p = \\lfloor {blk_b+key_b}/{ptr_b+key_b} \\rfloor = {p}$.",
                    "Internal node holds $p$ pointers and $(p-1)$ keys → add $K$ before dividing!",
                    "Using $p(P+K) \\le B$ forgets the single fewer key.",
                    "$pP+(p-1)K \\le B$", REF[U], "Ch. 14", ["b-plus-tree", "indexing"],
                )

    # Curated DBMS concepts + pairwise contrasts
    dbms_items = [
        ("1NF", "Atomic indivisible attribute values (no repeating groups/nested sets)", "Foundation of relational model"),
        ("2NF", "1NF + no partial functional dependency on a proper subset of any candidate key", "Applies to composite keys"),
        ("3NF", "2NF + for every FD $X\\to Y$, $X$ is superkey OR $Y$ is prime attribute", "Always lossless + dep-preserving"),
        ("BCNF", "For every non-trivial FD $X\\to Y$, $X$ MUST be a superkey", "Lossless always; may lose dep-preservation"),
        ("4NF", "No non-trivial multi-valued dependency $X \\twoheadrightarrow Y$ unless $X$ is superkey", "Eliminates MVD redundancy"),
        ("Strict 2PL", "Holds ALL exclusive (X) locks until commit/abort", "Prevents cascading rollbacks"),
        ("Conflict Serializability", "Precedence (serialization) graph has NO directed cycles", "Test via topological sort"),
        ("View Serializability", "NP-complete check for identical reads-from & final writes", "Superset of conflict serializability"),
        ("Thomas Write Rule", "Ignores obsolete write ($TS(T) < W\\text{-TS}(Q)$) instead of aborting", "Allows view-serializable schedules"),
        ("ARIES Recovery", "Analysis → Redo (repeating history) → Undo", "Write-Ahead Logging (WAL)"),
    ]
    for i, (nm, fn, note) in enumerate(dbms_items):
        b.add_q(U, T, "Normalization & Functional Dependencies", "Paper 2", 2, "mcq", f"Which condition uniquely defines **{nm}** in relational database systems?", fn, [dbms_items[(i+1)%len(dbms_items)][1], dbms_items[(i+3)%len(dbms_items)][1], dbms_items[(i+5)%len(dbms_items)][1]], f"**{nm}**: {fn}. ({note}).", f"3NF preserves deps; BCNF sacrifices deps sometimes; Strict 2PL avoids cascades!", "Every 2-attribute relation is ALWAYS in BCNF.", note, REF[U], "Ch. 7–19", ["dbms", "normal-forms"])
        for j in range(len(dbms_items)):
            if i == j: continue
            n2, f2, nt2 = dbms_items[j]
            b.add_q(U, T, "Transactions, 2PL, Recovery & Mining", "Paper 2", 3, "mcq", f"Compare **{nm}** and **{n2}** accurately:", f"{nm}: {note} | {n2}: {nt2}", [f"{nm}: {nt2} | {n2}: {note}", f"{nm}: Same guarantee | {n2}: Same guarantee", f"{nm}: {note} | {n2}: Never achievable"], f"**{nm}**: {note}. **{n2}**: {nt2}.", f"Key check: {nm}→{note[:20]}.", "Check dependency preservation vs strictness.", f"{nm} / {n2}", REF[U], "DBMS Core", ["dbms", "comparison"])

    # Generator 2: Functional dependency / SQL / Hash load factor
    for n_recs in (100, 250, 500, 1000, 2000):
        for bkts in (10, 20, 25, 40, 50, 80, 100, 200):
            for rec_per_bkt in (5, 10, 20):
                lf = n_recs / (bkts * rec_per_bkt)
                if lf > 1.2 or lf < 0.05: continue
                b.add_q(
                    U, T, "B/B+ Trees & Hashing", "Paper 2", 2, "numerical_mcq",
                    f"A static hash file holds ${n_recs}$ records across ${bkts}$ buckets, each with capacity ${rec_per_bkt}$ records. What is its load factor $\\alpha$?",
                    f"${fmt(lf, 3)}$",
                    [f"${fmt(n_recs/bkts, 2)}$", f"${fmt(lf/2, 3)}$", f"${fmt(min(1.9, lf*2), 3)}$"],
                    f"$\\alpha = \\frac{{\\text{{total records}}}}{{\\text{{buckets}} \\times \\text{{capacity}}}} = \\frac{{{n_recs}}}{{{bkts}\\times{rec_per_bkt}}} = {fmt(lf, 3)}$.",
                    "Load factor = fraction of total slots filled.",
                    "Dividing by bucket count only instead of total slot capacity.",
                    "$\\alpha = N / (B \\cdot f_r)$", REF[U], "Ch. 14", ["hashing", "load-factor"],
                )

    # Generator 3: Unspanned blocking factor floor(B / R) & blocks needed ceil(N / bfr)
    for blk in (1024, 2048, 4096, 8192):
        for rec in (64, 80, 100, 128, 160, 200, 256, 320):
            bfr = blk // rec
            if bfr < 2: continue
            for n_rec in (500, 1000, 5000, 10000, 25000):
                blks_need = (n_rec + bfr - 1) // bfr
                b.add_q(
                    U, T, "B/B+ Trees & Hashing", "Paper 2", 2, "numerical_mcq",
                    f"An unspanned database file has block size $B = {blk}$ bytes, record size $R = {rec}$ bytes, and $N = {n_rec:,}$ records. How many disk blocks are required?",
                    f"${blks_need:,}$",
                    [f"${(n_rec * rec + blk - 1) // blk:,}$" if (n_rec*rec+blk-1)//blk != blks_need else f"${blks_need + 5:,}$", f"${blks_need + 1:,}$", f"${max(1, blks_need // 2):,}$"],
                    f"Blocking factor `bfr = floor({blk}/{rec}) = {bfr}` records/block. Blocks needed `= ceil({n_rec:,}/{bfr}) = {blks_need:,}`.",
                    "Unspanned takes `floor(B/R)` first, then `ceil(N/bfr)`!",
                    "Dividing total bytes `N×R` by `B` gives spanned storage, NOT unspanned.",
                    "`bfr=⌊B/R⌋, blks=⌈N/bfr⌉`", REF[U], "Ch. 13", ["dbms", "blocks"],
                )


    # Generator 4: Superkey count for relation of n attributes with single candidate key of size k -> 2^(n-k)
    for n_attr in range(4, 15):
        for ck_sz in range(1, min(n_attr, 6)):
            sk_cnt = 2 ** (n_attr - ck_sz)
            b.add_q(
                U, T, "Normalization & Functional Dependencies", "Paper 2", 2, "numerical_mcq",
                f"A relation $R$ has $n = {n_attr}$ attributes and exactly **one** candidate key of size $k = {ck_sz}$. How many distinct **superkeys** exist for $R$?",
                f"${sk_cnt:,}$",
                [f"${2**n_attr:,}$", f"${sk_cnt - 1:,}$", f"${2**(n_attr - ck_sz - 1) if n_attr-ck_sz>1 else 1:,}$"],
                f"Every superkey must include all ${ck_sz}$ attributes of the candidate key; each of the remaining ${n_attr - ck_sz}$ attributes is independently in or out: $2^{{{n_attr}-{ck_sz}}} = {sk_cnt:,}$.",
                "Fix the candidate key bits; toggle remaining $(n-k)$ bits freely → $2^{n-k}$!",
                "Never count the empty set or omit the candidate key itself.",
                "$\\text{SK}=2^{n-k}$", REF[U], "Ch. 7", ["superkey", "dbms"],
            )

    # Generator 5: B+ tree leaf node capacity (data pointers)
    for blk_b in (512, 1024, 2048, 4096, 8192):
        for key_b in (8, 12, 16, 24):
            for rec_ptr in (6, 8, 10, 12):
                blk_ptr = 8
                # p_leaf * (key_b + rec_ptr) + blk_ptr <= blk_b
                p_leaf = (blk_b - blk_ptr) // (key_b + rec_ptr)
                if p_leaf < 2: continue
                assert p_leaf * (key_b + rec_ptr) + blk_ptr <= blk_b
                b.add_q(
                    U, T, "B/B+ Trees & Hashing", "Paper 2", 3, "numerical_mcq",
                    f"In a $B^+$-tree leaf node (block ${blk_b}$ B, key ${key_b}$ B, record pointer ${rec_ptr}$ B, next-leaf pointer $8$ B), what is the maximum number of `(key, record_ptr)` entries $p_{{\\text{{leaf}}}}$?",
                    f"${p_leaf}$",
                    [f"${p_leaf + 1}$", f"${max(1, p_leaf - 1)}$", f"${blk_b // (key_b + rec_ptr)}$"],
                    f"Reserve $8$ bytes for the sibling leaf pointer: $p_{{\\text{{leaf}}}}({key_b}+{rec_ptr}) + 8 \\le {blk_b} \\implies p_{{\\text{{leaf}}}} = \\lfloor {blk_b-8}/{key_b+rec_ptr} \\rfloor = {p_leaf}$.",
                    "Subtract the single next-leaf pointer BEFORE dividing by `(key + rec_ptr)`!",
                    "Forgetting the sibling leaf link pointer at the end of the block.",
                    "$p_l(K+P_r)+P_b \\le B$", REF[U], "Ch. 14", ["b-plus-tree", "leaf"],
                )

    # Generator 6: Relational Join max/min output tuples (foreign key join, cross product)
    for r1 in (10, 20, 40, 50, 80, 100):
        for r2 in (5, 15, 25, 30, 60):
            if r1 <= r2: continue
            prod = r1 * r2
            b.add_q(
                U, T, "Relational Algebra & SQL", "Paper 2", 2, "numerical_mcq",
                f"Relations $R$ (${r1}$ tuples) and $S$ (${r2}$ tuples) undergo a **Cartesian product** $R \\times S$ vs a **foreign-key natural join** $R \\bowtie S$ (where $R$ references non-null PK of $S$). What are the exact tuple counts?",
                f"Cross: ${prod:,}$ | FK Join: ${r1}$",
                [f"Cross: ${r1 + r2}$ | FK Join: ${r2}$", f"Cross: ${prod:,}$ | FK Join: ${r2}$", f"Cross: ${prod:,}$ | FK Join: ${prod:,}$"],
                f"Cross product pairs every tuple: ${r1}\\times{r2}={prod:,}$. A non-null foreign key matches **exactly one** PK row in $S$ per row of $R$, yielding ${r1}$ rows.",
                "Cross multiplies; non-null FK equijoin keeps the referencing table's row count!",
                "Assuming FK join outputs the referenced parent table count $|S|$.",
                "$|R\\times S|=|R||S|$", REF[U], "Ch. 6", ["sql", "joins"],
            )


    # Generator 7: RAID 0 / RAID 1 / RAID 5 / RAID 6 usable array capacity
    for n_disks in range(4, 15):
        for size_tb in (1, 2, 4, 8, 10, 12, 16):
            for level in ("RAID 0", "RAID 1", "RAID 5", "RAID 6"):
                if level == "RAID 0":
                    cap = n_disks * size_tb
                    formula = "N \\times S"
                elif level == "RAID 1":
                    cap = (n_disks // 2) * size_tb
                    formula = "\\lfloor N/2 \\rfloor \\times S"
                elif level == "RAID 5":
                    cap = (n_disks - 1) * size_tb
                    formula = "(N - 1) \\times S"
                else:
                    cap = (n_disks - 2) * size_tb
                    formula = "(N - 2) \\times S"
                b.add_q(
                    U, T, "Transactions, 2PL, Recovery & Mining", "Paper 2", 2, "numerical_mcq",
                    f"A storage server combines ${n_disks}$ identical ${size_tb}\\,\\text{{TB}}$ drives in a **{level}** array. What is the total usable storage capacity?",
                    f"${cap}\\,\\text{{TB}}$",
                    [f"${(n_disks - (0 if level!='RAID 0' else 1)) * size_tb}\\,\\text{{TB}}$", f"${max(size_tb, cap - size_tb)}\\,\\text{{TB}}$", f"${cap + 2 * size_tb}\\,\\text{{TB}}$"],
                    f"For {level}, usable capacity is ${formula} = {cap}\\,\\text{{TB}}$ (redundancy absorbs the remaining drives).",
                    "RAID 0: N · RAID 1: N/2 · RAID 5: N-1 · RAID 6: N-2!",
                    "RAID 5 tolerates 1 drive failure; RAID 6 tolerates 2 drive failures.",
                    f"${formula}$", REF[U], "Ch. 12", ["raid", "storage"],
                )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 4 got {b.unit_count(U)}"


def build_unit5(b: BankBuilder):
    U = 5
    T = UNITS[U - 1]["title_en"]
    # Generator 1: Exact FCFS vs SJF average waiting time for 4 jobs
    for p1 in (2, 4, 6, 8, 10):
        for p2 in (3, 5, 7, 9):
            for p3 in (1, 4, 6):
                for p4 in (2, 5, 8):
                    bursts = [p1, p2, p3, p4]
                    # Arrival all at t=0
                    w_fcfs, t_cur = 0, 0
                    for br in bursts:
                        w_fcfs += t_cur
                        t_cur += br
                    avg_fcfs = w_fcfs / 4.0
                    w_sjf, t_cur = 0, 0
                    for br in sorted(bursts):
                        w_sjf += t_cur
                        t_cur += br
                    avg_sjf = w_sjf / 4.0
                    assert avg_sjf <= avg_fcfs + 1e-9
                    b.add_q(
                        U, T, "CPU Scheduling", "Paper 2", 2, "numerical_mcq",
                        f"Four processes arrive simultaneously at $t=0$ with CPU burst times `[{p1}, {p2}, {p3}, {p4}]` ms. What is the **average waiting time** under non-preemptive **SJF** scheduling?",
                        f"${fmt(avg_sjf, 2)}\\,\\text{{ms}}$",
                        [f"${fmt(avg_fcfs, 2)}\\,\\text{{ms}}$" if abs(avg_fcfs - avg_sjf) > 1e-6 else f"${fmt(avg_sjf + 1.25, 2)}\\,\\text{{ms}}$", f"${fmt(avg_sjf + 2, 2)}\\,\\text{{ms}}$", f"${fmt(sum(bursts)/4, 2)}\\,\\text{{ms}}$"],
                        f"Sorting bursts gives `{sorted(bursts)}`. Waiting times are `[0, {sorted(bursts)[0]}, {sum(sorted(bursts)[:2])}, {sum(sorted(bursts)[:3])}]`, averaging ${w_sjf}/4 = {fmt(avg_sjf, 2)}\\,\\text{{ms}}$.",
                        "SJF provably minimizes average waiting time for simultaneous arrivals!",
                        "Do not confuse average waiting time with average turnaround time ($+ \\bar{B}$).",
                        "$W_{\\text{avg}} = \\frac{1}{n}\\sum W_i$", REF[U], "Ch. 5", ["scheduling", "sjf"],
                    )

    # Generator 2: Multi-level paging / TLB effective access time
    for tl in (10, 15, 20, 25):
        for mem in (100, 120, 150, 200):
            for h_pct in (80, 90, 95, 98, 99):
                h = h_pct / 100.0
                emat = h * (tl + mem) + (1 - h) * (tl + 2 * mem)
                b.add_q(
                    U, T, "Paging & Page Replacement", "Paper 2", 2, "numerical_mcq",
                    f"A paged memory system has TLB lookup $t_{{\\text{{TLB}}}} = {tl}\\,\\text{{ns}}$, RAM access $t_m = {mem}\\,\\text{{ns}}$, and TLB hit ratio $h = {h_pct}\\%$. Compute EMAT (single-level page table):",
                    f"${fmt(emat, 2)}\\,\\text{{ns}}$",
                    [f"${fmt(h*(tl+mem)+(1-h)*(tl+mem), 2)}\\,\\text{{ns}}$", f"${fmt(h*mem+(1-h)*(2*mem), 2)}\\,\\text{{ns}}$", f"${fmt(emat+mem/2, 2)}\\,\\text{{ns}}$"],
                    f"$\\text{{EMAT}} = h(t_{{\\text{{TLB}}}}+t_m) + (1-h)(t_{{\\text{{TLB}}}}+2t_m) = {fmt(emat, 2)}\\,\\text{{ns}}$.",
                    "TLB hit = 1 RAM access; TLB miss = 2 RAM accesses (page table + data)!",
                    "Forgetting the second RAM access on a TLB miss.",
                    "$\\text{EMAT}=t_{\\text{TLB}}+(2-h)t_m$", REF[U], "Ch. 9", ["tlb", "paging"],
                )

    # Generator 3: Banker's Need matrix check & Coffman conditions
    for alloc in (1, 2, 3, 4):
        for mx in range(alloc + 1, alloc + 7):
            need = mx - alloc
            b.add_q(
                U, T, "Synchronization & Deadlocks", "Paper 2", 1, "numerical_mcq",
                f"In Banker's deadlock-avoidance algorithm, if process $P_i$ has `Max = {mx}` and currently holds `Allocation = {alloc}` of resource $R$, what is its remaining `Need`?",
                f"${need}$",
                [f"${mx + alloc}$", f"${mx}$", f"${alloc}$"],
                f"`Need[i] = Max[i] - Allocation[i] = {mx} - {alloc} = {need}`.",
                "Need = Max minus Allocated; execute processes whose Need ≤ Available!",
                "Adding Allocation to Max instead of subtracting.",
                "Need = Max - Alloc", REF[U], "Ch. 8", ["deadlock", "bankers"],
            )

    # Generator 4: Unix chmod octal to rwx permissions & multi-level page table entries
    for o in (4, 5, 6, 7):
        for g in (0, 4, 5, 6, 7):
            for oth in (0, 1, 4, 5, 6):
                def rwx(v):
                    return ("r" if v & 4 else "-") + ("w" if v & 2 else "-") + ("x" if v & 1 else "-")
                ans = rwx(o) + rwx(g) + rwx(oth)
                w1 = rwx(g) + rwx(o) + rwx(oth) if g != o else rwx(o) + rwx(oth) + rwx(g)
                w2 = rwx(o) + rwx(g) + rwx((oth ^ 1))
                w3 = rwx((o ^ 2)) + rwx(g) + rwx(oth)
                b.add_q(
                    U, T, "Disk Scheduling, Files & Unix", "Paper 2", 1, "mcq",
                    f"What symbolic permission string corresponds to the Unix command `chmod {o}{g}{oth} report.txt`?",
                    f"`{ans}`",
                    [f"`{w1}`", f"`{w2}`", f"`{w3}`"],
                    f"Each octal digit maps `r=4, w=2, x=1`: Owner `{o}`=`{rwx(o)}`, Group `{g}`=`{rwx(g)}`, Others `{oth}`=`{rwx(oth)}` → `{ans}`.",
                    "r=4, w=2, x=1 — add the active bits for Owner, Group, Others.",
                    "Never confuse digit positions (User-Group-Other).",
                    "r=4, w=2, x=1", REF[U], "Ch. 14", ["unix", "chmod"],
                )

    # Generator 5: Page table size = (2^VA / page_size) * pte_bytes
    for va in (20, 24, 28, 30, 32):
        for pg_kb in (1, 2, 4, 8, 16):
            for pte_b in (2, 4, 8):
                entries = (2 ** va) // (pg_kb * 1024)
                pt_kb = (entries * pte_b) / 1024
                if pt_kb < 1 or pt_kb > 200000: continue
                ans_s = f"${fmt(pt_kb, 1)}\\,\\text{{KB}}$" if pt_kb < 1024 else f"${fmt(pt_kb/1024, 2)}\\,\\text{{MB}}$"
                alt1 = f"${fmt(pt_kb/2, 1)}\\,\\text{{KB}}$" if pt_kb < 1024 else f"${fmt(pt_kb/2048, 2)}\\,\\text{{MB}}$"
                alt2 = f"${fmt(pt_kb*2, 1)}\\,\\text{{KB}}$" if pt_kb < 1024 else f"${fmt(pt_kb/512, 2)}\\,\\text{{MB}}$"
                alt3 = f"${fmt(pt_kb*4, 1)}\\,\\text{{KB}}$" if pt_kb < 1024 else f"${fmt(pt_kb/256, 2)}\\,\\text{{MB}}$"
                b.add_q(
                    U, T, "Paging & Page Replacement", "Paper 2", 2, "numerical_mcq",
                    f"A system has a ${va}$-bit virtual address space, ${pg_kb}\\,\\text{{KB}}$ page size, and ${pte_b}$-byte page table entries. Find the size of a single-level page table:",
                    ans_s, [alt1, alt2, alt3],
                    f"Pages $= 2^{{{va}}} / ({pg_kb}\\times 1024) = {entries:,}$. Size $= {entries:,} \\times {pte_b}$ bytes $= {ans_s.strip(chr(36))}$.",
                    "Table size = (Virtual Pages) × (PTE bytes).",
                    "Don't multiply by physical RAM size — page table scales with VIRTUAL space!",
                    "Size = (2^VA / Pg) × PTE", REF[U], "Ch. 9", ["paging", "page-table"],
                )


    # Generator 6: Disk Scheduling FCFS total head movement across queue
    for head in (40, 50, 53, 60, 75, 100):
        for q1, q2, q3, q4 in [(15, 98, 122, 183), (14, 37, 65, 124), (20, 88, 130, 175), (30, 90, 145, 190)]:
            for order in [(q1, q3, q2, q4), (q4, q1, q3, q2), (q2, q4, q1, q3), (q3, q1, q4, q2)]:
                cur = head
                fcfs_seek = 0
                for req in order:
                    fcfs_seek += abs(req - cur)
                    cur = req
                # Also compute SSTF
                rem = list(order)
                c2 = head
                sstf_seek = 0
                while rem:
                    nxt = min(rem, key=lambda x: abs(x - c2))
                    sstf_seek += abs(nxt - c2)
                    c2 = nxt
                    rem.remove(nxt)
                assert fcfs_seek > 0 and sstf_seek > 0
                b.add_q(
                    U, T, "Disk Scheduling, Files & Unix", "Paper 2", 2, "numerical_mcq",
                    f"A disk arm starts at cylinder `{head}` and services queue `{list(order)}` using **FCFS** scheduling. Calculate the total cylinder head movement:",
                    f"${fcfs_seek}$ cylinders",
                    [f"${sstf_seek}$ cylinders" if sstf_seek != fcfs_seek else f"${fcfs_seek + 12}$ cylinders", f"${fcfs_seek + 20}$ cylinders", f"${abs(max(order) - min(order))}$ cylinders"],
                    f"Summing consecutive absolute differences from `{head}` → `{list(order)}` yields total head movement $= {fcfs_seek}$ cylinders (compare SSTF $= {sstf_seek}$).",
                    "FCFS sums `|next - current|` strictly in arrival order — do NOT sort!",
                    "Mistaking SSTF or SCAN distance for FCFS distance.",
                    "$\\sum |r_i - r_{i-1}|$", REF[U], "Ch. 11", ["disk-scheduling", "fcfs"],
                )

    # Generator 7: Max processes / minimum frames / fork() total processes
    for n_forks in range(2, 12):
        total_p = 2 ** n_forks
        children = total_p - 1
        b.add_q(
            U, T, "CPU Scheduling", "Paper 2", 1, "mcq",
            f"A C program executes ${n_forks}$ consecutive `fork();` system calls unconditionally with no branching. How many **total processes** and **new child processes** are created?",
            f"Total: ${total_p:,}$ | Children: ${children:,}$",
            [f"Total: ${n_forks*2}$ | Children: ${n_forks*2 - 1}$", f"Total: ${children:,}$ | Children: ${total_p:,}$", f"Total: ${total_p*2:,}$ | Children: ${total_p:,}$"],
            f"Each `fork()` doubles active processes: $2^{{{n_forks}}} = {total_p:,}$ total processes (including the original parent), so ${total_p - 1:,}$ child processes.",
            "n sequential `fork()` calls → $2^n$ total, $2^n - 1$ children!",
            "Counting $2^n$ as children (forgetting the original parent process).",
            "$2^n$ total, $2^n-1$ children", REF[U], "Ch. 3", ["fork", "unix"],
        )

    # Generator 8: Memory allocation first-fit / page fault frame math + effective bandwidth
    for ram_gb in (4, 8, 16, 32, 64):
        for page_kb in (4, 8, 16, 64):
            frames = (ram_gb * 1024 * 1024) // page_kb
            b.add_q(
                U, T, "Paging & Page Replacement", "Paper 2", 1, "numerical_mcq",
                f"A machine has ${ram_gb}\\,\\text{{GB}}$ of physical RAM partitioned into ${page_kb}\\,\\text{{KB}}$ page frames. How many physical frames exist?",
                f"${frames:,}$",
                [f"${frames // 2:,}$", f"${frames * 2:,}$", f"${(ram_gb * 1024) // page_kb:,}$"],
                f"Convert GB to KB ($\\times 2^{{20}}$): $({ram_gb}\\times 1,048,576)/{page_kb} = {frames:,}$ frames.",
                "Binary units: $1\\,\\text{GB} = 2^{20}\\,\\text{KB} = 1,048,576\\,\\text{KB}$.",
                "Forgetting one factor of $1024$ (converting GB to MB instead of KB).",
                "Frames = RAM / PageSize", REF[U], "Ch. 9", ["paging", "frames"],
            )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 5 got {b.unit_count(U)}"


def build_unit6(b: BankBuilder):
    U = 6
    T = UNITS[U - 1]["title_en"]
    # Generator 1: Cyclomatic complexity V(G) = E - N + 2P
    for n in range(4, 24):
        for extra in range(1, 14):
            for p_comp in (1, 2, 3):
                e = n - p_comp + extra
                vg = e - n + 2 * p_comp
                assert vg == extra + p_comp
                b.add_q(
                    U, T, "Cyclomatic Complexity, FP & COCOMO", "Paper 2", 2, "numerical_mcq",
                    f"A control-flow graph has $N = {n}$ nodes, $E = {e}$ edges, and $P = {p_comp}$ connected component(s). Calculate McCabe's cyclomatic complexity $V(G)$:",
                    f"${vg}$",
                    [f"${e - n + p_comp}$", f"${vg + 1}$", f"${max(1, vg - 1)}$"],
                    f"$V(G) = E - N + 2P = {e} - {n} + 2({p_comp}) = {vg}$ linearly independent paths.",
                    "McCabe: E minus N plus 2P (= predicate nodes + 1 for P=1).",
                    "Using $+P$ instead of $+2P$ when $P \\ge 1$.",
                    "$V(G)=E-N+2P$", REF[U], "Ch. 19", ["cyclomatic", "testing"],
                )

    # Generator 2: Function Point (FP) = UFP * (0.65 + 0.01 * TDI)
    for ufp in (100, 150, 200, 250, 300, 400, 500):
        for tdi in range(10, 56, 5):
            caf = 0.65 + 0.01 * tdi
            fp = ufp * caf
            b.add_q(
                U, T, "Cyclomatic Complexity, FP & COCOMO", "Paper 2", 2, "numerical_mcq",
                f"A software project reports Unadjusted Function Points $\\text{{UFP}} = {ufp}$ and Total Degree of Influence $\\sum F_i = {tdi}$. Compute the adjusted Function Point (FP):",
                f"${fmt(fp, 2)}$",
                [f"${fmt(ufp*(0.65 - 0.01*tdi), 2)}$", f"${fmt(ufp + tdi, 2)}$", f"${fmt(ufp*0.01*tdi, 2)}$"],
                f"$\\text{{CAF}} = 0.65 + 0.01({tdi}) = {fmt(caf, 2)}$, so $\\text{{FP}} = {ufp}\\times{fmt(caf, 2)} = {fmt(fp, 2)}$.",
                "CAF ranges from $0.65$ (all 0s) to $1.35$ (all 5s across 14 factors)!",
                "Forgetting the baseline $0.65$ in CAF.",
                "$\\text{FP}=\\text{UFP}(0.65+0.01\\sum F_i)$", REF[U], "Ch. 26", ["function-point", "metrics"],
            )

    # Generator 3: Cohesion/Coupling rankings & CMMI
    cohesion = [
        ("Functional cohesion", "Best (Strongest) — all elements contribute to a single well-defined task"),
        ("Sequential cohesion", "Output of one element feeds as input to the next"),
        ("Communicational cohesion", "Elements operate on the same input/output data structure"),
        ("Procedural cohesion", "Elements follow a specific control/execution order"),
        ("Temporal cohesion", "Elements grouped only because they run at the same time (e.g. startup)"),
        ("Logical cohesion", "Elements perform logically similar tasks selected by a control flag"),
        ("Coincidental cohesion", "Worst (Weakest) — arbitrary unrelated tasks grouped together"),
    ]
    for i, (nm, desc) in enumerate(cohesion):
        b.add_q(U, T, "Cohesion, Coupling & UML", "Paper 2", 2, "mcq", f"In software design quality ranking (strongest to weakest), **{nm}** is defined as:", desc, [cohesion[(i+1)%7][1], cohesion[(i+2)%7][1], cohesion[(i+4)%7][1]], f"**{nm}** (rank {i+1}/7): {desc}.", "Good design = HIGH Cohesion + LOW Coupling! (F-S-C-P-T-L-C).", "Functional is BEST; Coincidental is WORST.", "High Cohesion, Low Coupling", REF[U], "Ch. 9", ["cohesion", "design"])
    assert b.unit_count(U) >= TARGETS[U], f"Unit 6 got {b.unit_count(U)}"


def build_unit7(b: BankBuilder):
    U = 7
    T = UNITS[U - 1]["title_en"]
    # Generator 1: Master Theorem T(n) = a T(n/b) + Theta(n^d)
    for a in (1, 2, 3, 4, 8, 9, 16):
        for b_div in (2, 3, 4):
            for d in (0, 1, 2, 3, 4):
                logba = math.log(a, b_div)
                if abs(logba - d) < 1e-9:
                    ans = f"$\\Theta(n^{{{d}}} \\log n)$" if d > 0 else "$\\Theta(\\log n)$"
                    case = "Case 2 (balanced)"
                elif logba > d:
                    exp_s = fmt(logba, 2) if abs(logba - round(logba)) > 1e-6 else str(int(round(logba)))
                    ans = f"$\\Theta(n^{{{exp_s}}})$" if exp_s != "1" else "$\\Theta(n)$"
                    case = "Case 1 (leaves dominate)"
                else:
                    ans = f"$\\Theta(n^{{{d}}})$" if d > 0 else "$\\Theta(1)$"
                    case = "Case 3 (root dominates)"
                f_term = "1" if d == 0 else ("n" if d == 1 else f"n^{{{d}}}")
                b.add_q(
                    U, T, "Asymptotics & Master Theorem", "Paper 2", 2, "mcq",
                    f"Using the Master Theorem, solve the recurrence $T(n) = {a}T(n/{b_div}) + \\Theta({f_term})$:",
                    ans,
                    [f"$\\Theta(n^{{{d+1}}})$", f"$\\Theta(n^{{{d+1}}}\\log n)$", f"$\\Theta(\\log n)$" if ans != "$\\Theta(\\log n)$" else "$\\Theta(n\\log n)$"],
                    f"Compute $\\log_{b_div}({a}) = {fmt(logba, 2)}$ and compare with $d = {d}$ → **{case}**, giving {ans}.",
                    "Compare $\\log_b a$ vs $d$: Greater wins; Tie multiplies by $\\log n$!",
                    "Never forget the $\\log n$ factor on Case 2 ties.",
                    "$c_{\\text{crit}} = \\log_b a$", REF[U], "Ch. 4", ["master-theorem", "recurrence"],
                )

    # Generator 2: Binary Heap 1-indexed parent/left/right child
    for idx in range(2, 42):
        p = idx // 2
        l = 2 * idx
        r = 2 * idx + 1
        b.add_q(
            U, T, "Trees, Heaps & Hashing", "Paper 2", 1, "mcq",
            f"In a **1-indexed** array representation of a complete binary heap, for node at index $i = {idx}$, what are its `(Parent, Left, Right)` indices?",
            f"$({p}, {l}, {r})$",
            [f"$({(idx-1)//2}, {l+1}, {r+1})$", f"$({p}, {l-1}, {r-1})$", f"$({p+1}, {l}, {r})$"],
            f"For 1-indexed heaps: `parent = floor(i/2) = {p}`, `left = 2i = {l}`, `right = 2i+1 = {r}`.",
            "1-based = (i/2, 2i, 2i+1); 0-based = ((i-1)/2, 2i+1, 2i+2)!",
            "Mixing up 0-indexed and 1-indexed formulas.",
            "1-based heap indices", REF[U], "Ch. 6", ["heap", "arrays"],
        )

    # Generator 3: Max edges/min height/nodes of binary tree + Sorting algorithm matrix
    for h in range(1, 18):
        max_n = (2 ** (h + 1)) - 1
        min_n = h + 1
        b.add_q(
            U, T, "Trees, Heaps & Hashing", "Paper 2", 1, "numerical_mcq",
            f"What is the maximum number of nodes in a binary tree of edge-height $h = {h}$ (root at height 0)?",
            f"${max_n:,}$",
            [f"${2**h:,}$", f"${(2**(h+1)):,}$", f"${min_n}$"],
            f"A perfect binary tree of edge-height $h$ contains $2^{{h+1}} - 1 = 2^{{{h+1}}} - 1 = {max_n:,}$ nodes.",
            "Always verify whether root height is 0 ($2^{h+1}-1$) or 1 ($2^h-1$)!",
            "Reporting $2^h$ (leaf count) instead of total node count.",
            "$N_{\\max} = 2^{h+1}-1$", REF[U], "Ch. 12", ["binary-tree", "height"],
        )

    # Sorting & Graph algorithm complexity table cross-questions
    algos = [
        ("Merge Sort", "$\\Theta(n\\log n)$", "$\\Theta(n\\log n)$", "Stable · $O(n)$ aux space"),
        ("Quick Sort", "$\\Theta(n\\log n)$", "$O(n^2)$", "Unstable · in-place $O(\\log n)$ stack"),
        ("Heap Sort", "$\\Theta(n\\log n)$", "$\\Theta(n\\log n)$", "Unstable · $O(1)$ aux space"),
        ("Insertion Sort", "$O(n^2)$", "$O(n^2)$", "Stable · $O(n)$ best case (nearly sorted)"),
        ("Dijkstra (Binary Heap)", "$O((V+E)\\log V)$", "$O((V+E)\\log V)$", "Non-negative edge weights ONLY"),
        ("Bellman-Ford", "$O(VE)$", "$O(VE)$", "Handles negative weights & detects negative cycles"),
        ("Floyd-Warshall", "$\\Theta(V^3)$", "$\\Theta(V^3)$", "All-pairs shortest paths (DP)"),
        ("Kruskal MST", "$O(E\\log E)$", "$O(E\\log E)$", "Greedy + Disjoint Set Union (Union-Find)"),
        ("KMP String Match", "$O(n+m)$", "$O(n+m)$", "Linear time via LPS prefix-function"),
        ("Counting Sort", "$O(n+k)$", "$O(n+k)$", "Stable non-comparison sort for bounded keys"),
    ]
    for i, (nm, avg, wrs, note) in enumerate(algos):
        for j in range(len(algos)):
            if i == j: continue
            n2, a2, w2, nt2 = algos[j]
            b.add_q(U, T, "Greedy, DP & Graph Algorithms", "Paper 2", 2, "mcq", f"Compare worst-case time complexity & property of **{nm}** vs **{n2}**:", f"{nm}: {wrs} ({note.split('·')[0].strip()}) | {n2}: {w2} ({nt2.split('·')[0].strip()})", [f"{nm}: {w2} | {n2}: {wrs}", f"{nm}: Always $O(1)$ | {n2}: {w2}", f"{nm}: $O(2^n)$ | {n2}: {w2}"], f"**{nm}**: worst {wrs}, {note}. **{n2}**: worst {w2}, {nt2}.", f"Dijkstra fails on negative edges; Bellman-Ford catches negative cycles!", "Merge Sort needs $O(n)$ space; Heap Sort is $O(1)$ but unstable.", f"{nm} / {n2}", REF[U], "CLRS Summary", ["algorithms", "complexity"])

    # Generator 4: Exact Fibonacci AVL minimum nodes N(h) = N(h-1) + N(h-2) + 1
    fib_avl = [1, 2]
    for h in range(2, 16):
        fib_avl.append(fib_avl[-1] + fib_avl[-2] + 1)
    for h in range(2, 15):
        b.add_q(
            U, T, "Trees, Heaps & Hashing", "Paper 2", 3, "numerical_mcq",
            f"What is the **minimum** number of nodes required in an AVL tree of height $h = {h}$ (root at height 0, $N(0)=1, N(1)=2$)?",
            f"${fib_avl[h]}$",
            [f"${2**h}$", f"${fib_avl[h-1] + fib_avl[h-2]}$", f"${fib_avl[h] + 1}$"],
            f"$N(h) = N(h-1) + N(h-2) + 1 = {fib_avl[h-1]} + {fib_avl[h-2]} + 1 = {fib_avl[h]}$.",
            "AVL min nodes follow Fibonacci $+1$ recurrence!",
            "Forgetting the $+1$ for the root node.",
            "$N(h)=N(h-1)+N(h-2)+1$", REF[U], "Ch. 13", ["avl", "trees"],
        )


    # Generator 5: 0-indexed binary heap parent/left/right
    for idx in range(1, 140):
        p = (idx - 1) // 2
        l = 2 * idx + 1
        r = 2 * idx + 2
        b.add_q(
            U, T, "Trees, Heaps & Hashing", "Paper 2", 1, "mcq",
            f"In a **0-indexed** array representation of a complete binary heap, for node at index $i = {idx}$, what are its `(Parent, Left, Right)` indices?",
            f"$({p}, {l}, {r})$",
            [f"$({idx//2}, {2*idx}, {2*idx+1})$", f"$({p}, {l+1}, {r+1})$", f"$({max(0,p-1)}, {l}, {r})$"],
            f"For 0-indexed heaps: `parent = floor((i-1)/2) = {p}`, `left = 2i+1 = {l}`, `right = 2i+2 = {r}`.",
            "0-based shifts children right by +1 compared to 1-based!",
            "Using `i/2, 2i, 2i+1` (which is 1-based!).",
            "0-based heap indices", REF[U], "Ch. 6", ["heap", "0-indexed"],
        )

    # Generator 6: Hash table linear probing slot (key + j) mod M
    for mod in (7, 11, 13, 17, 19):
        for key in range(25, 95, 3):
            slot0 = key % mod
            slot3 = (key + 3) % mod
            b.add_q(
                U, T, "Trees, Heaps & Hashing", "Paper 2", 2, "numerical_mcq",
                f"In a hash table of size $M = {mod}$ using linear probing $h(k, j) = (k + j) \\bmod {mod}$, key $k = {key}$ collides on probes $j=0, 1, 2$. Which slot index receives $k$ on probe $j = 3$?",
                f"${slot3}$",
                [f"${slot0}$", f"${(key + 9) % mod}$", f"${(key + 2) % mod}$"],
                f"Probe $j=3$ computes $({key} + 3) \\bmod {mod} = {key+3} \\bmod {mod} = {slot3}$.",
                "Linear probing steps $+j$; quadratic steps $+j^2$!",
                "Using quadratic offset $j^2=9$ instead of linear $j=3$.",
                "$(k+j)\\bmod M$", REF[U], "Ch. 11", ["hashing", "linear-probing"],
            )


    # Generator 7: Decision-tree lower bound on comparison-based sorting ceil(log2(n!))
    for n in range(4, 24):
        lb = math.ceil(math.log2(math.factorial(n)))
        b.add_q(
            U, T, "Asymptotics & Master Theorem", "Paper 2", 3, "numerical_mcq",
            f"What is the exact information-theoretic **lower bound** $\\lceil \\log_2(n!) \\rceil$ on worst-case comparisons required to sort $n = {n}$ distinct elements via any comparison-based algorithm?",
            f"${lb}$",
            [f"${lb - 1}$", f"${lb + 2}$", f"${n * (n - 1) // 2}$"],
            f"A decision tree needs at least $n!$ leaves, so minimum height is $\\lceil \\log_2({n}!) \\rceil = {lb}$ comparisons.",
            "Lower bound = ceil(log2(n!)) = $\\Omega(n\\log n)$.",
            "Using $n\\lceil\\log_2 n\\rceil$ instead of $\\lceil\\log_2(n!)\\rceil$.",
            "$\\lceil\\log_2(n!)\\rceil$", REF[U], "Ch. 8", ["sorting", "lower-bound"],
        )

    # Generator 8: Strassen / Karatsuba & Complete graph MST edge count
    for v_nodes in range(5, 30):
        for e_extra in (1, 5):
            e_cnt = min(v_nodes * (v_nodes - 1) // 2, v_nodes + e_extra)
            mst_e = v_nodes - 1
            b.add_q(
                U, T, "Greedy, DP & Graph Algorithms", "Paper 2", 1, "numerical_mcq",
                f"A connected undirected graph has $V = {v_nodes}$ vertices and $E = {e_cnt}$ edges. How many edges does every **Minimum Spanning Tree (MST)** contain, and how many edges are discarded?",
                f"MST: ${mst_e}$ | Discarded: ${e_cnt - mst_e}$",
                [f"MST: ${v_nodes}$ | Discarded: ${max(0, e_cnt - v_nodes)}$", f"MST: ${e_cnt}$ | Discarded: $0$", f"MST: ${mst_e - 1}$ | Discarded: ${e_cnt - mst_e + 1}$"],
                f"Every spanning tree on $V = {v_nodes}$ vertices has exactly $V - 1 = {mst_e}$ edges, leaving ${e_cnt} - {mst_e} = {e_cnt - mst_e}$ non-tree edges.",
                "Any spanning tree = $V - 1$ edges, zero cycles!",
                "Answering $V$ instead of $V - 1$.",
                "$|E_{\\text{MST}}|=V-1$", REF[U], "Ch. 23", ["mst", "trees"],
            )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 7 got {b.unit_count(U)}"


def build_unit8(b: BankBuilder):
    U = 8
    T = UNITS[U - 1]["title_en"]
    # Generator 1: Minimal DFA states for binary strings divisible by k
    for k in range(2, 26):
        b.add_q(
            U, T, "Chomsky Hierarchy & Automata", "Paper 2", 2, "numerical_mcq",
            f"How many states are required in the **minimal DFA** accepting all binary strings whose numeric value is divisible by ${k}$ (leading zeros allowed)?",
            f"${k}$",
            [f"${k + 1}$", f"${k - 1}$", f"${2*k}$"],
            f"States track the running remainder modulo ${k}$: $\\{{0, 1, \\dots, {k-1}\\}}$, with transition $\\delta(r, b) = (2r + b) \\bmod {k}$.",
            "Mod-k divisibility ALWAYS takes exactly $k$ states!",
            "Adding an extra dead or start state when $r=0$ serves as both start and accept.",
            "$\\delta(r,b)=(2r+b)\\bmod k$", REF[U], "Ch. 1", ["dfa", "automata"],
        )

    # Generator 2: Product DFA worst-case states m * n
    for m in range(2, 16):
        for n in range(2, 14):
            b.add_q(
                U, T, "Chomsky Hierarchy & Automata", "Paper 2", 2, "numerical_mcq",
                f"If minimal DFAs for regular languages $L_1$ and $L_2$ have ${m}$ and ${n}$ states respectively, what is the tight upper bound on states in a DFA for $L_1 \\cap L_2$ (product construction)?",
                f"${m * n}$",
                [f"${m + n}$", f"${2**(m if m<6 else 5)}$", f"${max(m, n)}$"],
                f"The Cartesian product automaton pairs states $Q_1 \\times Q_2$, yielding at most ${m} \\times {n} = {m*n}$ states.",
                "Intersection/Union product = $m \\times n$; Complement = $m$ (flip accept states)!",
                "Adding states ($m+n$) instead of multiplying ($m\\times n$).",
                "$|Q_{1\\cap 2}| \\le mn$", REF[U], "Ch. 1", ["dfa", "product"],
            )

    # Chomsky hierarchy, closure properties, decidability, parsers
    toc_facts = [
        ("Type 3 — Regular Language", "DFA / NFA / Regular Expression", "Closed under union, intersection, complement, concat, Kleene star"),
        ("Type 2 — Context-Free Language", "NPDA / CFG", "Closed under union, concat, star; NOT closed under intersection or complement"),
        ("Deterministic CFL (DCFL)", "DPDA / LR(k) Grammar", "Closed under complement; NOT closed under union or intersection"),
        ("Type 1 — Context-Sensitive", "Linear Bounded Automaton (LBA)", "Closed under union, intersection, complement, concat, star"),
        ("Type 0 — Recursively Enumerable", "Turing Machine (TM)", "NOT closed under complement; semi-decidable"),
        ("LR Parser Power Hierarchy", "$\\mathrm{LR}(0) \\subset \\mathrm{SLR}(1) \\subset \\mathrm{LALR}(1) \\subset \\mathrm{CLR}(1)$", "LALR merges states with identical LR(0) cores"),
        ("Rice's Theorem", "Every non-trivial semantic property of TM languages is undecidable", "Syntax properties remain decidable"),
        ("Post Correspondence Problem", "Undecidable for general alphabets $|\\Sigma| \\ge 2$", "Decidable over unary $|\\Sigma|=1$"),
        ("S-Attributed SDT", "Uses ONLY synthesized attributes; evaluated bottom-up during LR parsing", "Subset of L-attributed"),
        ("L-Attributed SDT", "Synthesized + inherited attributes strictly from left siblings or parent", "Works in single top-down pass"),
    ]
    for i, (nm, model, prop) in enumerate(toc_facts):
        for j in range(len(toc_facts)):
            if i == j: continue
            n2, m2, p2 = toc_facts[j]
            b.add_q(U, T, "Closure, Pumping Lemma & Decidability", "Paper 2", 3, "mcq", f"Match **{nm}** and **{n2}** with their exact properties:", f"{nm}: {prop} | {n2}: {p2}", [f"{nm}: {p2} | {n2}: {prop}", f"{nm}: Same closure | {n2}: Same closure", f"{nm}: {prop} | {n2}: Always regular"], f"**{nm}** ({model}): {prop}. **{n2}** ({m2}): {p2}.", "CFL breaks intersection & complement; DCFL keeps complement but breaks union!", "Do NOT confuse LR(0)⊂SLR(1)⊂LALR(1)⊂CLR(1) with LL(1)!", f"{model} / {m2}", REF[U], "TOC & Compilers", ["toc", "compilers"])


    # Generator 3: DFA states for binary string ending in length-k pattern (k+1 states) and divisible by m
    for pat_len in range(2, 12):
        for sym_mode in ("all 0s", "all 1s", "alternating 01..."):
            states = pat_len + 1
            b.add_q(
                U, T, "Chomsky Hierarchy & Automata", "Paper 2", 2, "numerical_mcq",
                f"How many states are in the minimal DFA over $\\Sigma = \\{{0, 1\\}}$ accepting all strings whose **last {pat_len} symbol(s)** match a fixed `{sym_mode}` suffix?",
                f"${states}$",
                [f"${pat_len}$", f"${2*pat_len}$", f"${2**pat_len}$"],
                f"A minimal DFA tracks the longest matched prefix of the fixed length-${pat_len}$ suffix: $0, 1, \\dots, {pat_len}$, totaling ${states}$ states.",
                "Fixed suffix of length $k$ ⇒ minimal DFA has $k + 1$ states!",
                "Confusing 'ends with pattern' ($k+1$ states) with '$k$-th symbol from end' ($2^k$ states!).",
                "Suffix DFA = $k+1$ states", REF[U], "Ch. 1", ["dfa", "suffix"],
            )

    # Generator 4: NFA -> DFA worst-case states for k-th symbol from the end = 2^k
    for k in range(2, 12):
        b.add_q(
            U, T, "Chomsky Hierarchy & Automata", "Paper 2", 3, "numerical_mcq",
            f"Over $\\Sigma = \\{{0, 1\\}}$, what is the exact minimal state count of a **DFA** vs **NFA** accepting strings where the **${k}$-th symbol from the end** is `1`?",
            f"DFA: ${2**k}$ | NFA: ${k + 1}$",
            [f"DFA: ${k + 1}$ | NFA: ${2**k}$", f"DFA: ${2**(k-1)}$ | NFA: ${k}$", f"DFA: ${2*k}$ | NFA: ${k+1}$"],
            f"NFA guesses the position with ${k+1}$ states; subset construction yields the irreducible minimal DFA of $2^{{{k}}} = {2**k}$ states.",
            "k-th from end: NFA = $k+1$; DFA = $2^k$ (classic exponential blowup!).",
            "Reporting $k+1$ for the DFA.",
            "DFA $2^k$, NFA $k+1$", REF[U], "Ch. 1", ["nfa-to-dfa", "automata"],
        )

    # Generator 5: Combined product DFA upper bound for L1 U L2, L1 ∩ L2, and L1 - L2
    for m in range(2, 14):
        for n in range(2, 12):
            for op, label in [("\\cup", "union"), ("\\setminus", "set difference")]:
                b.add_q(
                    U, T, "Chomsky Hierarchy & Automata", "Paper 2", 2, "numerical_mcq",
                    f"Minimal DFAs $M_1$ (${m}$ states) and $M_2$ (${n}$ states) accept regular languages $L_1, L_2$. What is the worst-case state count of the product DFA for {label} $L_1 {op} L_2$?",
                    f"${m * n}$",
                    [f"${m + n}$", f"${m * n + 1}$", f"${max(m, n)}$"],
                    f"Cartesian product construction creates $|Q_1 \\times Q_2| = {m} \\times {n} = {m*n}$ states; only the final-state predicate changes for union/intersection/difference.",
                    "Union, Intersection, Difference all share the $m \\times n$ product bound!",
                    "Adding state counts ($m+n$) fails to simulate both DFAs simultaneously.",
                    "$|Q_1 \\times Q_2| = mn$", REF[U], "Ch. 1", ["dfa", "product"],
                )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 8 got {b.unit_count(U)}"


def build_unit9(b: BankBuilder):
    U = 9
    T = UNITS[U - 1]["title_en"]
    # Generator 1: Exact CIDR subnetting (usable hosts = 2^(32-prefix) - 2, mask, broadcast)
    for prefix in range(18, 31):
        host_bits = 32 - prefix
        total_ips = 2 ** host_bits
        usable = total_ips - 2
        net = ipaddress.IPv4Network(f"192.168.0.0/{prefix}", strict=False)
        mask_s = str(net.netmask)
        b.add_q(
            U, T, "CIDR Subnetting & Routing", "Paper 2", 2, "numerical_mcq",
            f"An IPv4 subnet uses CIDR prefix `/{prefix}` (mask `{mask_s}`). How many **usable host IP addresses** are available (excluding network and broadcast addresses)?",
            f"${usable:,}$",
            [f"${total_ips:,}$", f"${max(1, usable - 2):,}$", f"${total_ips // 2:,}$"],
            f"Host bits $= 32 - {prefix} = {host_bits}$. Usable hosts $= 2^{{{host_bits}}} - 2 = {total_ips:,} - 2 = {usable:,}$.",
            "Always subtract 2 (network ID + broadcast ID) for standard IPv4 subnets!",
            "Reporting $2^{h}$ instead of $2^h - 2$.",
            "$\\text{Hosts}=2^{32-p}-2$", REF[U], "Ch. 4", ["cidr", "subnetting"],
        )

    # Generator 2: Shannon channel capacity C = B * log2(1 + S/N)
    for bw_mhz in (1, 2, 4, 5, 10, 20, 40):
        for snr_lin in (1, 3, 7, 15, 31, 63, 127, 255, 1023):
            cap = bw_mhz * math.log2(1 + snr_lin)
            b.add_q(
                U, T, "Shannon/Nyquist & Error Control", "Paper 2", 2, "numerical_mcq",
                f"A noisy channel has bandwidth $B = {bw_mhz}\\,\\text{{MHz}}$ and linear signal-to-noise ratio $S/N = {snr_lin}$. Compute the maximum Shannon capacity $C$:",
                f"${fmt(cap, 2)}\\,\\text{{Mbps}}$",
                [f"${fmt(cap*2, 2)}\\,\\text{{Mbps}}$", f"${fmt(bw_mhz*math.log2(snr_lin+2), 2)}\\,\\text{{Mbps}}$", f"${fmt(bw_mhz*(snr_lin/2), 2)}\\,\\text{{Mbps}}$"],
                f"$C = B\\log_2(1 + S/N) = {bw_mhz}\\log_2({1+snr_lin}) = {fmt(cap, 2)}\\,\\text{{Mbps}}$.",
                "Watch linear $S/N$ vs decibels $S/N_{\\text{dB}} = 10\\log_{10}(S/N)$!",
                "Never plug dB directly inside $\\log_2(1 + S/N)$.",
                "$C = B\\log_2(1+S/N)$", REF[U], "Ch. 2", ["shannon", "capacity"],
            )

    # Generator 3: Stop-and-Wait & GBN efficiency η = 1/(1+2a) or W/(1+2a)
    for a_val in (1, 2, 3, 4, 5, 8, 10, 12, 15, 20):
        for W in (1, 4, 7, 10, 15):
            eff = min(1.0, W / (1 + 2 * a_val)) * 100
            proto = "Stop-and-Wait" if W == 1 else f"Sliding Window (W={W})"
            b.add_q(
                U, T, "Flow Control & MAC Protocols", "Paper 2", 2, "numerical_mcq",
                f"In {proto} flow control with propagation-to-transmission ratio $a = T_p/T_t = {a_val}$, compute maximum link utilization (efficiency $\\eta$):",
                f"${fmt(eff, 2)}\\%$",
                [f"${fmt(min(100, (W/(1+a_val))*100), 2)}\\%$", f"${fmt(max(1, eff/2), 2)}\\%$", f"${fmt(min(100, eff*1.5), 2)}\\%$"],
                f"$\\eta = \\min\\left(1, \\frac{{W}}{{1 + 2a}}\\right) = \\min\\left(1, \\frac{{{W}}}{{1 + {2*a_val}}}\\right) = {fmt(eff, 2)}\\%$.",
                "Factor is $2a$ (round-trip propagation!), NEVER $a$ alone.",
                "Using $1 + a$ instead of $1 + 2a$ forgets ACK travel time.",
                "$\\eta = \\min(1, W/(1+2a))$", REF[U], "Ch. 3", ["flow-control", "efficiency"],
            )

    # Generator 4: RSA modulus n = p*q and totient phi(n) = (p-1)*(q-1)
    primes = [7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73]
    for i in range(len(primes)):
        for j in range(i + 1, len(primes)):
            p, q = primes[i], primes[j]
            n = p * q
            phi = (p - 1) * (q - 1)
            b.add_q(
                U, T, "TCP/UDP, DNS & Cryptography", "Paper 2", 2, "numerical_mcq",
                f"In RSA key generation with primes $p = {p}$ and $q = {q}$, compute the modulus $n$ and Euler's totient $\\phi(n)$:",
                f"$n = {n},\\; \\phi(n) = {phi}$",
                [f"$n = {n},\\; \\phi(n) = {n - 1}$", f"$n = {p+q},\\; \\phi(n) = {phi}$", f"$n = {n},\\; \\phi(n) = {p*(q-1)}$"],
                f"$n = p\\cdot q = {p}\\times{q} = {n}$; $\\phi(n) = (p-1)(q-1) = {p-1}\\times{q-1} = {phi}$.",
                "RSA private key satisfies $e \\cdot d \\equiv 1 \\pmod{\\phi(n)}$!",
                "Using $n-1$ (only true if $n$ itself were prime).",
                "$\\phi(pq)=(p-1)(q-1)$", REF[U], "Ch. 8", ["rsa", "cryptography"],
            )

    # Generator 5: Nyquist noiseless channel rate C = 2 B log2(L)
    for bw_khz in (4, 10, 20, 50, 100, 200, 500, 1000):
        for levels in (2, 4, 8, 16, 32, 64, 256):
            kbps = 2 * bw_khz * int(round(math.log2(levels)))
            b.add_q(
                U, T, "Shannon/Nyquist & Error Control", "Paper 2", 1, "numerical_mcq",
                f"A noiseless channel of bandwidth $B = {bw_khz}\\,\\text{{kHz}}$ transmits ${levels}$-level digital signals. Calculate the maximum Nyquist bit rate:",
                f"${kbps:,}\\,\\text{{kbps}}$",
                [f"${kbps // 2:,}\\,\\text{{kbps}}$", f"${kbps * 2:,}\\,\\text{{kbps}}$", f"${2 * bw_khz * levels:,}\\,\\text{{kbps}}$"],
                f"$C = 2B\\log_2(L) = 2({bw_khz})\\log_2({levels}) = 2({bw_khz})({int(round(math.log2(levels)))}) = {kbps:,}\\,\\text{{kbps}}$.",
                "Nyquist has $2B\\log_2 L$; Shannon has $B\\log_2(1+S/N)$!",
                "Forgetting the factor of $2$ or multiplying by $L$ instead of $\\log_2 L$.",
                "$C=2B\\log_2 L$", REF[U], "Ch. 2", ["nyquist", "bitrate"],
            )

    # Generator 6: Minimum Hamming parity bits r satisfying 2^r >= m + r + 1
    for m_bits in range(4, 129, 2):
        r = 1
        while (2 ** r) < (m_bits + r + 1):
            r += 1
        b.add_q(
            U, T, "Shannon/Nyquist & Error Control", "Paper 2", 2, "numerical_mcq",
            f"For single-bit error correction (Hamming code) protecting a ${m_bits}$-bit data word, what is the minimum number of parity bits $r$ required?",
            f"${r}$",
            [f"${r - 1}$", f"${r + 1}$", f"${r + 2}$"],
            f"Hamming inequality: $2^r \\ge m + r + 1$. With $m = {m_bits}$, $r = {r}$ gives $2^{{{r}}}={2**r} \\ge {m_bits+r+1}$ (whereas $r={r-1}$ gives ${2**(r-1)} < {m_bits+r}$).",
            "Always test $r-1$ to confirm minimality in $2^r \\ge m+r+1$!",
            "Forgetting the $+1$ for the 'no-error' syndrome.",
            "$2^r \\ge m + r + 1$", REF[U], "Ch. 3", ["hamming", "error-correction"],
        )

    # Generator 7: IPv4 Broadcast & total address block count for /prefix
    for prefix in range(8, 31):
        host_bits = 32 - prefix
        total_ips = 2 ** host_bits
        mask_s = str(ipaddress.IPv4Network(f"10.0.0.0/{prefix}", strict=False).netmask)
        b.add_q(
            U, T, "CIDR Subnetting & Routing", "Paper 2", 2, "numerical_mcq",
            f"How many **total IPv4 addresses** (including network and broadcast) belong to a single CIDR block with mask `{mask_s}` (`/{prefix}`)?",
            f"${total_ips:,}$",
            [f"${max(1, total_ips - 2):,}$", f"${total_ips // 2:,}$", f"${total_ips * 2:,}$"],
            f"Host bits $= 32 - {prefix} = {host_bits} \\implies 2^{{{host_bits}}} = {total_ips:,}$ total IPv4 addresses.",
            "Total = $2^{32-p}$; Usable = $2^{32-p} - 2$.",
            "Read carefully: TOTAL vs USABLE addresses.",
            "$2^{32-p}$", REF[U], "Ch. 4", ["cidr", "ipv4"],
        )


    # Generator 8: CSMA/CD minimum frame size L_min = 2 * T_prop * Bandwidth (bits/bytes)
    for dist_km in (1, 2, 4, 5, 10, 20):
        for bw_mbps in (10, 20, 50, 100, 200, 1000):
            for speed_m_s in (2e8, 2.5e8):
                tp_s = (dist_km * 1000) / speed_m_s
                l_bits = int(round(2 * tp_s * (bw_mbps * 1e6)))
                l_bytes = l_bits // 8
                v_label = "2×10^8" if speed_m_s == 2e8 else "2.5×10^8"
                b.add_q(
                    U, T, "Flow Control & MAC Protocols", "Paper 2", 3, "numerical_mcq",
                    f"In a CSMA/CD LAN of length $d = {dist_km}\\,\\text{{km}}$, link rate $R = {bw_mbps}\\,\\text{{Mbps}}$, and signal speed $v = {v_label}\\,\\text{{m/s}}$, find the **minimum frame size** $L_{{\\min}}$ (in bytes):",
                    f"${l_bytes:,}\\,\\text{{bytes}}$",
                    [f"${l_bytes // 2:,}\\,\\text{{bytes}}$", f"${l_bits:,}\\,\\text{{bytes}}$", f"${l_bytes * 2:,}\\,\\text{{bytes}}$"],
                    f"$T_p = d/v = {fmt(tp_s*1e6, 2)}\\,\\mu\\text{{s}}$. To detect collisions, $T_t \\ge 2T_p \\implies L_{{\\min}} = 2T_p R = {l_bits:,}\\,\\text{{bits}} = {l_bytes:,}\\,\\text{{bytes}}$.",
                    "CSMA/CD requires `L / R >= 2 * d / v` (convert bits to bytes via /8!).",
                    "Forgetting the factor of $2$ or reporting bits instead of bytes.",
                    "$L_{\\min} = \\frac{2dR}{v}$", REF[U], "Ch. 4", ["csmacd", "ethernet"],
                )

    # Generator 9: IPv4 Subnetting split (/p borrowed s bits -> 2^s subnets)
    for base_p in (16, 20, 22, 24, 25, 26):
        for borrow in (1, 2, 3, 4):
            new_p = base_p + borrow
            if new_p > 30: continue
            subnets = 2 ** borrow
            hosts = (2 ** (32 - new_p)) - 2
            b.add_q(
                U, T, "CIDR Subnetting & Routing", "Paper 2", 2, "numerical_mcq",
                f"Borrowing ${borrow}$ host bit(s) from a `/{base_p}` IPv4 network creates equal subnets of prefix `/{new_p}`. How many subnets and usable hosts per subnet result?",
                f"${subnets}$ subnets, ${hosts:,}$ usable hosts each",
                [f"${subnets}$ subnets, ${hosts + 2:,}$ usable hosts each", f"${borrow*2}$ subnets, ${hosts:,}$ usable hosts each", f"${subnets // 2}$ subnets, ${hosts*2 + 2:,}$ usable hosts each"],
                f"Subnets $= 2^{{{borrow}}} = {subnets}$; host bits $= 32 - {new_p} = {32-new_p} \\implies$ usable hosts $= 2^{{{32-new_p}}} - 2 = {hosts:,}$.",
                "Borrow $s$ bits → $2^s$ subnets, leaving $(32-p-s)$ host bits!",
                "Forgetting $-2$ for network & broadcast inside every subnet.",
                "$2^s$ subnets; $2^{h}-2$ hosts", REF[U], "Ch. 4", ["cidr", "subnet-split"],
            )


    # Generator 10: Packet transmission delay T_t = L / R and propagation delay T_p = d / v
    for pkt_bytes in (250, 500, 1000, 1250, 1500):
        for rate_mbps in (2, 4, 8, 10, 20, 50, 100, 1000):
            tt_us = (pkt_bytes * 8) / rate_mbps
            b.add_q(
                U, T, "Flow Control & MAC Protocols", "Paper 2", 1, "numerical_mcq",
                f"Compute the packet transmission delay $T_t = L/R$ to push a ${pkt_bytes}$-byte packet onto a ${rate_mbps}\\,\\text{{Mbps}}$ link:",
                f"${fmt(tt_us, 2)}\\,\\mu\\text{{s}}$",
                [f"${fmt(tt_us / 8, 2)}\\,\\mu\\text{{s}}$", f"${fmt(tt_us * 2, 2)}\\,\\mu\\text{{s}}$", f"${fmt(tt_us / 2, 2)}\\,\\mu\\text{{s}}$"],
                f"Convert bytes to bits: $L = {pkt_bytes}\\times 8 = {pkt_bytes*8}$ bits. $T_t = {pkt_bytes*8}/({rate_mbps}\\times 10^6) = {fmt(tt_us, 2)}\\,\\mu\\text{{s}}$.",
                "Always multiply bytes by 8 before dividing by bits/sec!",
                "Dividing bytes directly by Mbps gives an $8\\times$ too small delay.",
                "$T_t = L_{\\text{bits}} / R$", REF[U], "Ch. 2", ["delay", "transmission"],
            )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 9 got {b.unit_count(U)}"


def build_unit10(b: BankBuilder):
    U = 10
    T = UNITS[U - 1]["title_en"]
    # Generator 1: CNN output dimension floor((W - K + 2P)/S) + 1
    for W in (28, 32, 64, 128, 224, 256):
        for K in (3, 5, 7):
            for P in (0, 1, 2):
                for S in (1, 2, 4):
                    out_dim = ((W - K + 2 * P) // S) + 1
                    if out_dim <= 0: continue
                    b.add_q(
                        U, T, "Neural Networks, CNN & ML/RL", "Paper 2", 2, "numerical_mcq",
                        f"A 2D convolution layer receives input width $W = {W}$, kernel size $K = {K}$, padding $P = {P}$, and stride $S = {S}$. What is the output spatial width?",
                        f"${out_dim}$",
                        [f"${out_dim - 1}$", f"${out_dim + 1}$", f"${(W - K) // S + 1 if P>0 else (W // S)}$"],
                        f"$W_{{\\text{{out}}}} = \\lfloor (W - K + 2P)/S \\rfloor + 1 = \\lfloor ({W} - {K} + {2*P})/{S} \\rfloor + 1 = {out_dim}$.",
                        "Don't forget $2P$ (both sides!) and $+1$ at the end.",
                        "Using single $P$ instead of $2P$ or forgetting $+1$.",
                        "$O=\\lfloor(W-K+2P)/S\\rfloor+1$", REF[U], "Deep Learning", ["cnn", "deep-learning"],
                    )

    # Generator 2: A* evaluation f(n) = g(n) + h(n) and Alpha-Beta best-case nodes b^(d/2)
    for br in (2, 3, 4, 5, 6, 8):
        for depth in (2, 4, 6, 8):
            mm = br ** depth
            ab = br ** (depth // 2)
            b.add_q(
                U, T, "Search, A* & Alpha-Beta", "Paper 2", 2, "numerical_mcq",
                f"For a game tree with branching factor $b = {br}$ and depth $d = {depth}$, compare worst-case Minimax leaf evaluations vs **best-case** Alpha-Beta pruning ($O(b^{{d/2}})$):",
                f"Minimax: ${mm:,}$ | Alpha-Beta: ${ab:,}$",
                [f"Minimax: ${mm:,}$ | Alpha-Beta: ${mm // 2:,}$", f"Minimax: ${ab:,}$ | Alpha-Beta: ${mm:,}$", f"Minimax: ${br*depth}$ | Alpha-Beta: ${br*depth//2}$"],
                f"Optimal move ordering lets Alpha-Beta effectively double the searchable depth: $b^d = {mm:,}$ drops to $b^{{d/2}} = {ab:,}$.",
                "Perfect Alpha-Beta cuts the exponent in HALF ($d \\to d/2$)! ",
                "Halving the total count ($b^d/2$) instead of halving the exponent ($b^{d/2}$).",
                "$O(b^d) \\to O(b^{d/2})$", REF[U], "Ch. 5", ["alpha-beta", "minimax"],
            )

    # Generator 3: Fuzzy logic union (max), intersection (min), complement (1-mu)
    for a10 in range(1, 10):
        for b10 in range(1, 10):
            if a10 == b10: continue
            mu_a, mu_b = a10 / 10.0, b10 / 10.0
            u_val = max(mu_a, mu_b)
            i_val = min(mu_a, mu_b)
            b.add_q(
                U, T, "Fuzzy Logic & Genetic Algorithms", "Paper 2", 1, "mcq",
                f"Given fuzzy membership values $\\mu_A(x) = {mu_a:.1f}$ and $\\mu_B(x) = {mu_b:.1f}$, compute $(\\mu_{{A \\cup B}}(x),\\; \\mu_{{A \\cap B}}(x),\\; \\mu_{{\\bar{{A}}}}(x))$:",
                f"$({u_val:.1f},\\; {i_val:.1f},\\; {1-mu_a:.1f})$",
                [f"$({i_val:.1f},\\; {u_val:.1f},\\; {1-mu_a:.1f})$", f"$({u_val:.1f},\\; {i_val:.1f},\\; {1-mu_b:.1f})$", f"$({min(1.0, mu_a+mu_b):.1f},\\; {mu_a*mu_b:.2f},\\; {1-mu_a:.1f})$"],
                f"Standard Zadeh operators: Union $= \\max({mu_a:.1f},{mu_b:.1f})={u_val:.1f}$, Intersection $= \\min={i_val:.1f}$, Complement $= 1 - \\mu_A = {1-mu_a:.1f}$.",
                "Zadeh fuzzy: OR=max, AND=min, NOT=1-μ.",
                "Remember Law of Excluded Middle fails in fuzzy logic: $\\mu_{A\\cup\\bar{A}} \\neq 1$ in general!",
                "max, min, $1-\\mu$", REF[U], "Soft Computing", ["fuzzy-logic", "soft-computing"],
            )

    # Generator 4: Bayes' theorem exact posterior P(D|+) = (sens*prev) / (sens*prev + fpr*(1-prev))
    for prev_pct in (1, 2, 5, 10, 20):
        for sens_pct in (80, 90, 95, 99):
            for spec_pct in (80, 90, 95):
                prev = prev_pct / 100.0
                sens = sens_pct / 100.0
                fpr = 1.0 - (spec_pct / 100.0)
                post = (sens * prev) / (sens * prev + fpr * (1 - prev))
                b.add_q(
                    U, T, "Logic, Bayes & CSPs", "Paper 2", 3, "numerical_mcq",
                    f"A diagnostic classifier has prior prevalence $P(D)={prev_pct}\\%$, sensitivity $P(+|D)={sens_pct}\\%$, and specificity $P(-|\\neg D)={spec_pct}\\%$. Using Bayes' theorem, compute posterior $P(D|+)$:",
                    f"${fmt(post*100, 2)}\\%$",
                    [f"${fmt(sens_pct, 1)}\\%$", f"${fmt((1-post)*100, 2)}\\%$", f"${fmt(min(99.9, post*150), 2)}\\%$"],
                    f"False positive rate $= {fmt(fpr*100,1)}\\%$. $P(D|+) = \\frac{{{fmt(sens*prev,4)}}}{{{fmt(sens*prev,4)}+{fmt(fpr*(1-prev),4)}}} = {fmt(post*100, 2)}\\%$.",
                    "Base-rate trap: low prevalence makes false positives swamp true positives!",
                    "Never equate sensitivity $P(+|D)$ with posterior $P(D|+)$.",
                    "$P(D|+)=\\frac{P(+|D)P(D)}{P(+)}$", REF[U], "Ch. 13", ["bayes", "probability"],
                )

    # Generator 5: Precision, Recall & F1-score from confusion matrix (TP, FP, FN)
    for tp in (20, 40, 60, 80, 100):
        for fp in (5, 10, 20, 40):
            for fn in (5, 15, 25, 40):
                prec = tp / (tp + fp)
                rec = tp / (tp + fn)
                f1 = (2 * prec * rec) / (prec + rec)
                b.add_q(
                    U, T, "Neural Networks, CNN & ML/RL", "Paper 2", 2, "numerical_mcq",
                    f"A binary classifier yields `TP = {tp}`, `FP = {fp}`, and `FN = {fn}`. Compute its harmonic-mean **F1-score**:",
                    f"${fmt(f1, 3)}$",
                    [f"${fmt((prec+rec)/2, 3)}$" if abs((prec+rec)/2 - f1) > 1e-3 else f"${fmt(f1*0.85, 3)}$", f"${fmt(prec, 3)}$", f"${fmt(rec, 3)}$"],
                    f"Precision $= {tp}/{tp+fp} = {fmt(prec,3)}$, Recall $= {tp}/{tp+fn} = {fmt(rec,3)}$, so $F_1 = \\frac{{2PR}}{{P+R}} = {fmt(f1,3)}$.",
                    "Shortcut: $F_1 = \\frac{2\\cdot TP}{2\\cdot TP + FP + FN}$!",
                    "Using arithmetic mean $(P+R)/2$ instead of harmonic mean.",
                    "$F_1 = \\frac{2TP}{2TP+FP+FN}$", REF[U], "ML Metrics", ["f1-score", "ml"],
                )

    # Generator 6: Single-step Q-learning update Q(s,a) <- Q + alpha * (r + gamma * maxQ' - Q)
    for q_cur in (0, 2, 4, 5, 8):
        for r_rew in (1, 5, 10):
            for max_qn in (2, 6, 10):
                for alpha_10 in (2, 5):
                    alpha = alpha_10 / 10.0
                    gamma = 0.9
                    q_new = q_cur + alpha * (r_rew + gamma * max_qn - q_cur)
                    b.add_q(
                        U, T, "Neural Networks, CNN & ML/RL", "Paper 2", 3, "numerical_mcq",
                        f"In Q-learning with $\\alpha = {alpha:.1f}$, $\\gamma = {gamma:.1f}$, current $Q(s,a) = {q_cur}$, reward $r = {r_rew}$, and $\\max Q(s',a') = {max_qn}$, compute the updated $Q(s,a)$:",
                        f"${fmt(q_new, 2)}$",
                        [f"${fmt(r_rew + gamma * max_qn, 2)}$", f"${fmt(q_cur + alpha*(r_rew + max_qn - q_cur), 2)}$", f"${fmt(q_new - 1.0, 2)}$"],
                        f"TD target $= r + \\gamma \\max Q' = {r_rew} + 0.9({max_qn}) = {fmt(r_rew+gamma*max_qn,2)}$. Updated $Q = {q_cur} + {alpha:.1f}({fmt(r_rew+gamma*max_qn-q_cur,2)}) = {fmt(q_new,2)}$.",
                        "Blend old Q toward TD target with learning rate $\\alpha$!",
                        "Forgetting discount factor $\\gamma$ or replacing $Q$ entirely instead of blending.",
                        "$Q\\leftarrow Q+\\alpha[r+\\gamma\\max Q'-Q]$", REF[U], "Ch. 21", ["q-learning", "rl"],
                    )


    # Generator 7: Binary classification Shannon Entropy H(p) = -p log2(p) - (1-p) log2(1-p)
    for pos in range(1, 20):
        for neg in range(1, 20):
            if pos >= neg: continue
            tot = pos + neg
            p_pos = pos / tot
            p_neg = neg / tot
            ent = -p_pos * math.log2(p_pos) - p_neg * math.log2(p_neg)
            gini = 1.0 - (p_pos**2 + p_neg**2)
            if b.unit_count(U) >= TARGETS[U] + 60: break
            b.add_q(
                U, T, "Neural Networks, CNN & ML/RL", "Paper 2", 3, "numerical_mcq",
                f"A decision-tree node holds `{pos}` positive and `{neg}` negative examples. Compute its **Shannon entropy** $H$ (bits):",
                f"${fmt(ent, 3)}\\,\\text{{bits}}$",
                [f"${fmt(gini, 3)}\\,\\text{{bits}}$", f"${fmt(1.0 - ent, 3)}\\,\\text{{bits}}$", f"${fmt(p_pos, 3)}\\,\\text{{bits}}$"],
                f"$p={pos}/{tot}={fmt(p_pos,3)}$, $q={neg}/{tot}={fmt(p_neg,3)} \\implies H = -p\\log_2 p - q\\log_2 q = {fmt(ent, 3)}$ bits (Gini impurity $= {fmt(gini,3)}$).",
                "Balanced 50/50 split gives max entropy = 1.0 bit (max Gini = 0.5)!",
                "Confusing Gini impurity ($1 - \\sum p_i^2$) with Shannon entropy ($-\\sum p_i\\log_2 p_i$).",
                "$H=-\\sum p_i\\log_2 p_i$", REF[U], "Ch. 19", ["entropy", "decision-tree"],
            )

    # Generator 8: Sigmoid & ReLU neural outputs for weighted sum z
    for z10 in (-40, -30, -20, -10, 0, 10, 20, 30, 40):
        z = z10 / 10.0
        sig = 1.0 / (1.0 + math.exp(-z))
        dsig = sig * (1.0 - sig)
        b.add_q(
            U, T, "Neural Networks, CNN & ML/RL", "Paper 2", 2, "numerical_mcq",
            f"For a logistic sigmoid neuron $\\sigma(z) = 1/(1 + e^{{-z}})$ evaluated at pre-activation $z = {z:.1f}$, compute the output $\\sigma(z)$ and derivative $\\sigma'(z)$:",
            f"$\\sigma = {fmt(sig, 4)},\\; \\sigma' = {fmt(dsig, 4)}$",
            [f"$\\sigma = {fmt(sig, 4)},\\; \\sigma' = {fmt(sig*sig, 4)}$", f"$\\sigma = {fmt(1-sig, 4)},\\; \\sigma' = {fmt(dsig, 4)}$", f"$\\sigma = {fmt(sig, 4)},\\; \\sigma' = {fmt(max(0.0, z), 2)}$"],
            f"$\\sigma({z:.1f}) = {fmt(sig, 4)}$ and $\\sigma'(z) = \\sigma(z)(1-\\sigma(z)) = {fmt(dsig, 4)}$ (peaks at $0.25$ when $z=0$).",
            "Max sigmoid derivative is ONLY $0.25$ (at $z=0$) → causes vanishing gradients!",
            "Using $\\sigma^2$ instead of $\\sigma(1 - \\sigma)$.",
            "$\\sigma'(z)=\\sigma(z)(1-\\sigma(z))$", REF[U], "Deep Learning", ["sigmoid", "backprop"],
        )


    # Generator 9: Cosine similarity / Dot product & Manhattan vs Euclidean distance in AI search
    for x1, y1 in [(0, 0), (1, 2), (2, 1), (3, 4)]:
        for x2 in range(3, 14):
            for y2 in range(4, 15):
                if (x1, y1) == (x2, y2): continue
                manh = abs(x2 - x1) + abs(y2 - y1)
                eucl = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                if b.unit_count(U) >= TARGETS[U] + 60: break
                b.add_q(
                    U, T, "Search, A* & Alpha-Beta", "Paper 2", 1, "numerical_mcq",
                    f"In a 4-connected grid-world A* search, compare the **Manhattan** ($h_1$) and **Euclidean** ($h_2$) heuristics from $({x1},{y1})$ to goal $({x2},{y2})$:",
                    f"$h_1 = {manh},\\; h_2 = {fmt(eucl, 2)}$",
                    [f"$h_1 = {fmt(eucl, 2)},\\; h_2 = {manh}$", f"$h_1 = {max(abs(x2-x1), abs(y2-y1))},\\; h_2 = {manh}$", f"$h_1 = {manh + 1},\\; h_2 = {fmt(eucl, 2)}$"],
                    f"$h_1 = |{x2}-{x1}|+|{y2}-{y1}| = {manh}$; $h_2 = \\sqrt{{({x2-x1})^2+({y2-y1})^2}} = {fmt(eucl, 2)}$ ($h_1 \\ge h_2$ always dominates on 4-neighbor grids!).",
                    "4-connected grids: Manhattan dominates Euclidean (never overestimates)!",
                    "On 8-connected grids (with diagonals), Manhattan can be inadmissible!",
                    "$h_1 \\ge h_2$", REF[U], "Ch. 3", ["a-star", "heuristic"],
                )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 10 got {b.unit_count(U)}"


def make_study_guides():
    notes = [
        ("Logic, sets, relations, Pigeonhole, Euler planar formula, Cayley trees, Boolean algebra, and LPP/PERT.", "$V - E + F = 2$", "$T(K_n) = n^{n-2}$", "Never forget the outer unbounded face in planar graphs."),
        ("IEEE-754, 2's complement, pipelining speedup, cache tag/index/offset mapping, EMAT, TLB, and Flynn taxonomy.", "$\\text{EMAT}=t_c+(1-h)t_m$", "$S = \\frac{kn}{k+n-1}$", "Divide cache lines by associativity $k$ before taking $\\log_2$ for set index bits."),
        ("C/C++/Java OOP, dynamic dispatch, scoping, parameter passing, 2D/3D affine transforms, clipping, and Z-buffer.", "$R_{90^\\circ}(x,y)=(-y,x)$", "Cohen-Sutherland TBRL", "Matrix transformations do NOT commute — apply right-to-left in column-vector form."),
        ("Relational algebra, SQL, 1NF–5NF/BCNF, B/B+ tree node order, hashing, 2PL, serializability, and ARIES.", "$pP+(p-1)K \\le B$", "Strict 2PL prevents cascades", "BCNF guarantees lossless join but may sacrifice dependency preservation."),
        ("CPU scheduling (FCFS/SJF/RR), semaphores, Banker's deadlock, paging/TLB, page replacement, and disk scheduling.", "$\\text{EMAT}=t_{\\text{TLB}}+(2-h)t_m$", "Need = Max - Allocation", "Belady's anomaly occurs in FIFO, NEVER in LRU or Optimal."),
        ("Agile/Waterfall/Spiral, cohesion/coupling ranks, McCabe cyclomatic complexity, Function Points, COCOMO, testing, CMMI.", "$V(G)=E-N+2P$", "$\\text{FP}=\\text{UFP}(0.65+0.01\\sum F_i)$", "Best software design has Functional (high) cohesion & Data (low) coupling."),
        ("Asymptotics, Master Theorem, AVL/RB/Heaps, sorting complexities, Greedy, DP, Dijkstra/Bellman-Ford, KMP, NP-Completeness.", "$c_{\\text{crit}} = \\log_b a$", "AVL $N(h)=N(h-1)+N(h-2)+1$", "Dijkstra fails with negative edge weights; use Bellman-Ford instead."),
        ("Chomsky hierarchy, minimal DFA, product construction, Pumping Lemma, Rice's theorem, LL/LR parsers, and SDT.", "$\\mathrm{LR}(0)\\subset\\mathrm{SLR}(1)\\subset\\mathrm{LALR}(1)\\subset\\mathrm{CLR}(1)$", "$|Q_{1\\cap 2}|\\le mn$", "CFLs are NOT closed under intersection or complementation."),
        ("Shannon/Nyquist, CRC/Hamming, flow control, ALOHA/CSMA-CD, CIDR subnetting, routing, TCP congestion, and RSA.", "$C=B\\log_2(1+S/N)$", "$\\eta=\\min(1, W/(1+2a))$", "Never substitute dB directly into Shannon's linear $S/N$ ratio."),
        ("A*, Alpha-Beta, CSP, FOL resolution, Bayes' theorem, fuzzy sets, CNN output sizing, ML/RL, and Transformers.", "$O=\\lfloor(W-K+2P)/S\\rfloor+1$", "Alpha-Beta $O(b^{d/2})$", "Never confuse test sensitivity $P(+|D)$ with posterior $P(D|+)$."),
    ]
    return [
        {
            "id": f"cs-guide-u{u['number']:02d}",
            "subject": SUBJECT,
            "unit_number": u["number"],
            "unit_code": f"Unit {u['number']}",
            "title_en": nfc(u["title_en"]),
            "title_hi": nfc(u["title_hi"]),
            "summary": nfc(notes[i][0]),
            "key_concepts": [{"heading": st, "content": f"High-yield UGC NET Code 87 & GATE-grade coverage for {st}."} for st in u["subtopics"]],
            "core_formulas": [
                {"label": "Core Formula", "expr": notes[i][1], "note": "Frequently asked numerical anchor."},
                {"label": "Key Rule", "expr": notes[i][2], "note": "High-yield exam shortcut."},
            ],
            "high_yield_pitfalls": [nfc(notes[i][3]), "Double-check boundary indexing (0-based vs 1-based) on every calculation."],
            "reference_books": [REF[u["number"]]],
        }
        for i, u in enumerate(UNITS)
    ]


def make_mnemonics():
    seed = [
        ("Unit 9", "OSI 7 Layers (Bottom to Top)", "Please Do Not Throw Sausage Pizza Away", "Physical, Data Link, Network, Transport, Session, Presentation, Application.", "PDUs: Bits → Frames → Packets → Segments → Data."),
        ("Unit 6", "Cohesion Rank (Best to Worst)", "Functional Sequential Communicational Procedural Temporal Logical Coincidental", "Remember: 'Fabulous Software Creators Produce Truly Lasting Code.'", "Goal: HIGH cohesion, LOW coupling."),
        ("Unit 6", "Coupling Rank (Best to Worst)", "Data Stamp Control Common Content", "Remember: 'Don't Start Coding Crazy Crap.'", "Content coupling is the worst."),
        ("Unit 8", "LR Parser Power Hierarchy", "LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1)", "LALR(1) merges CLR(1) states sharing LR(0) cores.", "CLR(1) is strongest; LALR(1) is practical (Yacc/Bison)."),
        ("Unit 4", "Normalization Motto", "The Key, the Whole Key, and Nothing But the Key", "2NF = Whole Key; 3NF = Nothing But the Key; BCNF = Every Determinant is a Key.", "3NF always preserves dependencies."),
        ("Unit 5", "4 Coffman Deadlock Conditions", "Mutual Hold No Circular", "Mutual Exclusion, Hold & Wait, No Preemption, Circular Wait.", "Break ANY one condition to prevent deadlock."),
        ("Unit 1", "Euler Planar Graph", "V - E + F = 2", "Vertices minus Edges plus Faces equals 2.", "Don't drop the outer face."),
        ("Unit 2", "Cache EMAT Rule", "Hit Pays Cache; Miss Pays Cache + RAM", "EMAT = tc + (1-h)tm.", "Always check simultaneous vs hierarchical phrasing."),
        ("Unit 7", "Master Theorem Shortcut", "Compare log_b(a) vs d — Tie Multiplies by log n!", "Leaves win (Case 1), Tie (Case 2), Root wins (Case 3).", "Verify polynomial gap $\\epsilon > 0$."),
        ("Unit 8", "CFL Closure Trap", "CFL Keeps Union-Concat-Star; Loses Intersect-Complement", "DCFL keeps Complement but loses Union & Intersection.", "Classic Paper-2 statement question."),
        ("Unit 9", "CIDR Host Count", "2^(32 - p) - 2", "Subtract network ID and broadcast ID.", "/24 = 254 hosts; /26 = 62 hosts; /30 = 2 hosts."),
        ("Unit 9", "TCP Congestion Phases", "Slow Start (Exp) → Avoidance (Linear) → Fast Retransmit (3 Dup ACK)", "Timeout drops cwnd to 1 MSS; 3 dup ACKs halve cwnd.", "AIMD sawtooth pattern."),
        ("Unit 10", "Alpha-Beta Optimal", "Exponent Cuts in Half: b^d → b^(d/2)", "Best ordering doubles searchable depth.", "Worst ordering gives no pruning."),
        ("Unit 10", "CNN Output Size", "floor((W - K + 2P) / S) + 1", "Add 2P for both edges, divide by stride, add 1.", "Padding 'same' preserves W when S=1."),
        ("Unit 10", "Zadeh Fuzzy Ops", "OR=max, AND=min, NOT=1-μ", "Excluded middle $A\\cup\\bar{A}=1$ can fail.", "Check bounded values [0,1]."),
    ]
    out = []
    idx = 1
    for u, title, hook, exp, tip in seed:
        out.append({"id": f"cs-mn-{idx:03d}", "subject": SUBJECT, "unit": u, "title": title, "hook": hook, "expansion": exp, "exam_tip": tip, "tags": ["high-yield", u.lower().replace(" ", "")]})
        idx += 1

    extra_cs = [
        ("Unit 1", "Complete Graph Edges", "n(n-1)/2", "Undirected $K_n$ edge count.", "Directed complete = $n(n-1)$."),
        ("Unit 1", "Cayley Spanning Trees", "n^(n-2)", "Labeled spanning trees on $K_n$.", "$K_4$ has 16 trees."),
        ("Unit 1", "Pigeonhole Minimum", "k(m-1) + 1", "Guarantees $\\ge m$ in one of $k$ bins.", "Worst-case packing first."),
        ("Unit 1", "Reflexive Relations", "2^(n² - n)", "Diagonal locked to 1.", "Irreflexive also $2^{n^2-n}$."),
        ("Unit 1", "Symmetric Relations", "2^(n(n+1)/2)", "Diagonal + upper triangle free.", "Antisymmetric $= 2^n 3^{n(n-1)/2}$."),
        ("Unit 1", "Planar Edge Bound", "E ≤ 3V - 6", "Triangle-free planar: $E \\le 2V - 4$.", "Proves $K_5$ & $K_{3,3}$ non-planar."),
        ("Unit 1", "Chromatic K_n & Bipartite", "K_n = n; Bipartite = 2", "Odd cycle $C_{2k+1}$ needs 3 colors.", "Four Color Theorem: planar ≤ 4."),
        ("Unit 1", "Inclusion-Exclusion", "|A∪B| = |A| + |B| - |A∩B|", "Alternating signs for 3+ sets.", "Avoid double counting."),
        ("Unit 1", "Boolean Minterms vs Fns", "2^n Rows; 2^(2^n) Functions", "Each row flips 0 or 1 independently.", "2 vars → 16 functions."),
        ("Unit 1", "Implication Equivalence", "p → q ≡ ¬p ∨ q", "Contrapositive: $\\neg q \\to \\neg p$.", "Converse $q\\to p$ NOT equivalent!"),
        ("Unit 1", "PERT Expected Time", "(O + 4M + P) / 6", "Variance $= ((P-O)/6)^2$.", "Critical path has zero slack."),
        ("Unit 1", "LPP Duality", "Primal Max = Dual Min", "Strong duality at optimum.", "Min-cost equals max-shadow price."),
        ("Unit 1", "Handshake Lemma", "∑ deg(v) = 2E", "Always even sum ⇒ even # of odd-degree vertices.", "Euler circuit needs all even degrees."),
        ("Unit 1", "Euler Path vs Circuit", "Circuit: 0 Odd; Path: 0 or 2 Odd", "Connected graph only.", "Hamilton is NP-complete."),
        ("Unit 2", "2's Complement Range", "[-2^(n-1), 2^(n-1) - 1]", "Single zero representation.", "Overflow when carry-in ≠ carry-out of MSB."),
        ("Unit 2", "IEEE-754 Single (32-bit)", "1 Sign · 8 Exp (Bias 127) · 23 Mantissa", "Double: 1 · 11 (Bias 1023) · 52.", "Normalized implicit leading 1."),
        ("Unit 2", "Pipeline Speedup", "kn / (k + n - 1)", "Stalls reduce CPI efficiency.", "Hazards: Structural, Data, Control."),
        ("Unit 2", "Cache Tag/Index/Offset", "Offset=log2(Block), Index=log2(Sets)", "Tag = Addr - Index - Offset.", "Fully associative has 0 index bits."),
        ("Unit 2", "Write-Through vs Back", "Through = Always RAM; Back = Dirty Bit", "Write-back saves memory bandwidth.", "Needs dirty bit per line."),
        ("Unit 2", "DMA Advantage", "Bypasses CPU Per Word", "Transfers whole block via cycle stealing.", "Fastest bulk I/O."),
        ("Unit 2", "Flynn's 4 Classes", "SISD · SIMD · MISD · MIMD", "GPUs = SIMD/SIMT; Multicore = MIMD.", "Classic architecture classification."),
        ("Unit 2", "Amdahl's Law", "1 / ((1-P) + P/S)", "Sequential fraction caps max speedup.", "Doubling cores never beats $1/(1-P)$."),
        ("Unit 2", "RISC vs CISC", "RISC: Fixed Len, Load/Store, Many Regs", "CISC: Variable Len, Microcoded.", "RISC pipelines cleanly."),
        ("Unit 2", "Booth's Algorithm", "01→+M, 10→-M, 00/11→Shift Only", "Handles signed 2's complement multiply.", "Recodes runs of 1s."),
        ("Unit 2", "Little vs Big Endian", "Little = LSB Lowest Addr; Big = MSB", "Network byte order is Big-Endian.", "x86 is Little-Endian."),
        ("Unit 2", "Locality Principle", "Temporal (Time) & Spatial (Neighbors)", "Drives cache hit ratios > 95%.", "Loops = temporal; arrays = spatial."),
        ("Unit 2", "DRAM vs SRAM", "SRAM=Flip-Flop (Cache); DRAM=Cap (Refresh)", "DRAM is denser & cheaper.", "Needs periodic refresh."),
        ("Unit 2", "Hamming Parity Bits", "2^r ≥ m + r + 1", "Detects 2 errors, corrects 1 error (d_min=3).", "SEC-DED uses d_min=4."),
        ("Unit 3", "90° CCW Rotation", "(x, y) → (-y, x)", "90° CW: $(x,y) \\to (y,-x)$.", "180°: $(-x,-y)$."),
        ("Unit 3", "Cohen-Sutherland TBRL", "Top=8, Bottom=4, Right=2, Left=1", "AND≠0 reject; both 0000 accept.", "Clips against window bounds."),
        ("Unit 3", "Bresenham Speed", "Integer Add/Shift Only (No Float)", "No rounding or divide inside loop.", "Replaces DDA."),
        ("Unit 3", "Z-Buffer vs Painter", "Z-Buffer: Handles Cycles; Painter: Fails", "Depth buffer stores per-pixel z.", "Constant O(1) depth test."),
        ("Unit 3", "Bézier Convex Hull", "Stays Inside Control Polygon", "Interpolates start & end points only.", "Global shape change."),
        ("Unit 3", "Static vs Dynamic Scope", "Static = Compile Block; Dynamic = Call Stack", "Modern languages use lexical/static.", "C, Java, Python = static."),
        ("Unit 3", "Virtual Dispatch", "vptr → vtable at Runtime", "Enables subtype polymorphism.", "Constructor cannot be virtual in C++."),
        ("Unit 3", "SOLID Acronym", "SRP · OCP · LSP · ISP · DIP", "Five object-oriented design principles.", "Clean maintainable modules."),
        ("Unit 3", "Parameter Passing", "Value · Reference · Value-Result · Name", "Check aliasing side effects.", "Jensen's device uses call-by-name."),
        ("Unit 3", "Homogeneous Coords", "(x, y, 1) Lets Translation Be Matrix Mult", "Unifies translate, rotate, scale, shear.", "4×4 matrices in 3D."),
        ("Unit 3", "JVM Memory Areas", "Heap (Objects) · Stack (Frames) · Method Area", "Garbage collector manages Heap.", "Each thread owns its stack."),
        ("Unit 3", "Sutherland-Hodgman", "Clips Polygon Edge-by-Edge (L,R,B,T)", "Re-entrant pipeline across 4 borders.", "Handles concave via extra edges."),
        ("Unit 4", "B+ Tree Order", "pP + (p-1)K ≤ Block Size", "All data records sit at leaf level.", "Leaves linked for range scans."),
        ("Unit 4", "ACID Properties", "Atomicity · Consistency · Isolation · Durability", "WAL guarantees A & D.", "CC guarantees I."),
        ("Unit 4", "BCNF vs 3NF", "BCNF = Always Lossless; 3NF = Always Dep-Pres", "2-attribute tables always BCNF.", "Check candidate keys first."),
        ("Unit 4", "Strict 2PL Guarantee", "Holds X-Locks Until Commit", "Guarantees conflict serializable + cascadeless.", "Deadlock still possible!"),
        ("Unit 4", "Conflict Graph Check", "Acyclic = Conflict Serializable", "Topological order = equivalent serial order.", "Fast polynomial check."),
        ("Unit 4", "Thomas Write Rule", "Drop Stale Write (TS < W-TS)", "More concurrency than pure TO.", "Yields view-serializable schedules."),
        ("Unit 4", "ARIES 3 Phases", "Analysis → Redo → Undo", "Repeats history first, then rolls back losers.", "Uses LSN + checkpointing."),
        ("Unit 4", "SQL Evaluation Order", "FROM → WHERE → GROUP → HAVING → SELECT → ORDER", "WHERE filters rows; HAVING filters groups.", "Aliases unavailable in WHERE."),
        ("Unit 4", "Armstrong's 3 Axioms", "Reflexivity · Augmentation · Transitivity", "Sound and complete for FDs.", "Derives union, decomp, pseudotrans."),
        ("Unit 4", "Hash Load Factor", "α = Records / (Buckets × Capacity)", "Target ~0.7 for open addressing.", "Chaining tolerates α > 1."),
        ("Unit 4", "Apriori Principle", "Subset of Frequent Itemset Is Frequent", "Contrapositive prunes supersets early.", "Support & confidence metrics."),
        ("Unit 4", "Star vs Snowflake", "Star = Denormalized Fast; Snowflake = Normalized", "OLAP data warehouse schemas.", "Fact table + dimension tables."),
        ("Unit 4", "Natural vs Outer Join", "Natural Matches Same-Name; Outer Keeps Unmatched", "LEFT/RIGHT/FULL pad NULLs.", "Watch unintended common columns."),
        ("Unit 5", "SJF Optimality", "Shortest Burst First = Min Avg Wait", "Preemptive version = SRTF.", "Can cause starvation of long jobs."),
        ("Unit 5", "Belady's Anomaly", "More Frames → More Faults (FIFO!)", "Never affects stack algorithms (LRU/OPT).", "Classic page-replacement trap."),
        ("Unit 5", "TLB EMAT", "t_TLB + (2 - h) t_m", "Hit reads RAM once; miss reads twice.", "High hit rate > 95% essential."),
        ("Unit 5", "Banker's Need", "Need = Max - Allocation", "Find safe sequence where Need ≤ Work.", "Avoidance ≠ Prevention."),
        ("Unit 5", "Thrashing Cause", "Excess Degree of Multiprogramming", "Working set exceeds RAM frames.", "Fix: suspend processes / local replacement."),
        ("Unit 5", "Unix chmod Octal", "r=4, w=2, x=1 (Owner-Group-Other)", "755 = rwxr-xr-x; 644 = rw-r--r--.", "Sticky bit +t on /tmp."),
        ("Unit 5", "Inode Direct/Indirect", "12 Direct + Single + Double + Triple", "Allows huge sparse files with fast small reads.", "Metadata lives in inode, not name."),
        ("Unit 5", "Disk Scheduling", "SCAN = Elevator; C-SCAN = One-Way Reset", "SSTF minimizes local seek (starves edges).", "LOOK stops at last request."),
        ("Unit 5", "Mutex vs Semaphore", "Mutex = Ownership Binary; Sem = Signaling Counter", "Counting sem controls N resources.", "Binary sem can be released by another thread."),
        ("Unit 5", "Convoy Effect", "Long Job Blocks Short Jobs (FCFS)", "Spikes average waiting time.", "Solved by SJF / Round Robin."),
        ("Unit 5", "Internal vs External Frag", "Paging = Internal; Segmentation = External", "Compaction fixes external fragmentation.", "Last page half full on average."),
        ("Unit 5", "Fork Process Count", "n Consecutive fork() → 2^n Processes", "Total children created = 2^n - 1.", "Classic Unix MCQ."),
        ("Unit 6", "CMMI 5 Levels", "Initial → Managed → Defined → Quant → Optimizing", "I-M-D-Q-O.", "Level 5 = continuous improvement."),
        ("Unit 6", "Black vs White Box", "Black = Specs (BVA/Equiv); White = Code (Paths)", "Mutation testing tests the test suite.", "MC/DC required for avionics."),
        ("Unit 6", "Boundary Value Count", "4n + 1 Robust-Free; 6n + 1 Robust", "Tests min, min+, nom, max-, max.", "Catches off-by-one bugs."),
        ("Unit 6", "COCOMO Effort", "E = a × (KLOC)^b (Person-Months)", "Organic b=1.05; Semi=1.12; Embedded=1.20.", "Duration = c × E^d."),
        ("Unit 6", "ISO/IEC 25010", "8 Quality Characteristics (Reliability, Security, etc.)", "Replaces ISO 9126.", "Functional suitability leads."),
        ("Unit 6", "Spiral Model Key", "Risk Analysis Every Loop (Boehm)", "Iterative prototyping + waterfall.", "Best for high-risk large systems."),
        ("Unit 6", "Scrum Artifacts", "Product Backlog · Sprint Backlog · Increment", "Daily standup capped at 15 min.", "Fixed time-box sprint."),
        ("Unit 6", "Cyclomatic Paths", "V(G) = E - N + 2P = Predicates + 1", "Upper bound on basis test cases.", "Lower = simpler code."),
        ("Unit 6", "FP Baseline", "CAF = 0.65 + 0.01 × ∑Fi", "Range 0.65 to 1.35 across 14 GSCs.", "Language-independent metric."),
        ("Unit 6", "Regression vs Smoke", "Smoke = Build Alive; Regression = No Old Breaks", "Run smoke first, regression after fixes.", "Automated CI staple."),
        ("Unit 7", "1-Based Heap Indices", "Parent=i/2, Left=2i, Right=2i+1", "0-based shifts to (i-1)/2, 2i+1, 2i+2.", "Build-Heap takes $O(n)$, NOT $O(n\\log n)$!"),
        ("Unit 7", "AVL Min Nodes", "N(h) = N(h-1) + N(h-2) + 1", "Balance factor ∈ {-1, 0, +1}.", "Height strictly $O(\\log n)$."),
        ("Unit 7", "Stable Sorts", "Merge · Insertion · Bubble · Counting · Radix", "Unstable: Quick, Heap, Selection.", "Stability preserves equal-key order."),
        ("Unit 7", "Dijkstra Limit", "Non-Negative Weights Only", "Greedy settles vertex permanently.", "Use Bellman-Ford for negative weights."),
        ("Unit 7", "Floyd-Warshall", "Θ(V³) All-Pairs DP", "Negative diagonal detects negative cycle.", "k-loop MUST be outermost!"),
        ("Unit 7", "Kruskal vs Prim", "Kruskal = Edge Sort + DSU; Prim = Grow Tree", "Both yield MST in greedy fashion.", "Kruskal excels on sparse graphs."),
        ("Unit 7", "P vs NP vs NPC", "NPC = NP ∩ NP-Hard", "Polynomial reduction A ≤p B transfers hardness.", "3-SAT is canonical NPC (Cook-Levin)."),
        ("Unit 7", "KMP Prefix Time", "O(n + m) Worst Case", "LPS array avoids backtracking text pointer.", "Optimal exact string match."),
        ("Unit 7", "Strassen Matrix", "7 Mults → O(n^2.81)", "Beats naive $O(n^3)$.", "Master Theorem $a=7, b=2$."),
        ("Unit 7", "0/1 vs Fractional Knap", "Fractional = Greedy; 0/1 = DP (Pseudo-Poly)", "0/1 is NP-complete in binary size.", "Ratio value/weight works only when divisible."),
        ("Unit 8", "Mod-k DFA States", "Exactly k States", "δ(r, b) = (2r + b) mod k.", "Remainder 0 is start & accept."),
        ("Unit 8", "Product DFA Bound", "m × n States", "Used for $L_1 \\cap L_2$ and $L_1 \\cup L_2$.", "Tight worst-case bound."),
        ("Unit 8", "Chomsky Order", "Reg(3) ⊂ CFL(2) ⊂ CSL(1) ⊂ RE(0)", "Automata: FA ⊂ PDA ⊂ LBA ⊂ TM.", "Strict inclusions."),
        ("Unit 8", "Rice's Theorem", "All Non-Trivial Semantic TM Props Undecidable", "e.g., Is L(M) empty? Regular? Finite?", "Syntax checks stay decidable."),
        ("Unit 8", "PCP Unary", "General Undecidable; Unary Decidable", "String-matching tile puzzle.", "Reduces from Halting Problem."),
        ("Unit 8", "LL(1) Bans Left Recursion", "Eliminate A → Aα Before Parsing", "Also left-factor common prefixes.", "FIRST & FOLLOW build table."),
        ("Unit 8", "S- vs L-Attributed", "S = Synth Only; L = Synth + Left Inherited", "S works bottom-up (LR); L works top-down (LL).", "Check attribute dependency edges."),
        ("Unit 8", "Pumping Lemma Use", "Only DISPROVES Regularity / CFL", "Cannot prove a language IS regular.", "Always adversary picks p, you pick w."),
        ("Unit 8", "Myhill-Nerode", "Distinguishable Classes = Min DFA States", "Necessary & sufficient for regularity.", "Exact minimization proof."),
        ("Unit 8", "Register Allocation", "Graph Coloring (Chaitin)", "Interference graph vertices = live variables.", "k colors = k registers."),
        ("Unit 9", "Nyquist vs Shannon", "Nyquist = 2B log2(L); Shannon = B log2(1+S/N)", "Take MIN of both in practice!", "Linear S/N only."),
        ("Unit 9", "Flow Control η", "min(1, W / (1 + 2a))", "a = Propagation / Transmission.", "SR needs $W \\le 2^{k-1}$; GBN needs $W \\le 2^k - 1$."),
        ("Unit 9", "Hamming d_min", "Detect = d-1; Correct = floor((d-1)/2)", "d=3 corrects 1 bit or detects 2.", "Parity checks XOR."),
        ("Unit 9", "ALOHA Throughput", "Pure = 18.4% (1/2e); Slotted = 36.8% (1/e)", "Double vulnerable time in pure ALOHA.", "CSMA/CD requires $L/R \\ge 2 T_p$."),
        ("Unit 9", "IPv4 Class Ranges", "A:0–127 · B:128–191 · C:192–223", "Private: 10/8, 172.16/12, 192.168/16.", "Loopback = 127.0.0.1."),
        ("Unit 9", "RIP vs OSPF vs BGP", "RIP=Bellman-Ford · OSPF=Dijkstra · BGP=Path Vector", "Max RIP hops = 15 (16 = ∞).", "BGP runs inter-AS over TCP 179."),
        ("Unit 9", "Standard Ports", "HTTP=80, HTTPS=443, DNS=53, SSH=22, SMTP=25", "DNS uses UDP (queries) + TCP (zone/large).", "NTP=123."),
        ("Unit 9", "RSA Key Math", "n=pq; φ(n)=(p-1)(q-1); ed ≡ 1 (mod φ)", "Public (e,n), Private (d,n).", "Relies on integer factoring hardness."),
        ("Unit 9", "Diffie-Hellman", "Shared Secret g^(ab) mod p", "Discrete log hardness; vulnerable to MITM w/o auth.", "Combine with signatures (TLS)."),
        ("Unit 9", "TCP 3-Way Handshake", "SYN → SYN-ACK → ACK", "Teardown uses FIN/ACK (4-way).", "Reliable ordered byte stream."),
        ("Unit 10", "A* Admissible vs Consistent", "Consistent ⇒ Admissible (Monotone)", "Triangle inequality $h(n) \\le c(n,n')+h(n')$.", "Admissible never overestimates goal."),
        ("Unit 10", "IDS Memory Win", "Complete + Optimal Like BFS With O(bd) Space!", "Re-explores shallow levels (small overhead).", "Best uninformed search."),
        ("Unit 10", "Bayes Base-Rate Trap", "P(D|+) ≠ P(+|D)", "Low prior prevalence inflates false positive share.", "Always compute full marginal P(+)."),
        ("Unit 10", "XOR Needs Hidden Layer", "Single Perceptron = Linearly Separable Only", "Cannot solve XOR (Minsky-Papert).", "MLP with ReLU/sigmoid solves XOR."),
        ("Unit 10", "Backprop Chain Rule", "∂L/∂w Flows Backward Layer by Layer", "Vanishing gradient with sigmoid → use ReLU.", "Residual skips fix deep nets."),
        ("Unit 10", "Attention Formula", "softmax(Q K^T / √d_k) V", "Scale by $\\sqrt{d_k}$ to stop softmax saturation.", "Transformer core."),
        ("Unit 10", "Q-Learning Update", "Q ← Q + α [r + γ max Q' - Q]", "Off-policy TD control.", "SARSA is on-policy."),
        ("Unit 10", "SVM Margin Trick", "Maximize 2 / ||w|| With Kernel Trick", "Kernels compute inner products in high-D implicitly.", "RBF, Polynomial, Linear."),
        ("Unit 10", "Genetic Operators", "Selection → Crossover → Mutation", "Balances exploration vs exploitation.", "Elitism retains best genome."),
        ("Unit 10", "Precision vs Recall", "Prec = TP/(TP+FP); Rec = TP/(TP+FN)", "F1 = harmonic mean $2PR/(P+R)$.", "Imbalanced data favors PR/F1 over accuracy."),
    ]
    for u, title, hook, exp, tip in extra_cs:
        if len(out) >= 155: break
        out.append({"id": f"cs-mn-{idx:03d}", "subject": SUBJECT, "unit": u, "title": title, "hook": hook, "expansion": exp, "exam_tip": tip, "tags": ["exam-hook", u.lower().replace(" ", "")]})
        idx += 1

    # Add 25 more distinct CS hooks so count reaches 155 cleanly
    extra_cs2 = [
        ("Unit 1", "Lattice Requirement", "Every Pair Has Unique LUB & GLB", "Poset with join & meet.", "Boolean algebra = complemented distributive lattice."),
        ("Unit 1", "Lagrange Group Order", "|H| Divides |G|", "Order of subgroup divides finite group.", "Prime-order groups are cyclic."),
        ("Unit 2", "MIPS Formula", "Clock / (CPI × 10⁶)", "Millions of instructions per second.", "Lower CPI + higher IPC = faster."),
        ("Unit 2", "Little's Law", "L = λ W", "Avg items = arrival rate × avg time.", "Queues & CPU pipelines."),
        ("Unit 3", "Heap vs Stack Alloc", "Stack = LIFO Auto Fast; Heap = Dynamic Manual/GC", "Stack overflow on unbounded recursion.", "Fragmentation lives in Heap."),
        ("Unit 3", "Tail Recursion", "Recursive Call Is Final Action", "Compiler optimizes to O(1) stack loop.", "Functional language staple."),
        ("Unit 4", "OLTP vs OLAP", "OLTP = Many Short Tx; OLAP = Few Heavy Aggregations", "Row store vs column store.", "Data warehouses use OLAP."),
        ("Unit 4", "k-Means Loop", "Assign Nearest Centroid → Recompute Mean", "Minimizes WCSS (elbow method for k).", "Converges to local optimum."),
        ("Unit 5", "Zombie vs Orphan", "Zombie = Exited, Unreaped; Orphan = Parent Died", "init/systemd adopts orphans.", "wait() reaps zombies."),
        ("Unit 5", "Inverted Page Table", "One Entry Per Physical Frame", "Saves RAM on 64-bit address spaces.", "Needs hash lookup."),
        ("Unit 6", "Alpha vs Beta Test", "Alpha = Developer Site; Beta = Real Users", "Both acceptance testing stages.", "Find UX & edge flaws."),
        ("Unit 6", "MTBF Formula", "MTBF = MTTF + MTTR", "Availability = MTTF / (MTTF + MTTR).", "Higher MTTR drops availability."),
        ("Unit 7", "Topological Sort", "DAG Only (Kahn BFS or DFS Finish Order)", "Cycle detection bonus.", "O(V + E) linear time."),
        ("Unit 7", "Tarjan / Kosaraju", "O(V + E) Strongly Connected Components", "Condensation graph is a DAG.", "2-SAT solves via SCC."),
        ("Unit 8", "Eliminating ε-Transitions", "Preserves Language, Keeps Same State Count", "Watch new accepting states.", "Part of NFA→DFA."),
        ("Unit 8", "Peephole Optimization", "Local Sliding Window on Target Code", "Removes redundant load/store & jumps.", "Final optimizer pass."),
        ("Unit 9", "VLAN Tagging", "IEEE 802.1Q (4-Byte Header)", "Segments broadcast domains at Layer 2.", "Trunk links carry multi-VLAN."),
        ("Unit 9", "NAT Translation", "Maps Private IPv4 → Shared Public IP", "PAT tracks TCP/UDP port numbers.", "Mitigates IPv4 exhaustion."),
        ("Unit 9", "ARP vs RARP/DHCP", "ARP: IP → MAC (Broadcast Req, Unicast Rep)", "DHCP assigns IP dynamically (DORA).", "Layer 2/3 bridge."),
        ("Unit 10", "Resolution Refutation", "Add ¬Query, Derive Empty Clause □", "Sound & complete for FOL (with unification).", "CNF conversion first."),
        ("Unit 10", "Minimax Complexity", "Time O(b^m); Space O(bm)", "Depth-first implementation.", "Zero-sum 2-player games."),
        ("Unit 10", "CSP Heuristics", "MRV (Fail First) + LCV (Succeed Most)", "Paired with Forward Checking / AC-3.", "Slashes backtracking."),
        ("Unit 10", "Decision Tree Gain", "IG = H(parent) - ∑ (n_i/n) H(child_i)", "ID3 uses IG; C4.5 uses Gain Ratio; CART uses Gini.", "Greedy top-down split."),
        ("Unit 10", "Bias-Variance", "Underfit = High Bias; Overfit = High Variance", "Regularization (L1/L2/Dropout) tames variance.", "Bagging cuts variance; boosting cuts bias."),
        ("Unit 10", "Mamdani vs Sugeno", "Mamdani = Fuzzy Output; Sugeno = Linear/Const Output", "Mamdani uses centroid defuzzification.", "Sugeno suits adaptive neuro-fuzzy."),
    ]
    for u, title, hook, exp, tip in extra_cs2:
        if len(out) >= 155: break
        out.append({"id": f"cs-mn-{idx:03d}", "subject": SUBJECT, "unit": u, "title": title, "hook": hook, "expansion": exp, "exam_tip": tip, "tags": ["exam-hook", u.lower().replace(" ", "")]})
        idx += 1
    assert len(out) >= 150, f"Only {len(out)} CS mnemonics!"
    return out


def make_cheatsheets():
    return [
        {
            "id": "cs-cs-01", "subject": SUBJECT, "number": 1,
            "title_en": "Discrete Math, Architecture & Graphics",
            "title_hi": "विविक्त गणित, स्थापत्य एवं ग्राफिक्स",
            "subtitle": "UGC NET CS (Code 87) — A4 Print Reference Sheet 1/4",
            "sections": [
                {"heading": "Discrete Structures", "rows": [
                    ["Euler Planar", "$V - E + F = 2$", "Max edges $3V - 6$"],
                    ["Cayley Trees", "$T(K_n) = n^{n-2}$", "Labeled spanning trees"],
                    ["Pigeonhole", "$n = k(m-1)+1$", "Min for $\\ge m$ in 1 bin"],
                    ["Relations on n", "Refl $2^{n^2-n}$; Sym $2^{n(n+1)/2}$", "Antisym $2^n 3^{n(n-1)/2}$"],
                ]},
                {"heading": "Architecture & Graphics", "rows": [
                    ["Cache EMAT", "$t_c + (1-h)t_m$", "Tag = Addr - Set - Offset"],
                    ["Pipeline Speedup", "$kn/(k+n-1)$", "Ideal uniform $k$ stages"],
                    ["2's Complement", "$[-2^{n-1}, 2^{n-1}-1]$", "IEEE-754 bias 127 / 1023"],
                    ["90° CCW / Clip", "$(x,y)\\to(-y,x)$", "Cohen-Sutherland TBRL"],
                ]},
            ],
        },
        {
            "id": "cs-cs-02", "subject": SUBJECT, "number": 2,
            "title_en": "DBMS, Operating Systems & Software Engineering",
            "title_hi": "डेटाबेस, ऑपरेटिंग सिस्टम एवं सॉफ्टवेयर अभियांत्रिकी",
            "subtitle": "UGC NET CS (Code 87) — A4 Print Reference Sheet 2/4",
            "sections": [
                {"heading": "DBMS & OS Core", "rows": [
                    ["B+ Tree Order", "$pP + (p-1)K \\le B$", "Internal node capacity"],
                    ["3NF vs BCNF", "3NF: dep-pres · BCNF: superkey", "Strict 2PL: cascadeless"],
                    ["TLB EMAT", "$t_{\\text{TLB}}+(2-h)t_m$", "Belady in FIFO only"],
                    ["Deadlock / Need", "Mutual · Hold · No-Preempt · Circular", "Need = Max - Alloc"],
                ]},
                {"heading": "Software Engineering", "rows": [
                    ["Cyclomatic", "$V(G)=E-N+2P$", "Basis test upper bound"],
                    ["Function Point", "$\\text{UFP}(0.65+0.01\\sum F_i)$", "14 GSCs"],
                    ["Cohesion (Best→Worst)", "Func>Seq>Comm>Proc>Temp>Log>Coinc", "Coupling: Data best"],
                    ["CMMI Levels", "Init → Managed → Defined → Quant → Opt", "5 maturity levels"],
                ]},
            ],
        },
        {
            "id": "cs-cs-03", "subject": SUBJECT, "number": 3,
            "title_en": "Algorithms, Data Structures & TOC/Compilers",
            "title_hi": "कलनविधि, डेटा संरचनाएँ एवं कम्पाइलर",
            "subtitle": "UGC NET CS (Code 87) — A4 Print Reference Sheet 3/4",
            "sections": [
                {"heading": "Algorithms & Structures", "rows": [
                    ["Master Theorem", "Compare $\\log_b a$ vs $d$", "Tie multiplies by $\\log n$"],
                    ["1-Based Heap", "Parent $i/2$, Left $2i$, Right $2i+1$", "Build-Heap $O(n)$"],
                    ["AVL Min Nodes", "$N(h)=N(h-1)+N(h-2)+1$", "Balance $\\in\\{-1,0,+1\\}$"],
                    ["Shortest Paths", "Dijkstra $O((V+E)\\log V)$", "Bellman-Ford $O(VE)$; FW $O(V^3)$"],
                ]},
                {"heading": "TOC & Compilers", "rows": [
                    ["Chomsky Hierarchy", "Reg ⊂ CFL ⊂ CSL ⊂ RE", "FA ⊂ PDA ⊂ LBA ⊂ TM"],
                    ["CFL Closure Trap", "NOT closed: ∩, complement", "DCFL closed: complement"],
                    ["LR Hierarchy", "LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1)", "LALR merges cores"],
                    ["Mod-k / Product", "$k$ states / $mn$ states", "Rice: semantic undecidable"],
                ]},
            ],
        },
        {
            "id": "cs-cs-04", "subject": SUBJECT, "number": 4,
            "title_en": "Computer Networks, Security & AI/ML",
            "title_hi": "कम्प्यूटर नेटवर्क, सुरक्षा एवं कृत्रिम बुद्धिमत्ता",
            "subtitle": "UGC NET CS (Code 87) — A4 Print Reference Sheet 4/4",
            "sections": [
                {"heading": "Networking & Cryptography", "rows": [
                    ["Shannon / Nyquist", "$B\\log_2(1+S/N)$ / $2B\\log_2 L$", "Linear S/N ratio"],
                    ["Flow Efficiency", "$\\min(1, W/(1+2a))$", "Stop-and-Wait: $W=1$"],
                    ["CIDR / RSA", "Hosts $2^{32-p}-2$", "$\\phi(pq)=(p-1)(q-1)$"],
                    ["OSI 7 Layers", "Phys · Link · Net · Trans · Sess · Pres · App", "PDUs b-f-p-s-d"],
                ]},
                {"heading": "AI, Soft Computing & ML", "rows": [
                    ["Alpha-Beta", "Best $O(b^{d/2})$ vs Minimax $O(b^d)$", "Doubles depth"],
                    ["CNN Output", "$\\lfloor(W-K+2P)/S\\rfloor+1$", "Add $2P$ & $+1$"],
                    ["Fuzzy Operators", "OR=max · AND=min · NOT=$1-\\mu$", "Zadeh standard"],
                    ["Bayes Posterior", "$P(D|+)=\\frac{P(+|D)P(D)}{P(+)}$", "Watch base-rate trap"],
                ]},
            ],
        },
    ]


def main():
    b = BankBuilder(SUBJECT, TRACK, seed=202612303)
    build_unit1(b)
    build_unit2(b)
    build_unit3(b)
    build_unit4(b)
    build_unit5(b)
    build_unit6(b)
    build_unit7(b)
    build_unit8(b)
    build_unit9(b)
    build_unit10(b)
    guides = make_study_guides()
    mnemonics = make_mnemonics()
    cheatsheets = make_cheatsheets()
    manifest = b.write_all(
        title_en="Computer Science & Applications (UGC NET Code 87)",
        title_hi="कम्प्यूटर विज्ञान (UGC NET Code 87)",
        title_sa="सङ्गणक-विज्ञानम् (UGC NET Code 87)",
        exam_name="UGC NET Code 87 Computer Science & Applications",
        units_meta=UNITS,
        study_guides=guides,
        mnemonics=mnemonics,
        cheatsheets=cheatsheets,
        unit_caps=TARGETS,
    )
    print(f"[OK] Computer Science bank built: {manifest['total_questions']} Qs, {len(guides)} guides, {len(mnemonics)} mnemonics, {len(cheatsheets)} cheat sheets, {manifest['total_bytes']/(1024*1024):.2f} MB")
    for u in manifest["units"]:
        print(f"   U{u['number']:02d}: {u['question_count']} Qs ({u['bytes']/1024:.1f} KB) — {u['title_en']}")


if __name__ == "__main__":
    main()
