#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Build 5,000 verified CSIR-UGC NET Physical Sciences questions across 9 units,
plus 9 unit study guides, 153 high-yield mnemonics, and 4 A4 print cheat sheets."""

import cmath
import math
from fractions import Fraction
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from subject_pack_utils import BankBuilder, nfc

SUBJECT = "physics"
TRACK = "csir-net-physics"

UNITS = [
    {"number": 1, "title_en": "Mathematical Methods of Physics", "title_hi": "भौतिकी की गणितीय विधियाँ", "title_sa": "भौतिक्याः गणितीय-विधयः", "subtopics": ["Vector Calculus & Curvilinear Coordinates", "Linear Algebra & Matrices", "Complex Analysis & Residues", "Special Functions & PDEs", "Fourier/Laplace Transforms & Green's Functions", "Probability, Group Theory & Numerical Methods"]},
    {"number": 2, "title_en": "Classical Mechanics", "title_hi": "चिरसम्मत यांत्रिकी", "title_sa": "चिरसम्मत-यान्त्रिकी", "subtopics": ["Lagrangian & Hamiltonian Dynamics", "Central Force & Scattering", "Small Oscillations & Normal Modes", "Rigid Body Dynamics & Inertia Tensor", "Canonical Transformations & Poisson Brackets", "Special Theory of Relativity"]},
    {"number": 3, "title_en": "Electromagnetic Theory", "title_hi": "विद्युतचुम्बकीय सिद्धान्त", "title_sa": "विद्युत्चुम्बकीय-सिद्धान्तः", "subtopics": ["Electrostatics & Method of Images", "Magnetostatics & Multipoles", "Maxwell Equations & Poynting Theorem", "EM Waves, Dielectrics, Conductors & Fresnel", "Waveguides & Cavities", "Retarded Potentials, Radiation & Covariant EM"]},
    {"number": 4, "title_en": "Quantum Mechanics", "title_hi": "क्वांटम यांत्रिकी", "title_sa": "क्वाण्टम-यान्त्रिकी", "subtopics": ["1D Potentials & Tunneling", "Harmonic Oscillator & Ladder Operators", "Hydrogen Atom & Central Potentials", "Angular Momentum, Spin & Clebsch-Gordan", "Perturbation Theory, Variational & WKB", "Scattering, Identical Particles & Dirac/KG"]},
    {"number": 5, "title_en": "Thermodynamic & Statistical Physics", "title_hi": "ऊष्मागतिकी एवं सांख्यिकीय भौतिकी", "title_sa": "ऊष्मागतिकी सांख्यिकीय-भौतिकी च", "subtopics": ["Thermodynamic Potentials & Maxwell Relations", "Phase Transitions & Clausius-Clapeyron", "Microcanonical/Canonical/Grand Canonical Ensembles", "Quantum Statistics (BE, FD, Blackbody)", "Ising Model & Mean-Field Theory", "Brownian Motion & Random Walk"]},
    {"number": 6, "title_en": "Electronics & Experimental Methods", "title_hi": "इलेक्ट्रॉनिकी एवं प्रायोगिक विधियाँ", "title_sa": "विद्युदणु-विज्ञानं प्रायोगिक-विधयश्च", "subtopics": ["Semiconductors, Diodes & Zener", "BJT, JFET & MOSFET Amplifiers", "Op-Amp Circuits & Oscillators", "Digital Electronics, K-Maps & Sequential Logic", "ADC/DAC, 555 Timer & 8085", "Transducers, Lock-in & Error Analysis"]},
    {"number": 7, "title_en": "Atomic & Molecular Physics", "title_hi": "परमाण्वीय एवं आण्विक भौतिकी", "title_sa": "परमाण्वीय-आण्विक-भौतिकी", "subtopics": ["LS/jj Coupling & Spectroscopic Terms", "Zeeman & Paschen-Back Effects", "X-Ray Spectra & Auger Effect", "Rotational, Vibrational & Raman Spectra", "Electronic Spectra, Franck-Condon & NMR/ESR", "Lasers & Einstein A/B Coefficients"]},
    {"number": 8, "title_en": "Condensed Matter Physics", "title_hi": "संघनित पदार्थ भौतिकी", "title_sa": "संघनित-पदार्थ-भौतिकी", "subtopics": ["Crystal Structure, Miller Indices & Reciprocal Lattice", "Bragg/Laue Diffraction & Structure Factor", "Phonons, Einstein & Debye Specific Heat", "Free Electron Gas, Band Theory & Hall Effect", "Magnetism & Curie-Weiss", "Superconductivity, BCS & Josephson"]},
    {"number": 9, "title_en": "Nuclear & Particle Physics", "title_hi": "नाभिकीय एवं कण भौतिकी", "title_sa": "नाभिकीय-कण-भौतिकी", "subtopics": ["SEMF & Binding Energy", "Nuclear Shell Model & Magic Numbers", "Alpha, Beta & Gamma Decay", "Nuclear Reactions & Q-Value", "Detectors & Fission/Fusion", "Quark Model, Conservation Laws & Feynman Vertices"]},
]

# Unit targets sum to EXACTLY 5,000
TARGETS = {1: 556, 2: 556, 3: 556, 4: 556, 5: 556, 6: 555, 7: 555, 8: 555, 9: 555}
assert sum(TARGETS.values()) == 5000

REF = {
    1: "Arfken, Weber & Harris — Mathematical Methods for Physicists",
    2: "Goldstein, Poole & Safko — Classical Mechanics",
    3: "Griffiths — Introduction to Electrodynamics",
    4: "Sakurai / Griffiths — Quantum Mechanics",
    5: "Pathria & Beale — Statistical Mechanics",
    6: "Boylestad / Sedra & Smith — Electronic Devices & Circuits",
    7: "Banwell & McCash — Fundamentals of Molecular Spectroscopy",
    8: "Kittel / Ashcroft & Mermin — Solid State Physics",
    9: "Krane / Halzen & Martin — Nuclear & Particle Physics",
}

def fmt(x: float, dec: int = 3) -> str:
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.{dec}f}".rstrip("0").rstrip(".")


def build_unit1(b: BankBuilder):
    U = 1
    T = UNITS[U - 1]["title_en"]
    # Curated conceptual & assertion-reason/match items
    concepts = [
        ("Vector Calculus", "Part B", 2, "mcq", "For any twice continuously differentiable vector field $\\mathbf{A}$, the identity $\\nabla \\cdot (\\nabla \\times \\mathbf{A})$ equals:", "$0$", ["$\\nabla^2 \\mathbf{A}$", "$\\nabla(\\nabla \\cdot \\mathbf{A})$", "$-\\nabla^2 \\mathbf{A}$"], "By symmetry of mixed partial derivatives contracted with the antisymmetric Levi-Civita tensor $\\epsilon_{ijk}$, the divergence of a curl identically vanishes.", "Div-Curl = Zero: 'No source in a pure swirl.'", "Do not confuse with $\\nabla \\times (\\nabla \\times \\mathbf{A}) = \\nabla(\\nabla \\cdot \\mathbf{A}) - \\nabla^2 \\mathbf{A}$.", "$\\nabla \\cdot (\\nabla \\times \\mathbf{A}) = 0$", "Ch. 3"),
        ("Vector Calculus", "Part B", 2, "mcq", "For a scalar field $\\phi$ of class $C^2$, $\\nabla \\times (\\nabla \\phi)$ equals:", "$\\mathbf{0}$", ["$\\nabla^2 \\phi$", "$\\phi\\,\\nabla\\phi$", "$\\mathbf{\\hat{n}}\\,|\\nabla\\phi|$"], "A conservative gradient field is irrotational; its curl vanishes identically because $\\epsilon_{ijk}\\partial_j\\partial_k\\phi = 0$.", "Curl-Grad = Zero: 'A smooth hill has no whirlpool.'", "Non-zero only around singularities (e.g. magnetic monopole line or vortex core).", "$\\nabla \\times (\\nabla \\phi) = \\mathbf{0}$", "Ch. 3"),
        ("Complex Analysis", "Part B", 2, "mcq", "The Cauchy-Riemann equations in Cartesian coordinates for $f(z)=u(x,y)+iv(x,y)$ are:", "$\\frac{\\partial u}{\\partial x}=\\frac{\\partial v}{\\partial y}$ and $\\frac{\\partial u}{\\partial y}=-\\frac{\\partial v}{\\partial x}$", ["$\\frac{\\partial u}{\\partial x}=-\\frac{\\partial v}{\\partial y}$ and $\\frac{\\partial u}{\\partial y}=\\frac{\\partial v}{\\partial x}$", "$\\frac{\\partial u}{\\partial x}=\\frac{\\partial u}{\\partial y}$ and $\\frac{\\partial v}{\\partial x}=\\frac{\\partial v}{\\partial y}$", "$\\frac{\\partial u}{\\partial x}=\\frac{\\partial v}{\\partial x}$ and $\\frac{\\partial u}{\\partial y}=\\frac{\\partial v}{\\partial y}$"], "Requiring the complex derivative $\\lim_{\\Delta z \\to 0} \\Delta f / \\Delta z$ to be identical along real and imaginary axes yields $u_x = v_y$ and $u_y = -v_x$.", "CR sign: 'u-x equals v-y; swap indices and flip ONE sign.'", "CR equations are necessary; continuity of first partials makes them sufficient for analyticity.", "$u_x=v_y,\\; u_y=-v_x$", "Ch. 11"),
        ("Linear Algebra", "Part B", 2, "mcq", "All eigenvalues of a Hermitian matrix $H = H^\\dagger$ are:", "Always strictly real, and eigenvectors for distinct eigenvalues are orthogonal", ["Purely imaginary", "Of unit modulus $|\\lambda|=1$", "Necessarily positive definite"], "Taking $\\langle v|H|v\\rangle = \\lambda\\langle v|v\\rangle$ and its conjugate shows $\\lambda = \\lambda^*$. For distinct $\\lambda_1,\\lambda_2$, $(\\lambda_1-\\lambda_2)\\langle v_1|v_2\\rangle = 0$.", "H-U-O: Hermitian→Real, Unitary→Unit circle, Orthogonal→Unit circle real entries.", "A Hermitian matrix need NOT be positive definite; eigenvalues may be negative or zero.", "$H=H^\\dagger \\implies \\lambda \\in \\mathbb{R}$", "Ch. 6"),
        ("Linear Algebra", "Part C", 3, "mcq", "The Cayley-Hamilton theorem states that every square matrix $A$ satisfies:", "Its own characteristic polynomial equation $p(A)=0$", ["Only its minimal polynomial with multiplicity 1", "$A + A^\\dagger = \\mathrm{Tr}(A)I$", "$\\det(A)A = \\mathrm{Tr}(A)I$"], "If $p(\\lambda)=\\det(A-\\lambda I)=0$, substituting $\\lambda \\to A$ yields the zero matrix, enabling rapid computation of $A^{-1}$ and matrix powers.", "Cayley-Hamilton: 'A matrix eats its own characteristic polynomial.'", "Characteristic polynomial gives an annihilating polynomial; minimal polynomial divides it.", "$p(A)=0$", "Ch. 6"),
        ("Special Functions", "Part B", 2, "mcq", "The orthogonality relation for Legendre polynomials $P_n(x)$ on $[-1,1]$ is:", "$\\int_{-1}^{1} P_m(x) P_n(x)\\,dx = \\frac{2}{2n+1}\\delta_{mn}$", ["$\\int_{-1}^{1} P_m(x) P_n(x)\\,dx = \\frac{1}{n+1}\\delta_{mn}$", "$\\int_{-1}^{1} P_m(x) P_n(x)\\,dx = 2n\\,\\delta_{mn}$", "$\\int_{-1}^{1} P_m(x) P_n(x)\\,dx = \\sqrt{\\pi}\\,2^n n!\\,\\delta_{mn}$"], "By Rodrigues' formula and integration by parts $n$ times, the squared norm of $P_n$ on $[-1,1]$ evaluates to $2/(2n+1)$.", "Legendre norm: '2 over odd integer 2n+1.'", "Check $n=0$: $P_0(x)=1 \\implies \\int_{-1}^1 1\\,dx = 2 = 2/(2\\cdot 0 + 1)$.", "$\\|P_n\\|^2 = \\frac{2}{2n+1}$", "Ch. 15"),
        ("Special Functions", "Part B", 2, "mcq", "The generating function for Hermite polynomials $H_n(x)$ is:", "$e^{2xt - t^2} = \\sum_{n=0}^{\\infty} \\frac{H_n(x)}{n!} t^n$", ["$(1 - 2xt + t^2)^{-1/2} = \\sum P_n(x) t^n$", "$e^{x(t-1/t)/2} = \\sum J_n(x) t^n$", "$\\frac{e^{-xt/(1-t)}}{1-t} = \\sum L_n(x) t^n$"], "Completing the square in $e^{-(x-t)^2} = e^{-x^2}e^{2xt-t^2}$ directly connects Hermite polynomials to the quantum harmonic oscillator.", "Hermite: '2xt - t^2' (double product minus square).", "Do not confuse with Laguerre (hydrogen radial) or Legendre (multipole).", "$e^{2xt-t^2}=\\sum \\frac{H_n(x)}{n!}t^n$", "Ch. 18"),
        ("Group Theory", "Part C", 3, "mcq", "The Lie algebra commutation relation of the $SU(2)$ generators $J_i$ (with $\\hbar=1$) is:", "$[J_i, J_j] = i\\epsilon_{ijk} J_k$", ["$[J_i, J_j] = \\delta_{ij}$", "$\\{J_i, J_j\\} = i\\epsilon_{ijk} J_k$", "$[J_i, J_j] = -\\epsilon_{ijk} J_k$"], "$SU(2)$ is the simply connected double cover of $SO(3)$ with identical local Lie algebra $[J_i, J_j] = i\\epsilon_{ijk}J_k$.", "SU(2) covers SO(3) 2-to-1 (spinor sign flip under $2\\pi$).", "The anticommutator for Pauli matrices is $\\{\\sigma_i,\\sigma_j\\}=2\\delta_{ij}I$, not $\\epsilon_{ijk}$.", "$[J_i, J_j]=i\\epsilon_{ijk}J_k$", "Ch. 17"),
        ("Probability", "Part B", 2, "mcq", "For a Poisson distribution with mean $\\lambda$, the ratio of variance to mean is:", "$1$", ["$\\lambda$", "$1/\\lambda$", "$\\lambda^2$"], "A Poisson random variable satisfies $\\mu = \\lambda$ and $\\sigma^2 = \\lambda$, giving a Fano factor $\\sigma^2/\\mu = 1$.", "Poisson = Parity of mean and variance ($\\mu = \\sigma^2 = \\lambda$).", "For Binomial, variance $= np(1-p) < np$ (sub-Poissonian).", "$\\sigma^2 = \\mu = \\lambda$", "Ch. 23"),
        ("Fourier Transforms", "Part C", 3, "mcq", "By the convolution theorem, the Fourier transform of $(f * g)(x)$ is proportional to:", "The pointwise product $\\hat{f}(k)\\hat{g}(k)$", ["The convolution $(\\hat{f} * \\hat{g})(k)$", "The ratio $\\hat{f}(k)/\\hat{g}(k)$", "The derivative $\\hat{f}'(k)+\\hat{g}'(k)$"], "Convolution in real space turns into simple algebraic multiplication in $k$-space (with convention factor $\\sqrt{2\\pi}$ in unitary normalization).", "Conv ↔ Mult duality: real-space smear = k-space filter.", "Watch unitary vs non-unitary normalization factors of $\\sqrt{2\\pi}$ in Part C.", "$\\mathcal{F}[f*g] \\propto \\hat{f}(k)\\hat{g}(k)$", "Ch. 20"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["concept", st.lower().split()[0]])

    # Rich match-list & assertion-reason items
    b.add_q(
        U, T, "Special Functions", "Part C", 3, "match_list",
        "Match each orthogonal polynomial / function in List I with its generating weight function in List II:",
        "A-3, B-1, C-4, D-2",
        ["A-1, B-3, C-2, D-4", "A-3, B-4, C-1, D-2", "A-2, B-1, C-4, D-3"],
        "Hermite has Gaussian weight $e^{-x^2}$ on $(-\\infty,\\infty)$, Legendre has weight $1$ on $[-1,1]$, Laguerre has weight $e^{-x}$ on $[0,\\infty)$, and Chebyshev-T has $(1-x^2)^{-1/2}$ on $[-1,1]$.",
        "H-G, L-1, Lag-Exp, Cheb-InvSqrt.",
        "Always verify the integration domain alongside the weight function.",
        "Sturm-Liouville weights", REF[U], "Ch. 15–18", ["match", "special-functions"],
        list_a=["A. Hermite $H_n(x)$", "B. Legendre $P_n(x)$", "C. Laguerre $L_n(x)$", "D. Chebyshev $T_n(x)$"],
        list_b=["1. $w(x)=1$ on $[-1,1]$", "2. $w(x)=(1-x^2)^{-1/2}$ on $[-1,1]$", "3. $w(x)=e^{-x^2}$ on $(-\\infty,\\infty)$", "4. $w(x)=e^{-x}$ on $[0,\\infty)$"],
    )
    b.add_q(
        U, T, "Complex Analysis", "Part C", 3, "assertion_reason",
        "Assertion (A): The function $f(z) = |z|^2$ is differentiable only at $z = 0$ and nowhere analytic. Reason (R): The Cauchy-Riemann equations for $f(z)=x^2+y^2$ hold only at $(x,y)=(0,0)$.",
        "Both (A) and (R) are true, and (R) is the correct explanation of (A)",
        ["Both (A) and (R) are true, but (R) is NOT the correct explanation of (A)", "(A) is true, but (R) is false", "(A) is false, but (R) is true"],
        "With $u=x^2+y^2, v=0$, CR gives $2x=0$ and $2y=0$, satisfied only at $(0,0)$. Analyticity requires differentiability in an open neighborhood, so $|z|^2$ is nowhere analytic.",
        "Analyticity needs a neighborhood, never a single isolated point.",
        "Students often falsely assume differentiable at a point implies analytic there.",
        "$f(z)=z\\bar{z}$ depends explicitly on $\\bar{z}$", REF[U], "Ch. 11", ["assertion-reason", "complex"],
    )

    # Analytical Generator 1: 2x2 Matrix eigenvalues & trace/det
    for a in range(-4, 7):
        for c in range(1, 7):
            if b.unit_count(U) >= TARGETS[U]: break
            d_val = a + c
            tr = a + d_val
            b_val = c
            c_mat = c
            # A = [[a, c], [c, a+c]] symmetric real
            disc = math.sqrt((a - d_val)**2 + 4*b_val*c_mat)
            l1 = (tr + disc)/2
            l2 = (tr - disc)/2
            det_a = a*d_val - b_val*c_mat
            assert abs((l1 + l2) - tr) < 1e-8 and abs(l1*l2 - det_a) < 1e-8
            b.add_q(
                U, T, "Linear Algebra", "Part B", 2, "numerical_mcq",
                f"For the real symmetric matrix $A = \\begin{{pmatrix}} {a} & {b_val} \\\\ {c_mat} & {d_val} \\end{{pmatrix}}$, what is the larger eigenvalue $\\lambda_{{\\max}}$?",
                f"${fmt(l1)}$",
                [f"${fmt(l2)}$", f"${fmt(tr)}$", f"${fmt(l1 + 1)}$"],
                f"Characteristic equation $\\lambda^2 - ({tr})\\lambda + ({det_a}) = 0$. Quadratic formula gives $\\lambda = ({tr} \\pm \\sqrt{{{fmt((a-d_val)**2 + 4*b_val*c_mat)}}})/2 \\implies \\lambda_{{\\max}} = {fmt(l1)}$.",
                "Check $\\lambda_1 + \\lambda_2 = \\mathrm{Tr}(A)$ and $\\lambda_1\\lambda_2 = \\det(A)$ immediately!",
                "Never report $\\mathrm{Tr}(A)$ or the smaller eigenvalue $\\lambda_{\\min}$.",
                "$\\lambda^2 - \\mathrm{Tr}(A)\\lambda + \\det(A) = 0$", REF[U], "Ch. 6", ["matrix", "eigenvalues"],
            )

    # Analytical Generator 2: Complex Residue at simple pole & contour integral
    for a in range(1, 10):
        for n in range(1, 8):
            if b.unit_count(U) >= TARGETS[U]: break
            # Residue of z^n / (z - a) at z = a is a^n; integral around |z|=a+1 is 2*pi*i * a^n
            res = a**n
            if res > 50000: continue
            b.add_q(
                U, T, "Complex Analysis", "Part C", 3, "numerical_mcq",
                f"Evaluate the positively oriented contour integral $\\oint_{{|z|={a+1}}} \\frac{{z^{n}}}{{z - {a}}}\\,dz$ using Cauchy's residue theorem:",
                f"${2*res}\\pi i$",
                [f"${res}\\pi i$", f"${-2*res}\\pi i$", f"$0$"],
                f"The simple pole $z = {a}$ lies strictly inside $|z| = {a+1}$. By Cauchy's integral formula, $\\oint f(z)/(z-z_0)\\,dz = 2\\pi i f(z_0) = 2\\pi i ({a}^{n}) = {2*res}\\pi i$.",
                "2-pi-i times f(z0) — check pole is INSIDE the contour first.",
                "Forgetting the factor of $2$ or dropping the imaginary unit $i$.",
                "$\\oint \\frac{f(z)}{z-z_0}dz = 2\\pi i f(z_0)$", REF[U], "Ch. 11", ["complex", "residue"],
            )

    # Analytical Generator 3: Double pole derivative Cauchy formula
    for k in range(1, 9):
        for a in range(1, 9):
            if b.unit_count(U) >= TARGETS[U]: break
            # oint e^{k z} / (z - a)^2 dz = 2*pi*i * k * e^{k a}
            coeff = 2 * k
            b.add_q(
                U, T, "Complex Analysis", "Part C", 3, "numerical_mcq",
                f"Using Cauchy's integral formula for derivatives, compute $\\oint_{{|z|={a+2}}} \\frac{{e^{{{k}z}}}}{{(z - {a})^2}}\\,dz$:",
                f"${coeff}\\pi i\\,e^{{{k*a}}}$",
                [f"${k}\\pi i\\,e^{{{k*a}}}$", f"${2}\\pi i\\,e^{{{k*a}}}$", f"${coeff}\\pi i\\,e^{{{a}}}$"],
                f"For a pole of order $2$ at $z_0={a}$ inside $|z|={a+2}$, the integral is $2\\pi i\\,f'({a})$. Since $f(z)=e^{{{k}z}}$, $f'({a})={k}e^{{{k*a}}}$, yielding ${coeff}\\pi i\\,e^{{{k*a}}}$.",
                "Order $m+1$ pole → $\\frac{2\\pi i}{m!} f^{(m)}(z_0)$.",
                "Forgetting to differentiate $e^{kz}$ (missing factor $k$) or dividing by $2!$ instead of $1!$.",
                "$f'(z_0)=\\frac{1}{2\\pi i}\\oint \\frac{f(z)}{(z-z_0)^2}dz$", REF[U], "Ch. 11", ["complex", "cauchy"],
            )

    # Analytical Generator 4: Determinant of 3x3 diagonal/triangular or tridiagonal matrix
    for p in range(1, 8):
        for q in range(1, 8):
            if b.unit_count(U) >= TARGETS[U]: break
            det = p * (p + q) * (q + 1) - q * (q + 1)
            # matrix [[p, 1, 0], [q, p+q, 0], [2, 3, q+1]]
            assert det == (p*(p+q) - q) * (q+1)
            b.add_q(
                U, T, "Linear Algebra", "Part B", 2, "numerical_mcq",
                f"Compute $\\det\\begin{{pmatrix}} {p} & 1 & 0 \\\\ {q} & {p+q} & 0 \\\\ 2 & 3 & {q+1} \\end{{pmatrix}}$:",
                f"${det}$",
                [f"${det + q*(q+1)}$", f"${p*(p+q)*(q+1)}$", f"${-det}$"],
                f"Expanding along the 3rd column gives $({q+1})[{p}({p+q}) - 1({q})] = ({q+1})({p*(p+q)-q}) = {det}$.",
                "Always expand along the row or column with the MOST zeros.",
                "Watch the cofactor sign $(-1)^{{3+3}} = +1$ and off-diagonal subtraction.",
                "$\\det$ cofactor expansion", REF[U], "Ch. 2", ["matrix", "determinant"],
            )

    # Analytical Generator 5: Poisson probability P(k) ratio or exact value
    for lam_i in range(1, 10):
        for k in range(0, 7):
            if b.unit_count(U) >= TARGETS[U]: break
            val = math.exp(-lam_i) * (lam_i**k) / math.factorial(k)
            b.add_q(
                U, T, "Probability", "Part B", 2, "numerical_mcq",
                f"In a Poisson process with mean $\\lambda = {lam_i}$, what is the probability of observing exactly $k = {k}$ events?",
                f"${fmt(val, 4)}$",
                [f"${fmt(val * (k if k > 0 else 2), 4)}$", f"${fmt(val / (lam_i + 1), 4)}$", f"${fmt(min(0.999, val * 1.5), 4)}$"],
                f"Using $P(k) = e^{{-\\lambda}}\\lambda^k / k!$ with $\\lambda={lam_i}, k={k}$: $P({k}) = e^{{-{lam_i}}} \\cdot {lam_i}^{k} / {math.factorial(k)} = {fmt(val, 4)}$.",
                "Poisson PDF: e-minus-lambda, lambda-to-k, over k-factorial.",
                "Remember $0! = 1$, not $0$.",
                "$P(k)=\\frac{e^{-\\lambda}\\lambda^k}{k!}$", REF[U], "Ch. 23", ["probability", "poisson"],
            )

    # Analytical Generator 6: Simpson's 1/3 rule exact integral of x^2 or x^3
    for a in range(0, 6):
        for b_lim in range(a + 2, a + 10, 2):
            for c_pow in (2, 3, 4):
                if b.unit_count(U) >= TARGETS[U]: break
                h = (b_lim - a) / 2
                f = lambda x, p=c_pow: x**p
                simp = (h / 3) * (f(a) + 4 * f(a + h) + f(b_lim))
                exact = (b_lim**(c_pow + 1) - a**(c_pow + 1)) / (c_pow + 1)
                if c_pow in (2, 3):
                    assert abs(simp - exact) < 1e-8
                b.add_q(
                    U, T, "Numerical Methods", "Part B", 2, "numerical_mcq",
                    f"Using Simpson's 1/3 rule with 2 subintervals ($n=2$) on $[{a},{b_lim}]$, approximate $\\int_{{{a}}}^{{{b_lim}}} x^{c_pow}\\,dx$:",
                    f"${fmt(simp, 3)}$",
                    [f"${fmt(simp * 1.5, 3)}$", f"${fmt(h*(f(a)/2 + f(a+h) + f(b_lim)/2), 3)}$", f"${fmt(simp / 2, 3)}$"],
                    f"With $h=({b_lim}-{a})/2={fmt(h)}$, Simpson's rule gives $\\frac{{h}}{{3}}[f({a})+4f({fmt(a+h)})+f({b_lim})] = {fmt(simp, 3)}$" + (" (exact for cubics!)." if c_pow <= 3 else f" (exact={fmt(exact, 3)})."),
                    "Simpson 1/3 weights: 1-4-1; exact up to degree 3 polynomials!",
                    "Confusing Trapezoidal weights (1-2-1 with $h/2$) with Simpson's (1-4-1 with $h/3$).",
                    "$\\int f\\,dx \\approx \\frac{h}{3}[y_0 + 4y_1 + y_2]$", REF[U], "Ch. 2", ["numerical", "simpson"],
                )

    # Analytical Generator 7: Binomial variance & mean
    for n in range(5, 25):
        for p_num in (1, 2, 3, 4):
            if b.unit_count(U) >= TARGETS[U]: break
            p = p_num / 5.0
            var = n * p * (1 - p)
            mu = n * p
            b.add_q(
                U, T, "Probability", "Part B", 1, "numerical_mcq",
                f"A Binomial distribution has $n = {n}$ trials and success probability $p = {fmt(p, 2)}$. What is its standard deviation $\\sigma$?",
                f"${fmt(math.sqrt(var), 3)}$",
                [f"${fmt(var, 3)}$", f"${fmt(mu, 3)}$", f"${fmt(math.sqrt(mu), 3)}$"],
                f"Variance is $\\sigma^2 = np(1-p) = {n} \\times {fmt(p,2)} \\times {fmt(1-p,2)} = {fmt(var,3)}$, so $\\sigma = \\sqrt{{{fmt(var,3)}}} = {fmt(math.sqrt(var),3)}$.",
                "SD = square root of npq; never forget the square root!",
                "Choosing variance $npq$ instead of standard deviation $\\sqrt{npq}$.",
                "$\\sigma = \\sqrt{np(1-p)}$", REF[U], "Ch. 23", ["probability", "binomial"],
            )

    # Analytical Generator 8: Gradient divergence & Laplace transform
    for a in range(1, 14):
        for k in range(1, 10):
            if b.unit_count(U) >= TARGETS[U]: break
            # Laplace transform of t^k e^{-a t} is k! / (s + a)^{k+1}
            fact = math.factorial(k)
            if fact > 400000: continue
            b.add_q(
                U, T, "Laplace Transforms", "Part B", 2, "mcq",
                f"What is the Laplace transform $\\mathcal{{L}}\\{{t^{k} e^{{-{a}t}}\\}}(s)$ for $\\mathrm{{Re}}(s) > -{a}$?",
                f"$\\frac{{{fact}}}{{(s + {a})^{{{k+1}}}}}$",
                [f"$\\frac{{{fact}}}{{(s - {a})^{{{k+1}}}}}$", f"$\\frac{{{fact}}}{{(s + {a})^{{{k}}}}}$", f"$\\frac{{{k}}}{{(s + {a})^{{{k+1}}}}}$"],
                f"Using the shift theorem $\\mathcal{{L}}\\{{e^{{-at}}f(t)\\}} = F(s+a)$ and $\\mathcal{{L}}\\{{t^{k}\\}} = {k}!/s^{{{k+1}}}$, we obtain ${fact}/(s+{a})^{{{k+1}}}$.",
                "Power $k$ in time → power $k+1$ in $s$-domain with $k!$ on top.",
                "Sign flip in $(s+a)$ vs $(s-a)$ or using exponent $k$ instead of $k+1$.",
                "$\\mathcal{L}\\{t^k e^{-at}\\} = \\frac{k!}{(s+a)^{k+1}}$", REF[U], "Ch. 20", ["laplace", "transforms"],
            )

    # Analytical Generator 9: Legendre polynomial values & derivatives at x = ±1, 0
    for n in range(1, 14):
        for coeff in range(1, 12):
            if b.unit_count(U) >= TARGETS[U]: break
            # Norm squared of coeff * P_n on [-1,1] = coeff^2 * 2/(2n+1)
            num = 2 * coeff * coeff
            den = 2 * n + 1
            frac = Fraction(num, den)
            b.add_q(
                U, T, "Special Functions", "Part B", 2, "numerical_mcq",
                f"Evaluate the definite integral $\\int_{{-1}}^{{1}} [{coeff}\\,P_{{{n}}}(x)]^2\\,dx$, where $P_{{{n}}}$ is the Legendre polynomial of degree ${n}$:",
                f"$\\frac{{{frac.numerator}}}{{{frac.denominator}}}$" if frac.denominator != 1 else f"${frac.numerator}$",
                [f"$\\frac{{{coeff*coeff}}}{{{den}}}$", f"$\\frac{{{num}}}{{{n+1}}}$", f"$\\frac{{{num}}}{{{2*n}}}$"],
                f"By orthogonality, $\\int_{{-1}}^1 [P_{{{n}}}(x)]^2\\,dx = 2/(2\\cdot {n}+1) = 2/{den}$. Multiplying by ${coeff}^2 = {coeff*coeff}$ gives ${frac}$.",
                "Pull out the square of the constant before applying $2/(2n+1)$.",
                "Forgetting to square the coefficient or writing $2n$ instead of $2n+1$.",
                "$\\int_{-1}^1 P_n^2\\,dx = \\frac{2}{2n+1}$", REF[U], "Ch. 15", ["legendre", "orthogonality"],
            )

    # Analytical Generator 10: Vector calculus div(r^n r_vec) in 3D = (n+3) r^n
    for n in range(-4, 15):
        for alpha in range(1, 8):
            if b.unit_count(U) >= TARGETS[U]: break
            res = alpha * (n + 3)
            b.add_q(
                U, T, "Vector Calculus", "Part B", 2, "mcq",
                f"In 3D Cartesian coordinates ($r > 0$), compute $\\nabla \\cdot ({alpha}\\,r^{{{n}}}\\,\\mathbf{{r}})$:",
                f"${res}\\,r^{{{n}}}$" if res != 0 else "$0$",
                [f"${alpha*n}\\,r^{{{n}}}$", f"${alpha*(n+1)}\\,r^{{{n}}}$", f"${alpha*(n+2)}\\,r^{{{n}}}$"],
                f"Using $\\nabla \\cdot (f\\mathbf{{r}}) = f(\\nabla\\cdot\\mathbf{{r}}) + \\mathbf{{r}}\\cdot\\nabla f = 3f + r\\frac{{df}}{{dr}}$: here $3({alpha}r^{{{n}}}) + {alpha}({n})r^{{{n}}} = {res}r^{{{n}}}$.",
                "In $d$ dimensions: $\\nabla \\cdot (r^n \\mathbf{r}) = (n + d)r^n$. For $n=-3$ in 3D it vanishes except at origin ($4\\pi\\delta^3(\\mathbf{r})$)!",
                "Dropping the dimension term $d=3$ and answering $n r^n$.",
                "$\\nabla \\cdot (r^n \\mathbf{r}) = (n+3)r^n$", REF[U], "Ch. 3", ["vector-calculus", "divergence"],
            )

    # Analytical Generator 11: Gamma function evaluation & Beta function B(m, n)
    for m in range(1, 9):
        for n in range(1, 9):
            if b.unit_count(U) >= TARGETS[U]: break
            frac = Fraction(math.factorial(m - 1) * math.factorial(n - 1), math.factorial(m + n - 1))
            b.add_q(
                U, T, "Special Functions", "Part B", 2, "numerical_mcq",
                f"Evaluate the Euler Beta function $B({m}, {n}) = \\int_0^1 x^{{{m-1}}}(1-x)^{{{n-1}}}\\,dx$:",
                f"$\\frac{{{frac.numerator}}}{{{frac.denominator}}}$" if frac.denominator != 1 else f"${frac.numerator}$",
                [f"$\\frac{{{frac.numerator}}}{{{frac.denominator * (m+n)}}}$", f"$\\frac{{{math.factorial(m)*math.factorial(n)}}}{{{math.factorial(m+n)}}}$", f"$\\frac{{{frac.numerator * 2}}}{{{frac.denominator}}}$"],
                f"$B({m},{n}) = \\frac{{\\Gamma({m})\\Gamma({n})}}{{\\Gamma({m+n})}} = \\frac{{{m-1}!\\,{n-1}!}}{{{m+n-1}!}} = {frac}$.",
                "Beta subtracts 1 from EVERY argument before taking factorial: $(m-1)!(n-1)!/(m+n-1)!$.",
                "Using $m!n!/(m+n)!$ instead of $(m-1)!(n-1)!/(m+n-1)!$.",
                "$B(m,n)=\\frac{\\Gamma(m)\\Gamma(n)}{\\Gamma(m+n)}$", REF[U], "Ch. 13", ["beta", "gamma"],
            )

    # Analytical Generator 12: Fourier series half-range & Parseval's check + Group order
    for n in range(2, 16):
        for k in range(1, 10):
            if b.unit_count(U) >= TARGETS[U]: break
            # Order of element k in Z_n = n / gcd(n, k)
            g = math.gcd(n, k)
            ord_el = n // g
            b.add_q(
                U, T, "Group Theory", "Part B", 2, "numerical_mcq",
                f"In the cyclic additive group $(\\mathbb{{Z}}_{{{n}}}, +)$, what is the order of the element $\\bar{{{k}}}$?",
                f"${ord_el}$",
                [f"${n}$", f"${g}$", f"${max(1, ord_el + 1)}$"],
                f"In $\\mathbb{{Z}}_n$, the order of $k$ is $n / \\gcd(n, k) = {n} / \\gcd({n}, {k}) = {n} / {g} = {ord_el}$.",
                "Order in $\\mathbb{Z}_n$: divide $n$ by $\\gcd(n, k)$.",
                "Answering $\\gcd(n,k)$ instead of $n/\\gcd(n,k)$.",
                "$\\mathrm{ord}(k) = \\frac{n}{\\gcd(n,k)}$", REF[U], "Ch. 17", ["group-theory", "cyclic"],
            )

    # Top-up with exact harmonic/Dirac delta/Newton-Raphson iterations
    for c_val in range(2, 40):
        for x0 in (1, 2, 3):
            if b.unit_count(U) >= TARGETS[U]: break
            x1 = x0 - (x0 * x0 - c_val) / (2 * x0)
            b.add_q(
                U, T, "Numerical Methods", "Part B", 2, "numerical_mcq",
                f"One Newton-Raphson step starting from $x_0 = {x0}$ to solve $x^2 - {c_val} = 0$ produces $x_1 =$:",
                f"${fmt(x1, 4)}$",
                [f"${fmt(x1 + 0.5, 4)}$", f"${fmt(x0 - (x0*x0 - c_val)/x0, 4)}$", f"${fmt((x0 + c_val/x0), 4)}$"],
                f"$x_1 = x_0 - \\frac{{f(x_0)}}{{f'(x_0)}} = {x0} - \\frac{{{x0*x0 - c_val}}}{{{2*x0}}} = {fmt(x1, 4)}$.",
                "Babylonian average: $x_1 = \\frac{1}{2}(x_0 + c/x_0)$.",
                "Forgetting the factor of $2$ in the derivative $f'(x)=2x$.",
                "$x_{n+1}=x_n-\\frac{f(x_n)}{f'(x_n)}$", REF[U], "Ch. 2", ["numerical", "newton-raphson"],
            )

    # Exact ODE characteristic roots
    for r1 in range(1, 14):
        for r2 in range(-6, 6):
            if r1 == r2 or b.unit_count(U) >= TARGETS[U]: continue
            s = r1 + r2
            p = r1 * r2
            b.add_q(
                U, T, "Differential Equations", "Part B", 2, "numerical_mcq",
                f"For the homogeneous ODE $y'' - ({s})y' + ({p})y = 0$, the larger characteristic root is:",
                f"${max(r1, r2)}$",
                [f"${min(r1, r2)}$", f"${-max(r1, r2)}$", f"${max(r1, r2) + 1}$"],
                f"The characteristic polynomial $r^2 - ({s})r + ({p}) = (r - ({r1}))(r - ({r2})) = 0$ yields roots ${r1}$ and ${r2}$; the larger root is ${max(r1, r2)}$.",
                "Sum of roots = $-b/a$; product of roots = $c/a$.",
                "Sign error when reading $r^2 - sr + p = 0$.",
                "$r^2 - (r_1+r_2)r + r_1r_2 = 0$", REF[U], "Ch. 7", ["ode", "characteristic"],
            )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 1 got {b.unit_count(U)} != {TARGETS[U]}"


def build_unit2(b: BankBuilder):
    U = 2
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Lagrangian Dynamics", "Part B", 2, "mcq", "If the Lagrangian $L(q, \\dot{q}, t)$ does not depend explicitly on a generalized coordinate $q_k$ (cyclic coordinate), then:", "The conjugate momentum $p_k = \\partial L/\\partial \\dot{q}_k$ is conserved", ["The coordinate $q_k$ is constant", "The kinetic energy $T$ vanishes", "The Hamiltonian $H$ equals zero"], "From the Euler-Lagrange equation $\\frac{d}{dt}(\\partial L/\\partial \\dot{q}_k) = \\partial L/\\partial q_k = 0$, hence $p_k$ is a constant of motion.", "Noether link: Cyclic angle → Ang. momentum; Cyclic position → Linear momentum; No explicit $t$ → Energy.", "Do NOT confuse cyclic coordinate ($\\partial L/\\partial q_k=0$) with conserved $q_k$.", "$\\frac{\\partial L}{\\partial q_k}=0 \\implies p_k = \\text{const}$", "Ch. 2"),
        ("Canonical Transformations", "Part C", 3, "mcq", "A transformation $(q, p) \\to (Q, P)$ is canonical if and only if the fundamental Poisson bracket satisfies:", "$\\{Q, P\\}_{q,p} = 1$", ["$\\{Q, P\\}_{q,p} = 0$", "$\\{Q, P\\}_{q,p} = -1$", "$\\{Q, q\\}_{q,p} = 1$"], "Preservation of Hamilton's equations requires symplectic invariance, equivalent in 1-DOF to $\\frac{\\partial Q}{\\partial q}\\frac{\\partial P}{\\partial p} - \\frac{\\partial Q}{\\partial p}\\frac{\\partial P}{\\partial q} = 1$.", "Canonical check = unit Jacobian determinant in phase space.", "Remember the order: $\\{Q, P\\} = +1$, while $\\{P, Q\\} = -1$.", "$\\{Q,P\\}_{q,p} = 1$", "Ch. 9"),
        ("Central Force", "Part C", 3, "mcq", "By Bertrand's theorem, which central potentials yield closed bounded orbits for ALL bounded initial conditions?", "$V(r) = -k/r$ and $V(r) = \\frac{1}{2}kr^2$", ["$V(r) = -k/r^2$ and $V(r) = kr^4$", "$V(r) = -k/r$ and $V(r) = -k/r^3$", "$V(r) = kr$ and $V(r) = -k/r$"], "Bertrand's theorem proves that only the inverse-square (Kepler) and isotropic harmonic oscillator potentials produce closed orbits for every bound energy and angular momentum.", "Bertrand's pair: 'Planets & Springs close every loop.'", "Other power laws produce precessing rosette orbits (no exact closure).", "$r^{-1}$ and $r^2$", "Ch. 3"),
        ("Rigid Body", "Part B", 2, "mcq", "For any planar rigid body lying in the $xy$-plane, the Perpendicular Axis Theorem states:", "$I_z = I_x + I_y$", ["$I_z = I_x - I_y$", "$I_x = I_y = I_z$", "$I_z = \\frac{1}{2}(I_x + I_y)$"], "Since $z=0$ for all mass elements, $I_z = \\sum m(x^2+y^2) = \\sum my^2 + \\sum mx^2 = I_x + I_y$.", "Flat lamina only: z equals x plus y.", "Never apply the perpendicular axis theorem to a 3D solid sphere or cylinder!", "$I_z = I_x + I_y$ (lamina)", "Ch. 5"),
        ("Special Relativity", "Part B", 2, "mcq", "Which spacetime quantity is Lorentz-invariant for a relativistic particle of energy $E$ and 3-momentum $\\mathbf{p}$?", "$E^2 - p^2 c^2 = m^2 c^4$", ["$E + pc$", "$E - pc$", "$E^2 + p^2 c^2$"], "The squared norm of the 4-momentum $p^\\mu = (E/c, \\mathbf{p})$ is invariant in all inertial frames under Lorentz transformations.", "4-momentum norm: Energy squared minus momentum-c squared equals rest-mass squared.", "Photons have $m=0 \\implies E = pc$, NOT $E=0$.", "$E^2 - p^2 c^2 = m^2 c^4$", "Ch. 7"),
        ("Hamilton-Jacobi", "Part C", 3, "mcq", "In Hamilton-Jacobi theory, Hamilton's principal function $S(q, \\alpha, t)$ satisfies:", "$H\\left(q, \\frac{\\partial S}{\\partial q}, t\\right) + \\frac{\\partial S}{\\partial t} = 0$", ["$\\frac{\\partial S}{\\partial q} - \\frac{\\partial S}{\\partial t} = 0$", "$H\\left(q, \\frac{\\partial S}{\\partial t}, q\\right) = 0$", "$\\{S, H\\} = 1$"], "Setting $K = H + \\partial S/\\partial t = 0$ via generating function $F_2 = S$ makes all new coordinates and momenta constant.", "HJ equation: $p = \\partial S/\\partial q$ and $H + \\partial S/\\partial t = 0$.", "Do not confuse $S$ (principal function) with $W$ (characteristic function where $H=E$).", "$H + \\frac{\\partial S}{\\partial t} = 0$", "Ch. 10"),
        ("Small Oscillations", "Part C", 3, "mcq", "The eigenfrequencies $\\omega$ of a coupled linear mechanical system with kinetic matrix $T$ and potential matrix $V$ satisfy:", "$\\det(V - \\omega^2 T) = 0$", ["$\\det(V + \\omega^2 T) = 0$", "$\\det(T - \\omega V) = 0$", "$\\mathrm{Tr}(VT) = \\omega^2$"], "Substituting normal-mode ansatz $\\eta_j(t) = a_j e^{-i\\omega t}$ into $T\\ddot{\\eta} + V\\eta = 0$ yields the secular equation $(V - \\omega^2 T)a = 0$.", "V minus omega-squared T equals zero (generalized eigenvalue problem).", "Off-diagonal coupling in $T$ means you cannot set $T = mI$.", "$\\det(V - \\omega^2 T)=0$", "Ch. 6"),
        ("Relativity", "Part C", 3, "assertion_reason", "Assertion (A): The rest mass of a composite bound nucleus is slightly less than the sum of its free nucleon masses. Reason (R): Binding energy $B > 0$ corresponds to negative potential energy, reducing the invariant mass by $\\Delta m = B/c^2$.", "Both (A) and (R) are true, and (R) is the correct explanation of (A)", ["Both (A) and (R) are true, but (R) is NOT the correct explanation of (A)", "(A) is true, but (R) is false", "(A) is false, but (R) is true"], "Total system energy in the rest frame equals $Mc^2 = \\sum m_i c^2 - B$, directly explaining the mass defect.", "Bound system = lighter than parts ($\\Delta m = B/c^2$).", "For endothermic reactions, final rest mass exceeds initial rest mass.", "$M_{\\text{bound}} < \\sum m_i$", "Ch. 7"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["classical", st.lower().split()[0]])

    # Generator 1: Coupled oscillators normal modes (m, k, kc)
    for m in range(1, 8):
        for k in range(1, 10):
            for kc in range(1, 10):
                if b.unit_count(U) >= TARGETS[U]: break
                w1_sq = k / m
                w2_sq = (k + 2 * kc) / m
                b.add_q(
                    U, T, "Small Oscillations", "Part C", 3, "numerical_mcq",
                    f"Two identical masses $m = {m}\\,\\text{{kg}}$ are attached to walls by springs $k = {k}\\,\\text{{N/m}}$ and coupled by a middle spring $k_c = {kc}\\,\\text{{N/m}}$. What is the antisymmetric (higher) normal mode frequency $\\omega_2$?",
                    f"${fmt(math.sqrt(w2_sq), 3)}\\,\\text{{rad/s}}$",
                    [f"${fmt(math.sqrt(w1_sq), 3)}\\,\\text{{rad/s}}$", f"${fmt(math.sqrt((k+kc)/m), 3)}\\,\\text{{rad/s}}$", f"${fmt(w2_sq, 3)}\\,\\text{{rad/s}}$"],
                    f"In-phase mode: $\\omega_1^2 = k/m = {fmt(w1_sq)}$. Out-of-phase mode stretches the middle spring twice: $\\omega_2^2 = (k + 2k_c)/m = ({k}+2\\cdot{kc})/{m} = {fmt(w2_sq)} \\implies \\omega_2 = {fmt(math.sqrt(w2_sq))}\\,\\text{{rad/s}}$.",
                    "Middle spring stretches $2x$ in antisymmetric mode → factor of $2k_c$!",
                    "Using $(k+k_c)/m$ instead of $(k+2k_c)/m$, or omitting the square root.",
                    "$\\omega_2 = \\sqrt{(k+2k_c)/m}$", REF[U], "Ch. 6", ["oscillations", "normal-modes"],
                )

    # Generator 2: Relativistic gamma, energy, and time dilation
    for num in range(1, 10):
        for den in range(num + 1, 13):
            if math.gcd(num, den) != 1: continue
            beta = num / den
            if beta >= 0.99: continue
            gamma = 1.0 / math.sqrt(1 - beta * beta)
            b.add_q(
                U, T, "Special Relativity", "Part B", 2, "numerical_mcq",
                f"A particle moves with speed $v = ({num}/{den})c$. What is its Lorentz factor $\\gamma = (1 - \\beta^2)^{-1/2}$?",
                f"${fmt(gamma, 4)}$",
                [f"${fmt(1/gamma, 4)}$", f"${fmt(gamma*gamma, 4)}$", f"${fmt(1/(1-beta), 4)}$"],
                f"With $\\beta = {num}/{den}$, $1 - \\beta^2 = {den*den - num*num}/{den*den}$. Taking the reciprocal square root gives $\\gamma = {den}/\\sqrt{{{den*den - num*num}}} = {fmt(gamma, 4)}$.",
                "Pythagorean triples make instant mental checks: 3-4-5 → $\\gamma=5/4=1.25$; 5-12-13 → $13/12$.",
                "Answering $\\gamma^2$ or $1/\\gamma$ (inverse Lorentz contraction factor).",
                "$\\gamma = \\frac{1}{\\sqrt{1-v^2/c^2}}$", REF[U], "Ch. 7", ["relativity", "lorentz"],
            )

    # Generator 3: Relativistic velocity addition
    for u10 in range(2, 9):
        for v10 in range(2, 9):
            if b.unit_count(U) >= TARGETS[U]: break
            u = u10 / 10.0
            v = v10 / 10.0
            w = (u + v) / (1 + u * v)
            assert w < 1.0
            b.add_q(
                U, T, "Special Relativity", "Part B", 2, "numerical_mcq",
                f"Frame $S'$ moves at $v = {v:.1f}c$ along $+x$ relative to $S$. A particle moves at $u' = {u:.1f}c$ along $+x$ in $S'$. What is its speed $u$ in $S$?",
                f"${fmt(w, 4)}c$",
                [f"${fmt(min(1.9, u+v), 3)}c$", f"${fmt(abs(u-v)/(1-u*v), 4)}c$", f"${fmt((u+v)/(1-u*v), 3)}c$"],
                f"Einstein velocity addition: $u = \\frac{{u'+v}}{{1 + u'v/c^2}} = \\frac{{{fmt(u+v)}}}{{{fmt(1+u*v)}}} c = {fmt(w, 4)}c < c$.",
                "Numerator adds, denominator adds $u'v/c^2$ to keep $u < c$.",
                "Using Galilean sum $u'+v$ (often $> c$!) or a minus sign in denominator.",
                "$u = \\frac{u'+v}{1+u'v/c^2}$", REF[U], "Ch. 7", ["relativity", "velocity"],
            )

    # Generator 4: Moment of inertia (parallel axis theorem)
    for m in range(1, 12):
        for r in range(1, 8):
            for kind, f_num, f_den in [("solid sphere", 2, 5), ("hollow sphere", 2, 3), ("solid cylinder/disk", 1, 2)]:
                if b.unit_count(U) >= TARGETS[U]: break
                i_cm = m * r * r * f_num / f_den
                i_tan = i_cm + m * r * r
                b.add_q(
                    U, T, "Rigid Body", "Part B", 2, "numerical_mcq",
                    f"What is the moment of inertia of a uniform {kind} of mass $M = {m}\\,\\text{{kg}}$ and radius $R = {r}\\,\\text{{m}}$ about an axis tangent to its surface?",
                    f"${fmt(i_tan, 3)}\\,\\text{{kg m}}^2$",
                    [f"${fmt(i_cm, 3)}\\,\\text{{kg m}}^2$", f"${fmt(i_cm + 2*m*r*r, 3)}\\,\\text{{kg m}}^2$", f"${fmt(m*r*r, 3)}\\,\\text{{kg m}}^2$"],
                    f"By the Parallel Axis Theorem, $I_{{\\text{{tan}}}} = I_{{\\text{{cm}}}} + MR^2 = \\frac{{{f_num}}}{{{f_den}}}({m})({r}^2) + ({m})({r}^2) = {fmt(i_tan, 3)}\\,\\text{{kg m}}^2$.",
                    "Tangent axis = CM inertia plus $MR^2$ (add 1 to the coefficient!).",
                    "Reporting $I_{\\text{cm}}$ alone or forgetting to square $R$.",
                    "$I = I_{\\text{cm}} + Md^2$", REF[U], "Ch. 5", ["rigid-body", "inertia"],
                )

    # Generator 5: Effective potential circular orbit / Kepler period ratio
    for r1 in range(1, 12):
        for mult in range(2, 9):
            if b.unit_count(U) >= TARGETS[U]: break
            ratio_t = mult ** 1.5
            b.add_q(
                U, T, "Central Force", "Part B", 2, "numerical_mcq",
                f"Planet A orbits a star at semi-major axis $a_1 = {r1}\\,\\text{{AU}}$. Planet B orbits the same star at $a_2 = {r1*mult}\\,\\text{{AU}}$. What is the orbital period ratio $T_B / T_A$?",
                f"${fmt(ratio_t, 3)}$",
                [f"${fmt(mult**2, 3)}$", f"${fmt(mult, 3)}$", f"${fmt(mult**(2/3), 3)}$"],
                f"By Kepler's 3rd Law, $T^2 \\propto a^3 \\implies T_B/T_A = (a_2/a_1)^{{3/2}} = {mult}^{{3/2}} = {fmt(ratio_t, 3)}$.",
                "T-squared matches a-cubed → T scales as a to the 3/2 (1.5).",
                "Inverting the exponent to $2/3$ (which gives $a_2/a_1$ from $T_2/T_1$).",
                "$T^2 \\propto a^3$", REF[U], "Ch. 3", ["kepler", "central-force"],
            )

    # Generator 6: Canonical transformation condition {Q, P} = alpha*beta*n
    for a in range(1, 8):
        for c in range(1, 8):
            if b.unit_count(U) >= TARGETS[U]: break
            # Q = q^a p^c, P = q^b p^d => {Q, P} = (a d - b c) q^{a+b-1} p^{c+d-1}
            # For canonical: b = 1 - a, d = 1 - c => a(1-c) - c(1-a) = a - c
            if a == c: continue
            b_exp = 1 - a
            d_exp = 1 - c
            det = a * d_exp - b_exp * c
            assert det == a - c
            inv = Fraction(1, det)
            b.add_q(
                U, T, "Canonical Transformations", "Part C", 3, "mcq",
                f"For the transformation $Q = \\alpha\\,q^{{{a}}}p^{{{c}}}$ and $P = q^{{{b_exp}}}p^{{{d_exp}}}$ to be canonical, what value must the constant $\\alpha$ take?",
                f"$\\alpha = {inv}$" if inv.denominator != 1 else f"$\\alpha = {inv.numerator}$",
                [f"$\\alpha = {-inv}$", f"$\\alpha = {det}$", f"$\\alpha = {a + c}$"],
                f"Compute $\\{{Q, P\\}}_{{q,p}} = \\alpha\\,[{a}({d_exp}) - ({b_exp})({c})]q^0 p^0 = \\alpha({det}) = 1 \\implies \\alpha = {inv}$.",
                "Powers must sum to $1$ in $q$ and $1$ in $p$, then set coefficient determinant to $1$.",
                "Wrong sign in $\\partial Q/\\partial q \\cdot \\partial P/\\partial p - \\partial Q/\\partial p \\cdot \\partial P/\\partial q$.",
                "$\\{Q,P\\}_{q,p}=1$", REF[U], "Ch. 9", ["canonical", "poisson"],
            )

    # Generator 7: Action / Turning points & Atwood machine acceleration
    for m1 in range(2, 16):
        for m2 in range(1, m1):
            if b.unit_count(U) >= TARGETS[U]: break
            acc = (m1 - m2) * 9.8 / (m1 + m2)
            tens = 2 * m1 * m2 * 9.8 / (m1 + m2)
            b.add_q(
                U, T, "Lagrangian Dynamics", "Part B", 1, "numerical_mcq",
                f"In an ideal massless-pulley Atwood machine with $m_1 = {m1}\\,\\text{{kg}}$ and $m_2 = {m2}\\,\\text{{kg}}$ ($g = 9.8\\,\\text{{m/s}}^2$), find the magnitude of acceleration:",
                f"${fmt(acc, 3)}\\,\\text{{m/s}}^2$",
                [f"${fmt(tens/(m1+m2), 3)}\\,\\text{{m/s}}^2$", f"${fmt((m1-m2)*9.8/m1, 3)}\\,\\text{{m/s}}^2$", f"${fmt(9.8, 2)}\\,\\text{{m/s}}^2$"],
                f"From $L = \\frac{{1}}{{2}}(m_1+m_2)\\dot{{x}}^2 + (m_1-m_2)gx$, the Euler-Lagrange equation yields $a = \\frac{{m_1-m_2}}{{m_1+m_2}}g = \\frac{{{m1-m2}}}{{{m1+m2}}}(9.8) = {fmt(acc, 3)}\\,\\text{{m/s}}^2$.",
                "Atwood: net driving weight divided by TOTAL moving mass.",
                "Dividing by only the heavier mass instead of $m_1 + m_2$.",
                "$a = \\frac{m_1-m_2}{m_1+m_2}g$", REF[U], "Ch. 1", ["lagrangian", "atwood"],
            )

    # Generator 8: Escape velocity / Schwarzschild radius
    for m_sol in range(1, 35):
        if b.unit_count(U) >= TARGETS[U]: break
        rs = 2.95 * m_sol
        b.add_q(
            U, T, "Central Force", "Part B", 2, "numerical_mcq",
            f"Using $R_s \\approx 2.95\\,(M/M_\\odot)\\,\\text{{km}}$, estimate the Schwarzschild radius of a compact object of mass $M = {m_sol}\\,M_\\odot$:",
            f"${fmt(rs, 2)}\\,\\text{{km}}$",
            [f"${fmt(rs/2, 2)}\\,\\text{{km}}$", f"${fmt(rs*2, 2)}\\,\\text{{km}}$", f"${fmt(2.95 + m_sol, 2)}\\,\\text{{km}}$"],
            f"Setting escape speed $\\sqrt{{2GM/R}} = c$ gives $R_s = 2GM/c^2 \\approx 2.95 \\times {m_sol} = {fmt(rs, 2)}\\,\\text{{km}}$.",
            "Sun's Schwarzschild radius ≈ 3 km; scale linearly with solar masses.",
            "Missing the factor of $2$ in $R_s = 2GM/c^2$.",
            "$R_s = \\frac{2GM}{c^2}$", REF[U], "Ch. 3", ["gravitation", "relativity"],
        )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 2 got {b.unit_count(U)} != {TARGETS[U]}"


def build_unit3(b: BankBuilder):
    U = 3
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Maxwell Equations", "Part B", 2, "mcq", "In differential form (SI units), Faraday's law of electromagnetic induction is:", "$\\nabla \\times \\mathbf{E} = -\\frac{\\partial \\mathbf{B}}{\\partial t}$", ["$\\nabla \\times \\mathbf{B} = -\\frac{\\partial \\mathbf{E}}{\\partial t}$", "$\\nabla \\cdot \\mathbf{B} = \\mu_0 \\rho_m$", "$\\nabla \\times \\mathbf{E} = +\\frac{\\partial \\mathbf{B}}{\\partial t}$"], "The curl of $\\mathbf{E}$ equals the negative time derivative of $\\mathbf{B}$, expressing Lenz's law locally.", "Faraday's curl E has the MINUS dB/dt (Lenz opposition).", "Omitting the minus sign violates conservation of energy (Lenz's law).", "$\\nabla \\times \\mathbf{E} = -\\partial_t \\mathbf{B}$", "Ch. 7"),
        ("EM Waves", "Part B", 2, "mcq", "At Brewster's angle $\\theta_B = \\arctan(n_2/n_1)$, the reflected light from a dielectric interface is:", "100% linearly polarized perpendicular to the plane of incidence (s-polarized)", ["100% polarized parallel to the plane of incidence (p-polarized)", "Circularly polarized", "Completely unpolarized"], "When $\\theta_B + \\theta_t = 90^\\circ$, the reflected ray lies along the dipole oscillation axis of the p-component, so zero p-wave is radiated into reflection.", "Brewster blocks p-parallel reflection; only s-perpendicular bounces back.", "Do not mix up critical angle $\\arcsin(n_2/n_1)$ with Brewster $\\arctan(n_2/n_1)$.", "$\\tan\\theta_B = n_2/n_1$", "Ch. 9"),
        ("Radiation", "Part C", 3, "mcq", "According to the Larmor formula, the total power radiated by a non-relativistic point charge $q$ with acceleration $a$ is proportional to:", "$q^2 a^2 / c^3$", ["$q a^2 / c^2$", "$q^2 a / c^3$", "$q^2 v^2 / c^3$"], "In SI units $P = \\frac{\\mu_0 q^2 a^2}{6\\pi c} = \\frac{q^2 a^2}{6\\pi\\epsilon_0 c^3}$. Uniform velocity emits zero radiation.", "Larmor: 'Acceleration radiates, squared in both $q$ and $a$.'", "A charge moving at constant velocity in vacuum does NOT radiate.", "$P = \\frac{\\mu_0 q^2 a^2}{6\\pi c}$", "Ch. 11"),
        ("Waveguides", "Part C", 3, "mcq", "In a hollow rectangular conducting waveguide of inner dimensions $a > b$, the dominant (lowest cutoff frequency) mode is:", "$\\mathrm{TE}_{10}$", ["$\\mathrm{TM}_{10}$", "$\\mathrm{TEM}$", "$\\mathrm{TE}_{01}$"], "A single hollow conductor cannot support TEM waves, and $\\mathrm{TM}_{m0}$ vanishes identically since $E_z=0$ at walls. With $a > b$, $\\mathrm{TE}_{10}$ has $f_c = c/(2a)$.", "Hollow pipe = no TEM; dominant mode is $\\mathrm{TE}_{10}$ along wider wall $a$.", "TM modes require BOTH $m \\ge 1$ and $n \\ge 1$.", "$f_{c,10} = \\frac{c}{2a}$", "Ch. 9"),
        ("Electrostatics", "Part B", 2, "mcq", "By the uniqueness theorem for electrostatics, the potential $V(\\mathbf{r})$ in a volume $\\mathcal{V}$ is uniquely determined if:", "The charge density $\\rho$ inside $\\mathcal{V}$ and either $V$ (Dirichlet) or $\\partial V/\\partial n$ (Neumann) on $\\partial\\mathcal{V}$ are specified", ["Only $\\rho$ inside $\\mathcal{V}$ is specified", "Both $V$ and $\\partial V/\\partial n$ are arbitrarily specified everywhere", "Only the total dipole moment is specified"], "If two solutions share $\\rho$ and boundary values, their difference satisfies $\\nabla^2 W = 0$ and $\\int |\\nabla W|^2 d\\tau = 0$, proving $W$ is constant (zero for Dirichlet).", "Laplace hates extra extrema — boundary fixes the interior!", "Specifying both $V$ and $\\partial V/\\partial n$ independently over-determines the problem.", "Uniqueness theorem", "Ch. 3"),
        ("Covariant EM", "Part C", 3, "mcq", "The electromagnetic field strength tensor $F^{\\mu\\nu} = \\partial^\\mu A^\\nu - \\partial^\\nu A^\\mu$ is:", "Antisymmetric ($F^{\\mu\\nu} = -F^{\\nu\\mu}$) with 6 independent components", ["Symmetric with 10 independent components", "Diagonal with 4 components", "A Lorentz scalar"], "Its diagonal entries vanish and the 3 components of $\\mathbf{E}/c$ plus 3 components of $\\mathbf{B}$ populate the 6 independent off-diagonal entries.", "F-mu-nu holds 3 E's + 3 B's = 6 independent antisymmetric entries.", "Trace of $F^{\\mu\\nu}$ is always $0$, not $E^2 - c^2B^2$.", "$F_{\\mu\\nu}F^{\\mu\\nu} = 2(B^2 - E^2/c^2)$", "Ch. 12"),
        ("Magnetostatics", "Part B", 2, "mcq", "A static magnetic field $\\mathbf{B}$ does zero mechanical work on a moving point charge $q$ because:", "The magnetic Lorentz force $q(\\mathbf{v}\\times\\mathbf{B})$ is always perpendicular to $\\mathbf{v}$", ["$\\mathbf{B}$ is always conservative", "$\\nabla \\times \\mathbf{B} = 0$ everywhere", "$\\mathbf{B}$ cannot change momentum direction"], "Since $dW = \\mathbf{F}\\cdot d\\mathbf{r} = q(\\mathbf{v}\\times\\mathbf{B})\\cdot\\mathbf{v}\\,dt = 0$, static magnetic fields change only the direction of $\\mathbf{v}$, never kinetic energy.", "Magnetic force steers; electric force speeds.", "Induced electric fields from changing $\\mathbf{B}$ DO perform work!", "$\\mathbf{F}_B \\cdot \\mathbf{v} = 0$", "Ch. 5"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["em", st.lower().split()[0]])

    # Generator 1: Method of images force (q at distance d from grounded conducting plane)
    for q_uC in range(1, 14):
        for d_cm in range(2, 11):
            if b.unit_count(U) >= TARGETS[U]: break
            q = q_uC * 1e-6
            d = d_cm * 1e-2
            k_e = 8.98755e9
            F = k_e * q * q / (4 * d * d)
            b.add_q(
                U, T, "Electrostatics", "Part B", 2, "numerical_mcq",
                f"A point charge $q = {q_uC}\\,\\mu\\text{{C}}$ is placed at distance $d = {d_cm}\\,\\text{{cm}}$ from an infinite grounded conducting plane. What is the magnitude of the attractive force on the charge?",
                f"${fmt(F, 3)}\\,\\text{{N}}$",
                [f"${fmt(F*4, 3)}\\,\\text{{N}}$", f"${fmt(F*2, 3)}\\,\\text{{N}}$", f"${fmt(F/2, 3)}\\,\\text{{N}}$"],
                f"The image charge $-q$ sits at distance $2d = {2*d_cm}\\,\\text{{cm}}$, giving $F = \\frac{{q^2}}{{4\\pi\\epsilon_0 (2d)^2}} = \\frac{{q^2}}{{16\\pi\\epsilon_0 d^2}} = {fmt(F, 3)}\\,\\text{{N}}$.",
                "Image separation is $2d$ → square gives $4d^2$ in denominator!",
                "Using $d^2$ instead of $(2d)^2 = 4d^2$ yields a force $4\\times$ too large.",
                "$F = \\frac{q^2}{16\\pi\\epsilon_0 d^2}$", REF[U], "Ch. 3", ["electrostatics", "images"],
            )

    # Generator 2: Brewster angle & critical angle
    for n1_10 in (10, 12, 13, 15):
        for n2_10 in range(n1_10 + 1, 22):
            if b.unit_count(U) >= TARGETS[U]: break
            n1, n2 = n1_10 / 10, n2_10 / 10
            tb = math.degrees(math.atan(n2 / n1))
            tc = math.degrees(math.asin(n1 / n2))
            b.add_q(
                U, T, "EM Waves", "Part B", 2, "numerical_mcq",
                f"An unpolarized light wave passes from medium $n_1 = {n1:.1f}$ to $n_2 = {n2:.1f}$. What is Brewster's angle $\\theta_B$?",
                f"${fmt(tb, 2)}^\\circ$",
                [f"${fmt(tc, 2)}^\\circ$", f"${fmt(90 - tb, 2)}^\\circ$", f"${fmt(tb / 2, 2)}^\\circ$"],
                f"Brewster's condition is $\\tan\\theta_B = n_2/n_1 = {fmt(n2/n1, 3)} \\implies \\theta_B = {fmt(tb, 2)}^\\circ$.",
                "Brewster = tan(n2/n1); Critical = sin(n1/n2).",
                "Mixing up critical angle ($\\arcsin$) with Brewster angle ($\\arctan$).",
                "$\\theta_B = \\arctan(n_2/n_1)$", REF[U], "Ch. 9", ["optics", "brewster"],
            )

    # Generator 3: Rectangular waveguide cutoff frequency
    for a_cm in range(2, 12):
        for m in (1, 2):
            for n in (0, 1, 2):
                if m == 0 and n == 0: continue
                if b.unit_count(U) >= TARGETS[U]: break
                b_cm = max(1.0, a_cm / 2.0)
                a_m, b_m = a_cm * 0.01, b_cm * 0.01
                fc_ghz = (3e8 / 2) * math.sqrt((m / a_m)**2 + (n / b_m)**2) / 1e9
                b.add_q(
                    U, T, "Waveguides", "Part C", 3, "numerical_mcq",
                    f"An air-filled rectangular waveguide has dimensions $a = {a_cm}\\,\\text{{cm}}$ and $b = {fmt(b_cm)}\\,\\text{{cm}}$. What is the cutoff frequency $f_c$ for the $\\mathrm{{TE}}_{{{m}{n}}}$ mode?",
                    f"${fmt(fc_ghz, 3)}\\,\\text{{GHz}}$",
                    [f"${fmt(fc_ghz*2, 3)}\\,\\text{{GHz}}$", f"${fmt(fc_ghz/2, 3)}\\,\\text{{GHz}}$", f"${fmt(fc_ghz*1.414, 3)}\\,\\text{{GHz}}$"],
                    f"$f_c = \\frac{{c}}{{2}}\\sqrt{{\\left(\\frac{{m}}{{a}}\\right)^2 + \\left(\\frac{{n}}{{b}}\\right)^2}} = \\frac{{3\\times10^8}}{{2}}\\sqrt{{({m}/{a_m})^2 + ({n}/{b_m})^2}} = {fmt(fc_ghz, 3)}\\,\\text{{GHz}}$.",
                    "Factor $c/2$ outside square root, modes divided by wall lengths in meters!",
                    "Using $c$ instead of $c/2$ doubles the cutoff frequency.",
                    "$f_c = \\frac{c}{2}\\sqrt{(m/a)^2+(n/b)^2}$", REF[U], "Ch. 9", ["waveguide", "cutoff"],
                )

    # Generator 4: Skin depth in good conductors
    for f_mhz in (1, 10, 50, 100, 500, 1000):
        for sig_exp in range(5, 8):
            for mult in (1, 2, 3, 5):
                if b.unit_count(U) >= TARGETS[U]: break
                freq = f_mhz * 1e6
                sig = mult * (10**sig_exp)
                mu0 = 4 * math.pi * 1e-7
                delta_um = math.sqrt(2 / (2 * math.pi * freq * mu0 * sig)) * 1e6
                b.add_q(
                    U, T, "EM Waves", "Part B", 2, "numerical_mcq",
                    f"Calculate the skin depth $\\delta$ for an EM wave of frequency $f = {f_mhz}\\,\\text{{MHz}}$ in a non-magnetic conductor with conductivity $\\sigma = {mult}\\times 10^{{{sig_exp}}}\\,\\text{{S/m}}$:",
                    f"${fmt(delta_um, 2)}\\,\\mu\\text{{m}}$",
                    [f"${fmt(delta_um*2, 2)}\\,\\mu\\text{{m}}$", f"${fmt(delta_um/math.sqrt(2), 2)}\\,\\mu\\text{{m}}$", f"${fmt(delta_um*10, 2)}\\,\\mu\\text{{m}}$"],
                    f"For good conductors, $\\delta = \\sqrt{{\\frac{{2}}{{\\omega\\mu_0\\sigma}}}} = \\sqrt{{\\frac{{1}}{{\\pi f \\mu_0 \\sigma}}}} = {fmt(delta_um, 2)}\\,\\mu\\text{{m}}$.",
                    "Higher frequency or higher conductivity → SHARPER skin effect ($\\delta \\propto 1/\\sqrt{f\\sigma}$).",
                    "Don't forget $\\omega = 2\\pi f$ (cancels the 2 to give $\\pi f \\mu_0 \\sigma$).",
                    "$\\delta = \\frac{1}{\\sqrt{\\pi f \\mu_0 \\sigma}}$", REF[U], "Ch. 9", ["em-waves", "skin-depth"],
                )

    # Generator 5: Normal-incidence Fresnel reflectance R = ((n1-n2)/(n1+n2))^2
    for n1_10 in (10, 12, 13, 14, 15, 16):
        for n2_10 in range(n1_10 + 2, 28, 2):
            if b.unit_count(U) >= TARGETS[U]: break
            n1, n2 = n1_10 / 10, n2_10 / 10
            R = ((n1 - n2) / (n1 + n2))**2
            T_pct = (1 - R) * 100
            b.add_q(
                U, T, "EM Waves", "Part B", 2, "numerical_mcq",
                f"At normal incidence from $n_1 = {n1:.1f}$ into $n_2 = {n2:.1f}$, what percentage of incident EM power is transmitted?",
                f"${fmt(T_pct, 2)}\\%$",
                [f"${fmt(R*100, 2)}\\%$", f"${fmt(100 - abs(n1-n2)/(n1+n2)*100, 2)}\\%$", f"${fmt(T_pct/2, 2)}\\%$"],
                f"Reflectance $R = \\left(\\frac{{n_1-n_2}}{{n_1+n_2}}\\right)^2 = {fmt(R, 4)}$, so transmittance $T = 1 - R = {fmt(T_pct, 2)}\\%$.",
                "Power scales as amplitude squared: $R = r^2$, $T = 1 - R$.",
                "Forgetting to square the amplitude reflection coefficient $r$.",
                "$R = \\left(\\frac{n_1-n_2}{n_1+n_2}\\right)^2$", REF[U], "Ch. 9", ["fresnel", "optics"],
            )

    # Generator 6: Parallel-plate capacitor energy density & electrostatic pressure
    for E_kv in range(2, 32):
        for eps_r in (1, 2, 4, 6, 8):
            if b.unit_count(U) >= TARGETS[U]: break
            eps0 = 8.854187817e-12
            E = E_kv * 1e3
            u = 0.5 * eps0 * eps_r * E * E
            b.add_q(
                U, T, "Electrostatics", "Part B", 2, "numerical_mcq",
                f"A linear dielectric ($\\epsilon_r = {eps_r}$) sustains a uniform electric field $E = {E_kv}\\,\\text{{kV/m}}$. What is its electrostatic energy density $u_E$?",
                f"${fmt(u*1e6, 3)}\\,\\mu\\text{{J/m}}^3$",
                [f"${fmt(2*u*1e6, 3)}\\,\\mu\\text{{J/m}}^3$", f"${fmt(u*1e6/eps_r, 3)}\\,\\mu\\text{{J/m}}^3$", f"${fmt(u*1e6/2, 3)}\\,\\mu\\text{{J/m}}^3$"],
                f"$u_E = \\frac{{1}}{{2}}\\epsilon_0\\epsilon_r E^2 = \\frac{{1}}{{2}}(8.854\\times10^{{-12}})({eps_r})({E_kv}\\times10^3)^2 = {fmt(u*1e6, 3)}\\,\\mu\\text{{J/m}}^3$.",
                "In a linear dielectric, replace $\\epsilon_0$ by $\\epsilon_0\\epsilon_r$ in $\\frac{1}{2}\\epsilon E^2$.",
                "Omitting the $1/2$ factor or omitting $\\epsilon_r$.",
                "$u_E = \\frac{1}{2}\\epsilon_0\\epsilon_r E^2$", REF[U], "Ch. 4", ["dielectric", "energy-density"],
            )

    # Generator 7: Poynting vector / Intensity & radiation pressure
    for E0 in range(10, 120, 4):
        for kind in ("absorbed", "reflected"):
            if b.unit_count(U) >= TARGETS[U]: break
            c = 3e8
            eps0 = 8.854e-12
            I = 0.5 * c * eps0 * E0 * E0
            P_rad = (2 * I / c) if kind == "reflected" else (I / c)
            b.add_q(
                U, T, "Maxwell Equations", "Part B", 2, "numerical_mcq",
                f"A plane EM wave of peak electric field $E_0 = {E0}\\,\\text{{V/m}}$ is normally {kind} by a flat surface. Compute the radiation pressure $P_{{\\text{{rad}}}}$:",
                f"${fmt(P_rad*1e9, 3)}\\,\\text{{nPa}}$",
                [f"${fmt((I/c if kind=='reflected' else 2*I/c)*1e9, 3)}\\,\\text{{nPa}}$", f"${fmt(2*P_rad*1e9, 3)}\\,\\text{{nPa}}$", f"${fmt(P_rad*0.5e9, 3)}\\,\\text{{nPa}}$"],
                f"Time-averaged intensity $I = \\frac{{1}}{{2}}c\\epsilon_0 E_0^2 = {fmt(I, 3)}\\,\\text{{W/m}}^2$. Pressure is {'$2I/c$' if kind=='reflected' else '$I/c$'} $= {fmt(P_rad*1e9, 3)}\\,\\text{{nPa}}$.",
                "Perfect mirror bounces momentum twice → $2I/c$; black absorber → $I/c$.",
                "Confusing peak $E_0$ with RMS $E_{\\text{rms}} = E_0/\\sqrt{2}$ (factor of 2 error).",
                "$P_{\\text{rad}} = I/c$ (abs), $2I/c$ (refl)", REF[U], "Ch. 8", ["poynting", "radiation-pressure"],
            )

    # Generator 8: Biot-Savart magnetic field at center of circular loop (N turns, I, R)
    for N in (1, 5, 10, 20, 50):
        for I in range(1, 10):
            for R_cm in (2, 5, 10, 20):
                if b.unit_count(U) >= TARGETS[U]: break
                mu0 = 4 * math.pi * 1e-7
                B_uT = (mu0 * N * I / (2 * R_cm * 1e-2)) * 1e6
                b.add_q(
                    U, T, "Magnetostatics", "Part B", 1, "numerical_mcq",
                    f"Find the magnetic field at the center of a circular coil of $N = {N}$ turns, radius $R = {R_cm}\\,\\text{{cm}}$, carrying current $I = {I}\\,\\text{{A}}$:",
                    f"${fmt(B_uT, 2)}\\,\\mu\\text{{T}}$",
                    [f"${fmt(B_uT/math.pi, 2)}\\,\\mu\\text{{T}}$", f"${fmt(B_uT*2, 2)}\\,\\mu\\text{{T}}$", f"${fmt(B_uT/2, 2)}\\,\\mu\\text{{T}}$"],
                    f"$B = \\frac{{\\mu_0 N I}}{{2R}} = \\frac{{4\\pi\\times 10^{{-7}} \\cdot {N} \\cdot {I}}}{{2\\cdot {R_cm/100}}} = {fmt(B_uT, 2)}\\,\\mu\\text{{T}}$.",
                    "Coil center has $2R$ (no $\\pi$); straight wire has $2\\pi R$ (with $\\pi$)!",
                    "Dividing by $2\\pi R$ instead of $2R$.",
                    "$B_{\\text{loop}} = \\frac{\\mu_0 N I}{2R}$", REF[U], "Ch. 5", ["magnetostatics", "biot-savart"],
                )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 3 got {b.unit_count(U)} != {TARGETS[U]}"


def build_unit4(b: BankBuilder):
    U = 4
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Uncertainty Principle", "Part B", 2, "mcq", "The generalized Robertson-Schrödinger uncertainty relation for Hermitian operators $\\hat{A}$ and $\\hat{B}$ gives:", "$\\sigma_A \\sigma_B \\ge \\frac{1}{2}|\\langle [\\hat{A}, \\hat{B}] \\rangle|$", ["$\\sigma_A \\sigma_B \\ge |\\langle \\{\\hat{A}, \\hat{B}\\} \\rangle|$", "$\\sigma_A \\sigma_B \\ge \\frac{1}{2}\\langle \\hat{A}\\hat{B} \\rangle$", "$\\sigma_A \\sigma_B \\le \\frac{1}{2}|\\langle [\\hat{A}, \\hat{B}] \\rangle|$"], "Applying the Cauchy-Schwarz inequality to $(\\hat{A}-\\langle A\\rangle)|\\psi\\rangle$ and $(\\hat{B}-\\langle B\\rangle)|\\psi\\rangle$ yields the lower bound $\\frac{1}{2}|\\langle [\\hat{A},\\hat{B}]\\rangle|$.", "Half the modulus of expectation value of commutator!", "For $[x,p]=i\\hbar$, this gives $\\sigma_x\\sigma_p \\ge \\hbar/2$ (NOT $\\hbar$).", "$\\sigma_A\\sigma_B \\ge \\frac{1}{2}|\\langle[\\hat{A},\\hat{B}]\\rangle|$", "Ch. 1"),
        ("Spin & Pauli Matrices", "Part B", 2, "mcq", "The Pauli matrices satisfy $\\sigma_x \\sigma_y =$:", "$i\\sigma_z$", ["$-i\\sigma_z$", "$\\sigma_z$", "$I$"], "Because $\\sigma_i\\sigma_j = \\delta_{ij}I + i\\epsilon_{ijk}\\sigma_k$, cyclic order $(x,y,z)$ gives $\\sigma_x\\sigma_y = +i\\sigma_z$.", "Cyclic x→y→z gives $+i$; reverse gives $-i$.", "Do not forget the factor $i$; $\\sigma_x\\sigma_y$ is anti-Hermitian.", "$\\sigma_i\\sigma_j = \\delta_{ij}I + i\\epsilon_{ijk}\\sigma_k$", "Ch. 3"),
        ("Perturbation Theory", "Part C", 3, "mcq", "In non-degenerate time-independent perturbation theory, the second-order energy correction $E_n^{(2)}$ to the **ground state** is:", "Always strictly negative (or zero)", ["Always strictly positive", "Zero by symmetry", "Independent of the energy gaps $E_n^{(0)} - E_k^{(0)}$"], "Since $E_0^{(0)} - E_k^{(0)} < 0$ for every excited state $k > 0$ and $|\\langle k|H'|0\\rangle|^2 \\ge 0$, the sum is always $\\le 0$.", "Ground state always gets PUSHED DOWN by 2nd-order perturbation!", "Excited states can shift up or down due to competing level repulsions.", "$E_0^{(2)} = \\sum_{k>0} \\frac{|H'_{k0}|^2}{E_0^{(0)}-E_k^{(0)}} \\le 0$", "Ch. 5"),
        ("Variational Principle", "Part B", 2, "mcq", "For ANY normalized trial wavefunction $|\\psi_{\\text{trial}}\\rangle$, the Rayleigh-Ritz variational expectation value satisfies:", "$\\langle \\psi_{\\text{trial}}| \\hat{H} |\\psi_{\\text{trial}}\\rangle \\ge E_0$", ["$\\langle \\psi_{\\text{trial}}| \\hat{H} |\\psi_{\\text{trial}}\\rangle \\le E_0$", "$\\langle \\psi_{\\text{trial}}| \\hat{H} |\\psi_{\\text{trial}}\\rangle = E_1$", "Can be arbitrarily negative"], "Expanding $|\\psi_{\\text{trial}}\\rangle = \\sum c_n |n\\rangle$ gives $\\sum |c_n|^2 E_n \\ge E_0 \\sum |c_n|^2 = E_0$.", "Variational gives an UPPER bound to the ground state energy.", "First excited state bound requires orthogonality to the exact ground state.", "$\\langle H\\rangle_{\\text{trial}} \\ge E_0$", "Ch. 5"),
        ("Identical Particles", "Part B", 2, "mcq", "The total wavefunction of two identical fermions (half-integer spin) under particle exchange $1 \\leftrightarrow 2$ must be:", "Antisymmetric: $\\Psi(2,1) = -\\Psi(1,2)$", ["Symmetric: $\\Psi(2,1) = +\\Psi(1,2)$", "Zero everywhere", "Orthogonal to itself"], "By the spin-statistics theorem, fermions obey antisymmetric exchange, which directly implies the Pauli Exclusion Principle.", "Fermions Flip sign; Bosons Bear no sign flip.", "Only the TOTAL (spatial × spin) wavefunction must be antisymmetric!", "$\\Psi(2,1) = -\\Psi(1,2)$", "Ch. 7"),
        ("Time-Dependent PT", "Part C", 3, "mcq", "Fermi's Golden Rule states that the transition rate $W_{i\\to f}$ under a constant perturbation $H'$ into a continuum of density $\\rho(E_f)$ is:", "$W_{i\\to f} = \\frac{2\\pi}{\\hbar}|\\langle f|H'|i\\rangle|^2 \\rho(E_f)$", ["$W_{i\\to f} = \\frac{1}{\\hbar}|\\langle f|H'|i\\rangle| \\rho(E_f)$", "$W_{i\\to f} = \\frac{2\\pi}{\\hbar^2}|\\langle f|H'|i\\rangle|^2 \\rho(E_f)$", "$W_{i\\to f} = \\frac{\\hbar}{2\\pi}|\\langle f|H'|i\\rangle|^2 \\rho(E_f)$"], "Integrating $|c_f(t)|^2$ over final states around energy conservation produces the factor $2\\pi/\\hbar$ and linear time growth $P \\propto t$.", "Golden Rule: 2-pi-over-hbar × |matrix element|^2 × density of states.", "Check units: $[\\text{energy}^2]/([\\text{energy}\\cdot\\text{s}]\\cdot\\text{energy}) = \\text{s}^{-1}$!", "$W = \\frac{2\\pi}{\\hbar}|H'_{fi}|^2\\rho(E_f)$", "Ch. 5"),
        ("Scattering", "Part C", 3, "mcq", "By the Optical Theorem, the total scattering cross-section $\\sigma_{\\text{tot}}$ is related to the forward scattering amplitude $f(0)$ by:", "$\\sigma_{\\text{tot}} = \\frac{4\\pi}{k}\\,\\mathrm{Im}\\,f(0)$", ["$\\sigma_{\\text{tot}} = \\frac{4\\pi}{k}\\,\\mathrm{Re}\\,f(0)$", "$\\sigma_{\\text{tot}} = |f(0)|^2$", "$\\sigma_{\\text{tot}} = \\frac{2\\pi}{k^2}\\,\\mathrm{Im}\\,f(0)$"], "Unitarity (flux conservation) removes probability from the forward beam in exact proportion to $\\mathrm{Im}\\,f(0)$.", "Optical Theorem: Imaginary forward amplitude measures TOTAL shadow.", "Notice the First Born approximation gives a purely real $f(0)$, violating the optical theorem!", "$\\sigma_{\\text{tot}} = \\frac{4\\pi}{k}\\mathrm{Im}f(0)$", "Ch. 6"),
        ("Relativistic QM", "Part C", 3, "mcq", "The minimum dimensionality of the Dirac matrices $\\alpha_i, \\beta$ satisfying the Clifford algebra in $3+1$ spacetime dimensions is:", "$4 \\times 4$", ["$2 \\times 2$", "$3 \\times 3$", "$8 \\times 8$"], "The four anticommuting traceless Hermitian matrices with eigenvalues $\\pm 1$ require even dimension; $2\\times 2$ holds at most 3 (Pauli), so 4 matrices require $4\\times 4$ (bispinors).", "Dirac bispinor = 2 spin states × (particle + antiparticle) = 4 components.", "2×2 Pauli matrices can only anticommute three at a time.", "$4\\times 4$ Dirac matrices", "Ch. 8"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["quantum", st.lower().split()[0]])

    # Generator 1: 1D infinite square well energy levels & transitions
    for n in range(1, 14):
        for n2 in range(n + 1, 18):
            if b.unit_count(U) >= TARGETS[U]: break
            diff_n2 = n2 * n2 - n * n
            b.add_q(
                U, T, "1D Potentials", "Part B", 2, "numerical_mcq",
                f"In a 1D infinite square well with ground-state energy $E_1$, what is the photon energy emitted during a transition from $n = {n2}$ to $n = {n}$?",
                f"${diff_n2}\\,E_1$",
                [f"${n2 - n}\\,E_1$", f"${n2*n2 + n*n}\\,E_1$", f"${n2*n2}\\,E_1$"],
                f"Energy levels scale as $E_n = n^2 E_1$, so $\\Delta E = ({n2}^2 - {n}^2)E_1 = ({n2*n2} - {n*n})E_1 = {diff_n2}\\,E_1$.",
                "Box energies go as $n^2$: subtract the SQUARES, not $(n_2-n_1)^2$!",
                "Computing $(n_2 - n_1)^2 E_1$ instead of $(n_2^2 - n_1^2)E_1$.",
                "$\\Delta E = (n_2^2 - n_1^2)E_1$", REF[U], "Ch. 2", ["infinite-well", "levels"],
            )

    # Generator 2: 3D isotropic harmonic oscillator degeneracy (n+1)(n+2)/2
    for n in range(0, 18):
        for spin_deg in (1, 2):
            if b.unit_count(U) >= TARGETS[U]: break
            deg = ((n + 1) * (n + 2) // 2) * spin_deg
            lbl = "spin-1/2 fermion (including spin)" if spin_deg == 2 else "spinless particle"
            b.add_q(
                U, T, "Harmonic Oscillator", "Part C", 3, "numerical_mcq",
                f"What is the degeneracy of the energy level $E_{{{n}}} = ({n} + \\frac{{3}}{{2}})\\hbar\\omega$ of a 3D isotropic harmonic oscillator for a {lbl}?",
                f"${deg}$",
                [f"${deg + 1}$", f"${(n+1)*(n+1)*spin_deg}$", f"${max(1, deg // 2) if spin_deg==2 else (n+1)*(n+2)}$"],
                f"Spatial degeneracy in 3D is $\\binom{{n+2}}{{2}} = \\frac{{({n}+1)({n}+2)}}{{2}} = {(n+1)*(n+2)//2}$" + (f". Multiplying by $2s+1=2$ for spin-1/2 gives ${deg}$." if spin_deg == 2 else "."),
                "3D HO degeneracy = triangular number $(n+1)(n+2)/2$ (×2 if spin-1/2).",
                "Forgetting to divide by $2$ or confusing with Hydrogen $n^2$ degeneracy.",
                "$g_n = \\frac{(n+1)(n+2)}{2}$", REF[U], "Ch. 3", ["harmonic-oscillator", "degeneracy"],
            )

    # Generator 3: Hydrogen atom transition & energy (-13.6 / n^2 eV)
    for ni in range(2, 11):
        for nf in range(1, ni):
            if b.unit_count(U) >= TARGETS[U]: break
            de = 13.6 * (1 / (nf * nf) - 1 / (ni * ni))
            b.add_q(
                U, T, "Hydrogen Atom", "Part B", 2, "numerical_mcq",
                f"Compute the photon energy emitted when an electron in atomic hydrogen transitions from $n_i = {ni}$ to $n_f = {nf}$:",
                f"${fmt(de, 3)}\\,\\text{{eV}}$",
                [f"${fmt(13.6/(ni*ni), 3)}\\,\\text{{eV}}$", f"${fmt(13.6/(nf*nf), 3)}\\,\\text{{eV}}$", f"${fmt(de/2, 3)}\\,\\text{{eV}}$"],
                f"$\\Delta E = 13.6\\left(\\frac{{1}}{{{nf}^2}} - \\frac{{1}}{{{ni}^2}}\\right) = {fmt(de, 3)}\\,\\text{{eV}}$.",
                "Lyman→nf=1 (UV), Balmer→nf=2 (Vis), Paschen→nf=3 (IR).",
                "Reporting $|E_{n_i}|$ instead of the energy difference $E_{n_i} - E_{n_f}$.",
                "$\\Delta E = 13.6\\left(\\frac{1}{n_f^2}-\\frac{1}{n_i^2}\\right)\\text{eV}$", REF[U], "Ch. 4", ["hydrogen", "spectra"],
            )

    # Generator 4: Addition of angular momenta J_min to J_max and total states
    for j1_2 in range(1, 11):
        for j2_2 in range(1, j1_2 + 1):
            if b.unit_count(U) >= TARGETS[U]: break
            j1, j2 = j1_2 / 2, j2_2 / 2
            jmin = abs(j1 - j2)
            jmax = j1 + j2
            tot = int((2 * j1 + 1) * (2 * j2 + 1))
            def fj(x): return str(int(x)) if x == int(x) else f"{int(2*x)}/2"
            b.add_q(
                U, T, "Angular Momentum", "Part B", 2, "mcq",
                f"When coupling angular momenta $j_1 = {fj(j1)}$ and $j_2 = {fj(j2)}$, what is the total number of coupled basis states $|J, M\\rangle$ and range of $J$?",
                f"${tot}$ states; $J \\in [{fj(jmin)}, {fj(jmax)}]$",
                [f"${int(2*jmax+1)}$ states; $J \\in [{fj(jmin)}, {fj(jmax)}]$", f"${tot}$ states; $J \\in [0, {fj(jmax)}]$", f"${tot*2}$ states; $J \\in [{fj(jmin)}, {fj(jmax+1)}]$"],
                f"By dimension conservation, $\\sum_{{J=|j_1-j_2|}}^{{j_1+j_2}}(2J+1) = (2j_1+1)(2j_2+1) = {int(2*j1+1)}\\times{int(2*j2+1)} = {tot}$, with $J$ stepping by $1$ from ${fj(jmin)}$ to ${fj(jmax)}$.",
                "Product of multiplicities $(2j_1+1)(2j_2+1)$ MUST equal sum of $(2J+1)$!",
                "Writing $J_{\\min}=0$ when $j_1 \\neq j_2$.",
                "$|j_1-j_2| \\le J \\le j_1+j_2$", REF[U], "Ch. 3", ["angular-momentum", "clebsch-gordan"],
            )

    # Generator 5: Angular momentum eigenvalues L^2 and L_z^2
    for l in range(0, 12):
        for m in range(-l, l + 1):
            if b.unit_count(U) >= TARGETS[U]: break
            l2 = l * (l + 1)
            lz2 = m * m
            # <Lx^2> = <Ly^2> = 1/2 (<L^2> - <Lz^2>)
            lx2 = Fraction(l2 - lz2, 2)
            b.add_q(
                U, T, "Angular Momentum", "Part C", 3, "mcq",
                f"In the angular momentum eigenstate $|\\ell={l}, m={m}\\rangle$, what is the expectation value $\\langle L_x^2 \\rangle$ (in units of $\\hbar^2$)?",
                f"${lx2.numerator}/{lx2.denominator}$" if lx2.denominator != 1 else f"${lx2.numerator}$",
                [f"${l2 - lz2}$", f"${lz2}$", f"${l2}$"],
                f"By rotational symmetry around $z$, $\\langle L_x^2 \\rangle = \\langle L_y^2 \\rangle = \\frac{{1}}{{2}}[\\ell(\\ell+1) - m^2]\\hbar^2 = \\frac{{1}}{{2}}({l2} - {lz2})\\hbar^2 = {lx2}\\hbar^2$.",
                "Lx-squared = half of (L-squared minus Lz-squared)!",
                "Forgetting to divide by $2$ (giving $\\langle L_x^2 + L_y^2 \\rangle$ instead).",
                "$\\langle L_x^2\\rangle = \\frac{\\hbar^2}{2}[\\ell(\\ell+1)-m^2]$", REF[U], "Ch. 3", ["angular-momentum", "expectation"],
            )

    # Generator 6: Harmonic oscillator <x^2> or delta_x*delta_p = (n + 1/2) hbar
    for n in range(0, 30):
        for mode in ("uncertainty", "virial"):
            if b.unit_count(U) >= TARGETS[U]: break
            if mode == "uncertainty":
                val = Fraction(2 * n + 1, 2)
                b.add_q(
                    U, T, "Harmonic Oscillator", "Part B", 2, "mcq",
                    f"For the $n = {n}$ stationary eigenstate of a 1D quantum harmonic oscillator, what is the uncertainty product $\\Delta x\\,\\Delta p$ (in units of $\\hbar$)?",
                    f"${val.numerator}/{val.denominator}$",
                    [f"${n}$", f"${n + 1}$", f"${2*n + 1}$"],
                    f"For the harmonic oscillator, $\\Delta x\\,\\Delta p = (n + \\frac{{1}}{{2}})\\hbar = \\frac{{{2*n+1}}}{{2}}\\hbar$. Only $n=0$ saturates the minimum $\\hbar/2$.",
                    "Only ground state $n=0$ hits the minimum uncertainty $\\hbar/2$!",
                    "Answering $1/2$ for excited states $n > 0$.",
                    "$\\Delta x\\,\\Delta p = (n+1/2)\\hbar$", REF[U], "Ch. 2", ["harmonic-oscillator", "uncertainty"],
                )
            else:
                e_val = Fraction(2 * n + 1, 4)
                b.add_q(
                    U, T, "Harmonic Oscillator", "Part B", 2, "mcq",
                    f"In the $n = {n}$ state of a 1D harmonic oscillator, the virial theorem gives the average potential energy $\\langle V \\rangle$ (in units of $\\hbar\\omega$) as:",
                    f"${e_val.numerator}/{e_val.denominator}$",
                    [f"${2*n+1}/2$", f"${n}$", f"${n+1}/2$"],
                    f"For $V \\propto x^2$, the virial theorem yields $\\langle T \\rangle = \\langle V \\rangle = E_n / 2 = \\frac{{{2*n+1}}}{{4}}\\hbar\\omega$.",
                    "Quadratic potential splits energy 50/50 between kinetic and potential.",
                    "Reporting full energy $(n+1/2)\\hbar\\omega$ instead of half.",
                    "$\\langle T\\rangle = \\langle V\\rangle = \\frac{1}{2}E_n$", REF[U], "Ch. 2", ["virial", "harmonic-oscillator"],
                )

    # Generator 7: 2D infinite square box energies (nx^2 + ny^2) E_0
    for nx in range(1, 12):
        for ny in range(nx, 14):
            e_sum = nx*nx + ny*ny
            deg_2d = 2 if nx != ny else 1
            b.add_q(
                U, T, "1D & 2D Potentials", "Part B", 2, "numerical_mcq",
                f"A particle sits in a 2D square infinite potential well of side $L$ with $E_0 = \\pi^2\\hbar^2/(2mL^2)$. For quantum numbers $(n_x, n_y) = ({nx}, {ny})$, what is its energy in units of $E_0$?",
                f"${e_sum}$",
                [f"${(nx+ny)**2}$", f"${nx*nx*ny*ny}$", f"${e_sum + deg_2d}$"],
                f"$E_{{n_x,n_y}} = (n_x^2 + n_y^2)E_0 = ({nx}^2 + {ny}^2)E_0 = {e_sum}E_0$ (spatial degeneracy from swap: ${deg_2d}$).",
                "Square well sums squares: $n_x^2 + n_y^2$ (note $(1,7)$ and $(5,5)$ give accidental degeneracy $50$!).",
                "Squaring the sum $(n_x+n_y)^2$ instead of summing the squares.",
                "$E_{n_x,n_y}=(n_x^2+n_y^2)E_0$", REF[U], "Ch. 4", ["2d-box", "degeneracy"],
            )

    # Generator 8: Non-relativistic de Broglie wavelength of electrons accelerated through V volts
    for V in range(10, 500, 5):
        lam_pm = 1226.4 / math.sqrt(V)
        b.add_q(
            U, T, "Wave-Particle Duality", "Part B", 1, "numerical_mcq",
            f"An electron is accelerated from rest through a potential difference $V = {V}\\,\\text{{V}}$. Estimate its de Broglie wavelength ($\\lambda \\approx 1226.4/\\sqrt{{V}}\\,\\text{{pm}}$):",
            f"${fmt(lam_pm, 2)}\\,\\text{{pm}}$",
            [f"${fmt(lam_pm*2, 2)}\\,\\text{{pm}}$", f"${fmt(1226.4/V, 2)}\\,\\text{{pm}}$", f"${fmt(lam_pm/2, 2)}\\,\\text{{pm}}$"],
            f"$\\lambda = h/\\sqrt{{2meV}} = 1226.4/\\sqrt{{{V}}} = {fmt(lam_pm, 2)}\\,\\text{{pm}}$.",
            "Shortcut: $\\lambda_e \\approx 12.27/\\sqrt{V}\\,\\text{\\AA}$ (at 100 V → $1.23\\,\\text{\\AA}$).",
            "Dividing by $V$ instead of $\\sqrt{V}$.",
            "$\\lambda = h/\\sqrt{2meV}$", REF[U], "Ch. 1", ["de-broglie", "electrons"],
        )

    # Generator 9: Hydrogen Bohr radius r_n = n^2 * 0.529 / Z Å
    for Z in (1, 2, 3, 4):
        for n in range(1, 10):
            rn = (n * n * 0.529) / Z
            b.add_q(
                U, T, "Hydrogen Atom", "Part B", 1, "numerical_mcq",
                f"Compute the Bohr orbital radius $r_n$ for a hydrogenic ion with nuclear charge $Z = {Z}$ in shell $n = {n}$ ($a_0 = 0.529\\,\\text{{\\AA}}$):",
                f"${fmt(rn, 3)}\\,\\text{{\\AA}}$",
                [f"${fmt(n*0.529/Z, 3)}\\,\\text{{\\AA}}$", f"${fmt(rn*Z*Z, 3)}\\,\\text{{\\AA}}$", f"${fmt(rn*2, 3)}\\,\\text{{\\AA}}$"],
                f"$r_n = \\frac{{n^2}}{{Z}}a_0 = \\frac{{{n}^2}}{{{Z}}}(0.529) = {fmt(rn, 3)}\\,\\text{{\\AA}}$.",
                "Radius scales as $n^2/Z$; Energy scales as $-Z^2/n^2$.",
                "Using $n/Z$ instead of $n^2/Z$.",
                "$r_n = \\frac{n^2 a_0}{Z}$", REF[U], "Ch. 4", ["hydrogen", "bohr"],
            )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 4 got {b.unit_count(U)} < {TARGETS[U]}"


def build_unit5(b: BankBuilder):
    U = 5
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Maxwell Relations", "Part B", 2, "mcq", "From the Helmholtz free energy differential $dF = -S\\,dT - P\\,dV$, the corresponding Maxwell relation is:", "$\\left(\\frac{\\partial S}{\\partial V}\\right)_T = \\left(\\frac{\\partial P}{\\partial T}\\right)_V$", ["$\\left(\\frac{\\partial S}{\\partial V}\\right)_T = -\\left(\\frac{\\partial P}{\\partial T}\\right)_V$", "$\\left(\\frac{\\partial T}{\\partial V}\\right)_S = \\left(\\frac{\\partial P}{\\partial S}\\right)_V$", "$\\left(\\frac{\\partial S}{\\partial P}\\right)_T = \\left(\\frac{\\partial V}{\\partial T}\\right)_P$"], "Equality of mixed second partials $\\partial^2 F/(\\partial V\\partial T) = \\partial^2 F/(\\partial T\\partial V)$ cancels the two minus signs to yield $(\\partial S/\\partial V)_T = (\\partial P/\\partial T)_V$.", "Thermodynamic Square: 'Good Physicists Have Studied Under Very Fine Teachers' (G,P,H,S,U,V,F,T).", "Watch signs: $dG = -SdT + VdP$ gives a MINUS sign on $(\\partial S/\\partial P)_T = -(\\partial V/\\partial T)_P$.", "$(\\partial S/\\partial V)_T = (\\partial P/\\partial T)_V$", "Ch. 1"),
        ("Quantum Statistics", "Part C", 3, "mcq", "For a 3D ideal relativistic boson gas (photon gas) obeying $\\epsilon = pc$, the radiation energy density $u(T)$ scales with temperature as:", "$u(T) \\propto T^4$", ["$u(T) \\propto T^3$", "$u(T) \\propto T^{5/2}$", "$u(T) \\propto T^2$"], "Stefan-Boltzmann law: $u = \\frac{\\pi^2 k_B^4}{15\\hbar^3 c^3}T^4$, while photon number density scales as $n \\propto T^3$ and entropy as $s \\propto T^3$.", "In $d$ dims: $\\epsilon \\propto p^s \\implies u \\propto T^{1+d/s}$ (for $d=3,s=1 \\to T^4$).", "Confusing number density ($T^3$) with energy density ($T^4$).", "$u \\propto T^{1 + d/s}$", "Ch. 7"),
        ("Bose-Einstein Condensation", "Part C", 3, "mcq", "For a non-relativistic 3D ideal Bose gas ($\\epsilon = p^2/2m$), the condensate fraction $N_0/N$ below $T_c$ varies as:", "$1 - (T/T_c)^{3/2}$", ["$1 - (T/T_c)^{3}$", "$1 - (T/T_c)^{2}$", "$1 - (T/T_c)^{1/2}$"], "The excited-state capacity is $N_{\\text{ex}} = N (T/T_c)^{3/2}$, so the macroscopically occupied ground state holds $N_0/N = 1 - (T/T_c)^{3/2}$.", "BEC in 3D NR: $T^{3/2}$; in 3D UR ($\\epsilon=pc$): $T^3$.", "No BEC occurs in 1D or 2D for uniform non-relativistic ideal bosons!", "$N_0/N = 1 - (T/T_c)^{3/2}$", "Ch. 7"),
        ("Ising Model", "Part C", 3, "mcq", "Does the 1D Ising model with short-range nearest-neighbor coupling $J > 0$ exhibit a spontaneous ferromagnetic phase transition at any finite $T > 0$?", "No; the critical temperature is $T_c = 0$", ["Yes; at $k_B T_c = 2J$", "Yes; at $k_B T_c = J/\\ln(1+\\sqrt{2})$", "Yes; at $k_B T_c = 4J$"], "By Peierls' energy-entropy argument, flipping a domain costs $\\Delta E = 2J$ while gaining entropy $\\Delta S = k_B \\ln L$, so $\\Delta F = 2J - k_B T\\ln L < 0$ for large $L$ at any $T > 0$.", "1D short-range Ising never orders at $T > 0$; 2D Ising orders at $k_B T_c = 2J/\\ln(1+\\sqrt{2})$.", "Mean-field theory wrongly predicts $k_B T_c = zJ = 2J$ in 1D!", "1D Ising: $T_c = 0$", "Ch. 13"),
        ("Fermi Gas", "Part B", 2, "mcq", "For a 3D non-relativistic ideal Fermi gas at $T = 0$, the average energy per particle $\\langle E \\rangle$ in terms of the Fermi energy $E_F$ is:", "$\\frac{3}{5} E_F$", ["$\\frac{1}{2} E_F$", "$\\frac{3}{4} E_F$", "$\\frac{2}{3} E_F$"], "Since density of states $g(\\epsilon) \\propto \\epsilon^{1/2}$, $\\langle E \\rangle = \\frac{\\int_0^{E_F} \\epsilon^{3/2} d\\epsilon}{\\int_0^{E_F} \\epsilon^{1/2} d\\epsilon} = \\frac{3}{5} E_F$.", "3D NR Fermi mean energy = 3/5 $E_F$; 2D NR = 1/2 $E_F$; 3D UR = 3/4 $E_F$.", "Don't assume $1/2 E_F$ (that is 2D, not 3D!).", "$\\langle E\\rangle = \\frac{3}{5}E_F$ (3D NR)", "Ch. 8"),
        ("Ensembles", "Part B", 2, "mcq", "In the canonical ensemble with partition function $Z(T,V,N)$, the Helmholtz free energy $F$ equals:", "$-k_B T \\ln Z$", ["$+k_B T \\ln Z$", "$-k_B T^2 \\frac{\\partial \\ln Z}{\\partial T}$", "$-\\frac{\\partial \\ln Z}{\\partial \\beta}$"], "From statistical entropy and internal energy $U = -\\partial\\ln Z/\\partial\\beta$, $F = U - TS = -k_B T \\ln Z$.", "F = minus kT ln Z; U = minus d(ln Z)/d(beta).", "Confusing $F$ with internal energy $U = k_B T^2 \\partial\\ln Z/\\partial T$.", "$F = -k_B T \\ln Z$", "Ch. 3"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["statmech", st.lower().split()[0]])

    # Generator 1: Carnot efficiency & COP
    for tc in range(150, 420, 15):
        for th in range(tc + 60, tc + 660, 40):
            if b.unit_count(U) >= TARGETS[U]: break
            eff = (1 - tc / th) * 100
            cop = tc / (th - tc)
            b.add_q(
                U, T, "Thermodynamics", "Part B", 1, "numerical_mcq",
                f"A reversible Carnot engine operates between $T_H = {th}\\,\\text{{K}}$ and $T_C = {tc}\\,\\text{{K}}$. What is its thermal efficiency $\\eta$?",
                f"${fmt(eff, 2)}\\%$",
                [f"${fmt((tc/th)*100, 2)}\\%$", f"${fmt(cop, 2)}\\%$", f"${fmt(min(99.9, eff+10), 2)}\\%$"],
                f"$\\eta = 1 - T_C/T_H = 1 - {tc}/{th} = {fmt(eff, 2)}\\%$.",
                "Always convert temperatures to Kelvin before taking $T_C/T_H$.",
                "Answering $T_C/T_H$ (fraction rejected) instead of $1 - T_C/T_H$.",
                "$\\eta = 1 - T_C/T_H$", REF[U], "Ch. 1", ["carnot", "efficiency"],
            )

    # Generator 2: Two-level system partition function / average energy
    for b_eps_10 in range(1, 25):
        for g1 in (1, 2, 3):
            for g2 in (1, 2, 3):
                if b.unit_count(U) >= TARGETS[U]: break
                x = b_eps_10 / 10.0
                z = g1 + g2 * math.exp(-x)
                u_frac = (g2 * math.exp(-x)) / z
                b.add_q(
                    U, T, "Canonical Ensemble", "Part C", 3, "numerical_mcq",
                    f"A system has two energy levels: $0$ (degeneracy $g_0={g1}$) and $\\epsilon$ (degeneracy $g_1={g2}$). At $\\beta\\epsilon = {x:.1f}$, find the average energy $\\langle E \\rangle / \\epsilon$:",
                    f"${fmt(u_frac, 4)}$",
                    [f"${fmt(1 - u_frac, 4)}$", f"${fmt(math.exp(-x)/(1+math.exp(-x)), 4)}$", f"${fmt(min(0.999, u_frac*1.5), 4)}$"],
                    f"$Z = {g1} + {g2}e^{{-{x:.1f}}} = {fmt(z, 4)}$. Thus $\\langle E\\rangle/\\epsilon = \\frac{{{g2}e^{{-{x:.1f}}}}}{{{fmt(z, 4)}}} = {fmt(u_frac, 4)}$.",
                    "Include degeneracies in BOTH numerator and denominator of Boltzmann average!",
                    "Ignoring $g_0$ and $g_1$ (using $e^{-x}/(1+e^{-x})$).",
                    "$\\langle E\\rangle = \\frac{g_1\\epsilon e^{-\\beta\\epsilon}}{g_0 + g_1 e^{-\\beta\\epsilon}}$", REF[U], "Ch. 3", ["canonical", "two-level"],
                )

    # Generator 3: 1D Random Walk RMS displacement sqrt(N) * L
    for N in (16, 25, 36, 49, 64, 81, 100, 144, 169, 196, 225, 256, 400):
        for step in (2, 3, 4, 5, 6, 8, 10):
            if b.unit_count(U) >= TARGETS[U]: break
            rms = math.sqrt(N) * step
            b.add_q(
                U, T, "Random Walk", "Part B", 2, "numerical_mcq",
                f"A particle executes a symmetric 1D random walk taking $N = {N}$ independent steps of length $\\ell = {step}\\,\\text{{nm}}$. What is its root-mean-square displacement $x_{{\\text{{rms}}}}$?",
                f"${fmt(rms, 2)}\\,\\text{{nm}}$",
                [f"${fmt(N*step, 2)}\\,\\text{{nm}}$", f"${fmt(N*step*step, 2)}\\,\\text{{nm}}$", f"${fmt(rms/2, 2)}\\,\\text{{nm}}$"],
                f"Mean displacement is $0$, variance is $\\langle x^2 \\rangle = N\\ell^2 = {N}\\times{step*step}$, so $x_{{\\text{{rms}}}} = \\sqrt{{N}}\\,\\ell = {fmt(math.sqrt(N))}\\times{step} = {fmt(rms, 2)}\\,\\text{{nm}}$.",
                "Diffusive scaling: distance grows as $\\sqrt{N}$, NOT linearly as $N$.",
                "Confusing variance $N\\ell^2$ with RMS displacement $\\sqrt{N}\\ell$.",
                "$x_{\\text{rms}} = \\sqrt{N}\\ell$", REF[U], "Ch. 15", ["random-walk", "diffusion"],
            )

    # Generator 4: Adiabatic expansion T2 = T1 * (V1/V2)^{gamma-1}
    for t1 in (300, 400, 500, 600, 800):
        for vr in (2, 3, 4, 5, 8):
            for gas, gam in [("monatomic", 5/3), ("diatomic", 7/5)]:
                if b.unit_count(U) >= TARGETS[U]: break
                t2 = t1 * (1 / vr)**(gam - 1)
                b.add_q(
                    U, T, "Thermodynamics", "Part B", 2, "numerical_mcq",
                    f"An ideal {gas} gas ($\\gamma = {fmt(gam, 2)}$) at $T_1 = {t1}\\,\\text{{K}}$ expands adiabatically and reversibly to ${vr}\\times$ its initial volume. What is the final temperature $T_2$?",
                    f"${fmt(t2, 2)}\\,\\text{{K}}$",
                    [f"${fmt(t1/vr, 2)}\\,\\text{{K}}$", f"${fmt(t1*(vr**(gam-1)), 2)}\\,\\text{{K}}$", f"${fmt(t1*(1/vr)**gam, 2)}\\,\\text{{K}}$"],
                    f"Using $TV^{{\\gamma-1}} = \\text{{const}}$, $T_2 = {t1}\\cdot (1/{vr})^{{{fmt(gam-1, 2)}}} = {fmt(t2, 2)}\\,\\text{{K}}$.",
                    "Adiabatic expansion cools the gas ($T_2 < T_1$); use exponent $\\gamma - 1$!",
                    "Using $\\gamma$ instead of $\\gamma - 1$ in $TV^{\\gamma-1}$.",
                    "$TV^{\\gamma-1} = \\text{const}$", REF[U], "Ch. 1", ["adiabatic", "thermodynamics"],
                )

    # Generator 5: Stefan-Boltzmann power ratio (T2/T1)^4
    for t1 in range(250, 650, 50):
        for mult in range(2, 9):
            if b.unit_count(U) >= TARGETS[U]: break
            ratio = mult ** 4
            b.add_q(
                U, T, "Blackbody Radiation", "Part B", 1, "numerical_mcq",
                f"If the absolute temperature of a blackbody increases from $T_1 = {t1}\\,\\text{{K}}$ to $T_2 = {t1*mult}\\,\\text{{K}}$, by what factor does its total radiated power increase?",
                f"${ratio}$",
                [f"${mult**3}$", f"${mult**2}$", f"${mult}$"],
                f"By the Stefan-Boltzmann law $P \\propto T^4$, the factor is $({mult})^4 = {ratio}$.",
                "Power goes as $T^4$; peak frequency goes as $T$; photon density goes as $T^3$.",
                "Using $T^3$ (number density) instead of $T^4$ (energy power).",
                "$P = \\sigma A T^4$", REF[U], "Ch. 7", ["blackbody", "stefan-boltzmann"],
            )

    # Generator 6: Equipartition internal energy U = (f/2) n R T
    for f_deg in (3, 5, 6, 7):
        for n_mol in range(1, 6):
            for T_k in (200, 300, 400, 500):
                if b.unit_count(U) >= TARGETS[U]: break
                u_kj = (f_deg / 2) * n_mol * 8.314 * T_k / 1000
                b.add_q(
                    U, T, "Kinetic Theory", "Part B", 1, "numerical_mcq",
                    f"Using equipartition, compute the internal energy of $n = {n_mol}$ mol of an ideal gas with $f = {f_deg}$ quadratic degrees of freedom at $T = {T_k}\\,\\text{{K}}$ ($R=8.314\\,\\text{{J/(mol K)}}$):",
                    f"${fmt(u_kj, 3)}\\,\\text{{kJ}}$",
                    [f"${fmt(u_kj*2, 3)}\\,\\text{{kJ}}$", f"${fmt(u_kj/f_deg*3, 3)}\\,\\text{{kJ}}$", f"${fmt(u_kj*0.5, 3)}\\,\\text{{kJ}}$"],
                    f"Each quadratic mode carries $\\frac{{1}}{{2}}k_B T$, so $U = \\frac{{f}}{{2}}nRT = \\frac{{{f_deg}}}{{2}}({n_mol})(8.314)({T_k}) = {fmt(u_kj, 3)}\\,\\text{{kJ}}$.",
                    "Equipartition: $\\frac{1}{2}RT$ per quadratic term per mole.",
                    "Omitting the factor of $1/2$ (reporting $fnRT$).",
                    "$U = \\frac{f}{2}nRT$", REF[U], "Ch. 4", ["equipartition", "ideal-gas"],
                )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 5 got {b.unit_count(U)} != {TARGETS[U]}"


def build_unit6(b: BankBuilder):
    U = 6
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Op-Amp", "Part B", 2, "mcq", "For an ideal inverting operational amplifier with input resistor $R_1$ and feedback resistor $R_f$, the closed-loop voltage gain is:", "$A_v = -\\frac{R_f}{R_1}$", ["$A_v = 1 + \\frac{R_f}{R_1}$", "$A_v = +\\frac{R_f}{R_1}$", "$A_v = -\\frac{R_1}{R_f}$"], "Virtual ground sets $V_- = V_+ = 0$, so $I = V_{\\text{in}}/R_1 = -V_{\\text{out}}/R_f$, yielding $A_v = -R_f/R_1$.", "Inverting = minus Rf/R1; Non-inverting = 1 + Rf/R1.", "Forgetting the $180^\\circ$ phase inversion (minus sign).", "$A_v = -R_f/R_1$", "Ch. 10"),
        ("Op-Amp", "Part B", 2, "mcq", "For an ideal op-amp, the Common-Mode Rejection Ratio (CMRR) and input impedance are respectively:", "Infinite and infinite", ["Zero and infinite", "Infinite and zero", "Unity and zero"], "An ideal op-amp rejects identical signals at both inputs ($A_{cm}=0 \\implies \\text{CMRR}=\\infty$) and draws zero input current ($Z_{\\text{in}}=\\infty$, $Z_{\\text{out}}=0$).", "Ideal Op-Amp: Infinite Gain, Impedance, CMRR, Bandwidth; ZERO Output Z & Offset.", "Real op-amps have finite CMRR (~80–120 dB) and non-zero bias current.", "$\\text{CMRR}=20\\log_{10}|A_d/A_{cm}|$", "Ch. 10"),
        ("Digital Electronics", "Part B", 2, "mcq", "De Morgan's theorem states that $\\overline{A \\cdot B}$ is logically equivalent to:", "$\\overline{A} + \\overline{B}$", ["$\\overline{A} \\cdot \\overline{B}$", "$A + \\overline{B}$", "$\\overline{A + B}$"], "Break the bar and change the operator: a NAND gate acts identically to a bubbled-input OR gate.", "Break the line, change the sign (AND↔OR).", "Do not confuse $\\overline{A\\cdot B}$ with $\\overline{A}\\cdot\\overline{B}$ (which is NOR).", "$\\overline{AB} = \\bar{A}+\\bar{B}$", "Ch. 2"),
        ("Digital Electronics", "Part B", 2, "mcq", "The characteristic equation of a JK flip-flop is:", "$Q_{n+1} = J\\overline{Q}_n + \\overline{K}Q_n$", ["$Q_{n+1} = JQ_n + K\\overline{Q}_n$", "$Q_{n+1} = J\\oplus K$", "$Q_{n+1} = S + \\overline{R}Q_n$"], "When $J=1, K=0$ it sets ($Q_{n+1}=1$); $J=0, K=1$ resets ($0$); $J=K=0$ holds ($Q_n$); $J=K=1$ toggles ($\\overline{Q}_n$).", "JK: 'J likes Q-bar, K-bar likes Q.'", "Check toggle: plug $J=1,K=1 \\implies \\overline{Q}_n$.", "$Q_{n+1}=J\\bar{Q}_n+\\bar{K}Q_n$", "Ch. 7"),
        ("Experimental Methods", "Part C", 3, "mcq", "A lock-in amplifier extracts weak periodic signals buried in broadband noise using:", "Phase-sensitive detection (multiplying by a reference wave and low-pass filtering)", ["High-pass differentiation only", "Simple full-wave rectification", "Increasing supply voltage"], "By shifting the signal at frequency $f_{\\text{ref}}$ to DC and rejecting all other frequencies via a narrow low-pass filter, SNR improves by orders of magnitude.", "Lock-in = multiply by reference + narrow low-pass filter around DC.", "It requires a clean frequency/phase reference synchronized with the modulation.", "PSD + LPF", "Ch. 15"),
        ("Microprocessor 8085", "Part B", 2, "mcq", "In the 8085 microprocessor, the Program Counter (PC) and Stack Pointer (SP) are each:", "16-bit registers", ["8-bit registers", "32-bit registers", "4-bit registers"], "Because the 8085 has a 16-bit address bus (64 KB memory space), both PC and SP must hold 16-bit addresses.", "8085 data bus = 8-bit; address bus, PC, SP = 16-bit.", "General purpose registers (B,C,D,E,H,L,A) are 8-bit individually.", "PC, SP = 16-bit", "Ch. 12"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["electronics", st.lower().split()[0]])

    # Generator 1: Inverting / Non-inverting op-amp gain
    for r1 in (1, 2, 4, 5, 10):
        for rf in (10, 20, 40, 50, 100, 150, 200):
            for mode in ("inverting", "non-inverting"):
                if b.unit_count(U) >= TARGETS[U]: break
                gain = (-rf / r1) if mode == "inverting" else (1 + rf / r1)
                b.add_q(
                    U, T, "Op-Amp", "Part B", 1, "numerical_mcq",
                    f"An ideal {mode} op-amp has $R_1 = {r1}\\,\\text{{k}}\\Omega$ and $R_f = {rf}\\,\\text{{k}}\\Omega$. What is its closed-loop voltage gain $A_v$?",
                    f"${fmt(gain, 2)}$",
                    [f"${fmt(-gain if mode=='inverting' else rf/r1, 2)}$", f"${fmt(1 - rf/r1, 2)}$", f"${fmt(r1/rf, 3)}$"],
                    f"For an ideal {mode} configuration, $A_v = {'-R_f/R_1' if mode=='inverting' else '1 + R_f/R_1'} = {fmt(gain, 2)}$.",
                    "Non-inverting ALWAYS adds $+1$ and stays positive; inverting is strictly $-R_f/R_1$.",
                    "Mixing up inverting and non-inverting formulas.",
                    "$A_v=-R_f/R_1$ or $1+R_f/R_1$", REF[U], "Ch. 10", ["op-amp", "gain"],
                )

    # Generator 2: RC low-pass cutoff frequency f_c = 1 / (2*pi*R*C)
    for r_kohm in (1, 2, 4.7, 10, 22, 47, 100):
        for c_nf in (1, 4.7, 10, 22, 47, 100, 220):
            if b.unit_count(U) >= TARGETS[U]: break
            fc = 1 / (2 * math.pi * (r_kohm * 1e3) * (c_nf * 1e-9))
            b.add_q(
                U, T, "Op-Amp", "Part B", 2, "numerical_mcq",
                f"A first-order RC filter has $R = {r_kohm}\\,\\text{{k}}\\Omega$ and $C = {c_nf}\\,\\text{{nF}}$. What is its $-3\\,\\text{{dB}}$ cutoff frequency $f_c$?",
                f"${fmt(fc, 2)}\\,\\text{{Hz}}$",
                [f"${fmt(fc*2*math.pi, 2)}\\,\\text{{Hz}}$", f"${fmt(fc/2, 2)}\\,\\text{{Hz}}$", f"${fmt(fc*1.414, 2)}\\,\\text{{Hz}}$"],
                f"$f_c = \\frac{{1}}{{2\\pi RC}} = \\frac{{1}}{{2\\pi ({r_kohm}\\times10^3)({c_nf}\\times10^{{-9}})}} = {fmt(fc, 2)}\\,\\text{{Hz}}$.",
                "Don't confuse angular $\\omega_c = 1/(RC)$ with linear $f_c = 1/(2\\pi RC)$.",
                "Omitting the $2\\pi$ factor gives $\\omega_c$ in rad/s, not Hz.",
                "$f_c = \\frac{1}{2\\pi RC}$", REF[U], "Ch. 11", ["filter", "rc"],
            )

    # Generator 3: 555 timer astable frequency f = 1.44 / ((RA + 2*RB)*C)
    for ra_k in (1, 2, 5, 10, 20):
        for rb_k in (1, 5, 10, 22, 47):
            for c_uf in (0.1, 1, 10):
                if b.unit_count(U) >= TARGETS[U]: break
                f_hz = 1.44 / ((ra_k + 2 * rb_k) * 1e3 * c_uf * 1e-6)
                b.add_q(
                    U, T, "ADC/DAC & 555", "Part B", 2, "numerical_mcq",
                    f"An astable 555 timer uses $R_A = {ra_k}\\,\\text{{k}}\\Omega$, $R_B = {rb_k}\\,\\text{{k}}\\Omega$, and $C = {c_uf}\\,\\mu\\text{{F}}$. Estimate its oscillation frequency $f$:",
                    f"${fmt(f_hz, 2)}\\,\\text{{Hz}}$",
                    [f"${fmt(1.44/((ra_k+rb_k)*1e3*c_uf*1e-6), 2)}\\,\\text{{Hz}}$", f"${fmt(f_hz/2, 2)}\\,\\text{{Hz}}$", f"${fmt(f_hz*2, 2)}\\,\\text{{Hz}}$"],
                    f"$f = \\frac{{1.44}}{{(R_A + 2R_B)C}} = \\frac{{1.44}}{{({ra_k}+{2*rb_k})\\times10^3 \\times {c_uf}\\times10^{{-6}}}} = {fmt(f_hz, 2)}\\,\\text{{Hz}}$.",
                    "555 astable: charge through $R_A+R_B$, discharge through $R_B$ → $R_A+2R_B$!",
                    "Using $R_A + R_B$ instead of $R_A + 2R_B$.",
                    "$f = \\frac{1.44}{(R_A+2R_B)C}$", REF[U], "Ch. 16", ["555-timer", "oscillator"],
                )

    # Generator 4: DAC resolution & full-scale step size
    for bits in range(4, 17):
        for vref in (5, 10, 12, 15, 3.3):
            if b.unit_count(U) >= TARGETS[U]: break
            step_mv = (vref / (2**bits)) * 1000
            b.add_q(
                U, T, "ADC/DAC", "Part B", 2, "numerical_mcq",
                f"What is the voltage resolution (LSB step size) of a ${bits}$-bit DAC with reference voltage $V_{{\\text{{ref}}}} = {vref}\\,\\text{{V}}$?",
                f"${fmt(step_mv, 4)}\\,\\text{{mV}}$",
                [f"${fmt(step_mv*2, 4)}\\,\\text{{mV}}$", f"${fmt(vref*1000/bits, 3)}\\,\\text{{mV}}$", f"${fmt(step_mv/2, 4)}\\,\\text{{mV}}$"],
                f"Resolution $= V_{{\\text{{ref}}}} / 2^n = {vref} / 2^{{{bits}}} = {fmt(step_mv, 4)}\\,\\text{{mV}}$ (or $V_{{\\text{{ref}}}}/(2^n - 1)$ for normalized full-scale).",
                "Each extra bit HALVES the quantization step size.",
                "Dividing by $n$ instead of $2^n$.",
                "$\\Delta V = V_{\\text{ref}}/2^n$", REF[U], "Ch. 14", ["dac", "resolution"],
            )

    # Generator 5: BJT collector current & emitter current (beta, IB)
    for beta in (50, 80, 100, 120, 150, 200):
        for ib_ua in range(10, 110, 10):
            if b.unit_count(U) >= TARGETS[U]: break
            ic_ma = beta * ib_ua / 1000
            alpha = beta / (beta + 1)
            b.add_q(
                U, T, "BJT Amplifiers", "Part B", 1, "numerical_mcq",
                f"A BJT operating in the active region has $\\beta = {beta}$ and base current $I_B = {ib_ua}\\,\\mu\\text{{A}}$. Find the collector current $I_C$ and $\\alpha$:",
                f"$I_C = {fmt(ic_ma, 3)}\\,\\text{{mA}},\\; \\alpha = {fmt(alpha, 4)}$",
                [f"$I_C = {fmt(ic_ma + ib_ua/1000, 3)}\\,\\text{{mA}},\\; \\alpha = {fmt(alpha, 4)}$", f"$I_C = {fmt(ic_ma, 3)}\\,\\text{{mA}},\\; \\alpha = {fmt(1/alpha, 4)}$", f"$I_C = {fmt(ic_ma*2, 3)}\\,\\text{{mA}},\\; \\alpha = {fmt(alpha, 4)}$"],
                f"$I_C = \\beta I_B = {beta}\\times{ib_ua}\\,\\mu\\text{{A}} = {fmt(ic_ma, 3)}\\,\\text{{mA}}$, and $\\alpha = \\beta/(\\beta+1) = {fmt(alpha, 4)}$.",
                "Always $\\alpha < 1 < \\beta$, and $I_E = I_C + I_B = (\\beta+1)I_B$.",
                "Reporting $I_E$ instead of $I_C$, or $\\alpha = \\beta/(\\beta-1)$.",
                "$I_C = \\beta I_B,\\; \\alpha=\\frac{\\beta}{\\beta+1}$", REF[U], "Ch. 4", ["bjt", "transistor"],
            )

    # Generator 6: Error propagation for f = x^a y^b
    for a in range(1, 5):
        for b_exp in range(1, 5):
            for ex in (1, 2, 3):
                for ey in (1, 2, 3):
                    if b.unit_count(U) >= TARGETS[U]: break
                    tot_pct = math.sqrt((a * ex)**2 + (b_exp * ey)**2)
                    b.add_q(
                        U, T, "Error Analysis", "Part B", 2, "numerical_mcq",
                        f"If $Z = x^{{{a}}} y^{{{b_exp}}}$ and independent relative errors are $\\delta x/x = {ex}\\%$ and $\\delta y/y = {ey}\\%$, what is the combined standard uncertainty $\\delta Z / Z$?",
                        f"${fmt(tot_pct, 2)}\\%$",
                        [f"${fmt(a*ex + b_exp*ey, 2)}\\%$", f"${fmt(math.sqrt(ex*ex + ey*ey), 2)}\\%$", f"${fmt(tot_pct/2, 2)}\\%$"],
                        f"For independent variables, add weighted relative errors in quadrature: $\\delta Z/Z = \\sqrt{{({a}\\cdot{ex})^2 + ({b_exp}\\cdot{ey})^2}} = {fmt(tot_pct, 2)}\\%$.",
                        "Exponents multiply fractional errors BEFORE squaring in quadrature!",
                        "Adding linearly gives the worst-case bound, not standard quadrature error.",
                        "$\\frac{\\delta Z}{Z}=\\sqrt{(a\\frac{\\delta x}{x})^2+(b\\frac{\\delta y}{y})^2}$", REF[U], "Ch. 15", ["error-analysis", "quadrature"],
                    )

    # Generator 7: Boolean / Number base conversions (binary/hex/decimal)
    for num in range(17, 255):
        if b.unit_count(U) >= TARGETS[U]: break
        b_str = bin(num)[2:]
        h_str = hex(num)[2:].upper()
        b.add_q(
            U, T, "Digital Electronics", "Part B", 1, "mcq",
            f"What is the hexadecimal equivalent of the decimal integer ${num}_{{10}}$ (binary `{b_str}`)?",
            f"`0x{h_str}`",
            [f"`0x{hex(num+1)[2:].upper()}`", f"`0x{hex(max(1,num-16))[2:].upper()}`", f"`0x{hex(num^1)[2:].upper()}`"],
            f"Group binary `{b_str}` into 4-bit nibbles from the right (or divide ${num}$ by $16$: quotient ${num//16}$, remainder ${num%16}$) to obtain `0x{h_str}`.",
            "1 hex digit = 4 binary bits (nibbles: 8-4-2-1).",
            "Group bits from the RIGHT (LSB), not from the left!",
            "Base-16 nibble grouping", REF[U], "Ch. 1", ["digital", "hexadecimal"],
        )

    # Generator 8: Johnson-Nyquist thermal noise V_rms = sqrt(4 k_B T R Δf)
    for R_k in (1, 10, 47, 100, 470, 1000):
        for df_k in (1, 10, 20, 100):
            kB = 1.380649e-23
            v_uv = math.sqrt(4 * kB * 300 * (R_k * 1e3) * (df_k * 1e3)) * 1e6
            b.add_q(
                U, T, "Instrumentation & Noise", "Part C", 3, "numerical_mcq",
                f"At room temperature ($T = 300\\,\\text{{K}}$), compute the RMS Johnson-Nyquist thermal noise voltage across a ${R_k}\\,\\text{{k}}\\Omega$ resistor over bandwidth $\\Delta f = {df_k}\\,\\text{{kHz}}$:",
                f"${fmt(v_uv, 2)}\\,\\mu\\text{{V}}$",
                [f"${fmt(v_uv/2, 2)}\\,\\mu\\text{{V}}$", f"${fmt(v_uv*2, 2)}\\,\\mu\\text{{V}}$", f"${fmt(v_uv*math.sqrt(2), 2)}\\,\\mu\\text{{V}}$"],
                f"$V_{{\\text{{rms}}}} = \\sqrt{{4 k_B T R \\Delta f}} = \\sqrt{{4(1.381\\times10^{{-23}})(300)({R_k}\\times10^3)({df_k}\\times10^3)}} = {fmt(v_uv, 2)}\\,\\mu\\text{{V}}$.",
                "Johnson noise scales as $\\sqrt{R\\Delta f}$ — independent of center frequency (white noise).",
                "Forgetting the factor of $4$ inside the square root (factor of $2$ error).",
                "$V_{\\text{rms}}=\\sqrt{4k_B T R \\Delta f}$", REF[U], "Ch. 15", ["noise", "johnson"],
            )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 6 got {b.unit_count(U)} < {TARGETS[U]}"


def build_unit7(b: BankBuilder):
    U = 7
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Spectroscopic Terms", "Part B", 2, "mcq", "Hund's rule predicts that for a less-than-half-filled subshell, the ground-state spectroscopic term $^{2S+1}L_J$ has:", "Maximum $S$, then maximum $L$, and minimum $J = |L - S|$", ["Minimum $S$, maximum $L$, maximum $J$", "Maximum $S$, minimum $L$, maximum $J$", "Maximum $S$, maximum $L$, maximum $J = L + S$"], "Exchange energy stabilizes max spin $S$; max $L$ keeps electrons apart; spin-orbit coupling puts $J=|L-S|$ lowest when less than half-filled.", "S-Max, L-Max, J-Low (less than half) / J-High (more than half)!", "For more-than-half-filled shells (like O $2p^4$), $J = L + S$ is the ground state.", "$^{2S+1}L_J$", "Ch. 5"),
        ("Selection Rules", "Part B", 2, "mcq", "The electric dipole selection rules for pure rotational transitions in a rigid diatomic molecule are:", "$\\Delta J = \\pm 1$ and the molecule must possess a permanent dipole moment", ["$\\Delta J = 0, \\pm 2$ regardless of dipole", "$\\Delta J = \\pm 1$ for homonuclear diatomics like $\\mathrm{N}_2$", "$\\Delta v = \\pm 1$ only"], "Homonuclear diatomics ($\\mathrm{H}_2, \\mathrm{N}_2, \\mathrm{O}_2$) are microwave-inactive because they lack a permanent electric dipole moment.", "Microwave needs Permanent Dipole; Raman needs Anisotropic Polarizability.", "$\\mathrm{CO}_2$ is microwave-inactive (zero dipole), yet rotationally Raman-active!", "$\\Delta J = \\pm 1,\\; \\mu \\neq 0$", "Ch. 2"),
        ("Raman Spectroscopy", "Part C", 3, "mcq", "The selection rule for pure rotational Raman scattering in a linear molecule is:", "$\\Delta J = 0, \\pm 2$ (with anisotropic polarizability)", ["$\\Delta J = \\pm 1$ only", "$\\Delta J = \\pm 3$", "$\\Delta J = 0$ only"], "Two-photon scattering changes angular momentum by $2\\hbar$, producing Stokes lines spaced by $4B$ (first line at $6B$ from Rayleigh).", "Raman = 2 photons → $\\Delta J = \\pm 2$; first line at $6B$, spacing $4B$!", "Confusing IR spacing ($2B$) with rotational Raman spacing ($4B$).", "$\\Delta\\bar{\\nu}_J = 4B(J+3/2)$", "Ch. 4"),
        ("Lasers", "Part B", 2, "mcq", "The ratio of Einstein's spontaneous emission coefficient $A_{21}$ to stimulated emission coefficient $B_{21}$ at frequency $\\nu$ scales as:", "$\\frac{A_{21}}{B_{21}} = \\frac{8\\pi h \\nu^3}{c^3} \\propto \\nu^3$", ["$\\propto \\nu$", "$\\propto \\nu^2$", "$\\propto \\nu^{-3}$"], "Equating Boltzmann populations with Planck's blackbody law yields $A_{21}/B_{21} = 8\\pi h\\nu^3/c^3$, making X-ray/UV lasers much harder to pump than IR lasers.", "A/B scales as $\\nu^3$ (matches Planck density of modes!).", "Remember $B_{12} = B_{21}$ for non-degenerate levels; $g_1 B_{12} = g_2 B_{21}$ in general.", "$A/B = 8\\pi h\\nu^3/c^3$", "Ch. 7"),
        ("X-Ray Spectra", "Part B", 2, "mcq", "According to Moseley's law for $K_\\alpha$ X-ray lines, the square root of emitted frequency $\\sqrt{\\nu}$ varies linearly with:", "$Z - 1$", ["$Z^2$", "$Z - 7.4$", "$Z^{1/2}$"], "In a $K_\\alpha$ transition ($n=2\\to 1$), one remaining $1s$ electron screens the nucleus so $Z_{\\text{eff}} \\approx Z - 1$, giving $\\sqrt{\\nu} = a(Z - b)$.", "Moseley $K_\\alpha$: $b \\approx 1$; $L_\\alpha$: $b \\approx 7.4$.", "Don't forget the square root: $\\nu \\propto (Z-1)^2$, so $\\sqrt{\\nu} \\propto Z-1$.", "$\\sqrt{\\nu} = a(Z-b)$", "Ch. 5"),
        ("Zeeman Effect", "Part C", 3, "mcq", "The Landé $g$-factor for a pure spin state ($L = 0, S = 1/2, J = 1/2$) is:", "$2$", ["$1$", "$3/2$", "$1/2$"], "$g_J = 1 + \\frac{J(J+1)+S(S+1)-L(L+1)}{2J(J+1)}$. Plugging $L=0, S=J$ gives $g_J = 1 + 1 = 2$.", "Pure orbital ($S=0$) → $g=1$; pure spin ($L=0$) → $g=2$.", "For singlet states ($S=0$), $g_J=1$ giving the NORMAL Zeeman triplet.", "$g_J = 1 + \\frac{J(J+1)+S(S+1)-L(L+1)}{2J(J+1)}$", "Ch. 5"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["atomic", st.lower().split()[0]])

    # Generator 1: Landé g-factor for exact (L, S, J)
    for l in range(0, 6):
        for s_2 in (1, 2, 3, 4):
            s = s_2 / 2
            j_vals = []
            j = abs(l - s)
            while j <= l + s + 1e-9:
                if j > 0:
                    j_vals.append(j)
                j += 1
            for j in j_vals:
                if b.unit_count(U) >= TARGETS[U]: break
                g_num = int(round(4 * (j*(j+1) + s*(s+1) - l*(l+1))))
                g_den = int(round(4 * (2 * j * (j + 1))))
                g = Fraction(1, 1) + Fraction(g_num, g_den)
                l_sym = "SPDFGH"[l]
                mult = int(2 * s + 1)
                j_str = str(int(j)) if j == int(j) else f"{int(2*j)}/2"
                b.add_q(
                    U, T, "Zeeman Effect", "Part C", 3, "mcq",
                    f"Calculate the Landé $g_J$-factor for the atomic term $^{{{mult}}}{l_sym}_{{{j_str}}}$:",
                    f"${g.numerator}/{g.denominator}$" if g.denominator != 1 else f"${g.numerator}$",
                    [f"${(g + Fraction(1,2))}$", f"${(g - Fraction(1,3))}$" if g > Fraction(1,3) else "$1/2$", f"${g + 1}$"],
                    f"With $L={l}, S={fmt(s)}, J={j_str}$, $g_J = 1 + \\frac{{J(J+1)+S(S+1)-L(L+1)}}{{2J(J+1)}} = {g}$.",
                    "Check sanity: $g_J$ for $S=0$ is $1$; for $L=0$ is $2$.",
                    "Verify the order: $+S(S+1) - L(L+1)$, NOT $+L(L+1) - S(S+1)$.",
                    "$g_J = 1 + \\frac{J(J+1)+S(S+1)-L(L+1)}{2J(J+1)}$", REF[U], "Ch. 5", ["zeeman", "lande"],
                )

    # Generator 2: Rotational line wavenumber and Raman shift
    for B_10 in range(10, 80, 5):
        for J in range(0, 12):
            if b.unit_count(U) >= TARGETS[U]: break
            B = B_10 / 10.0
            nu_ir = 2 * B * (J + 1)
            nu_ram = 4 * B * (J + 1.5)
            b.add_q(
                U, T, "Rotational Spectra", "Part B", 2, "numerical_mcq",
                f"A rigid diatomic molecule has rotational constant $B = {B:.1f}\\,\\text{{cm}}^{{-1}}$. Compute the wavenumber of the pure rotational IR absorption line $J={J} \\to J={J+1}$:",
                f"${fmt(nu_ir, 2)}\\,\\text{{cm}}^{{-1}}$",
                [f"${fmt(nu_ram, 2)}\\,\\text{{cm}}^{{-1}}$", f"${fmt(B*(J+1), 2)}\\,\\text{{cm}}^{{-1}}$", f"${fmt(2*B*J if J>0 else B, 2)}\\,\\text{{cm}}^{{-1}}$"],
                f"For rigid rotor transitions $J \\to J+1$, $\\bar{{\\nu}} = 2B(J+1) = 2({B:.1f})({J+1}) = {fmt(nu_ir, 2)}\\,\\text{{cm}}^{{-1}}$.",
                "IR lines sit at $2B, 4B, 6B, \\dots$ (constant spacing $2B$).",
                "Using the Raman formula $4B(J+3/2)$ or forgetting the factor $2$.",
                "$\\bar{\\nu}_{J\\to J+1} = 2B(J+1)$", REF[U], "Ch. 2", ["rotational", "ir"],
            )
            if b.unit_count(U) < TARGETS[U]:
                b.add_q(
                    U, T, "Raman Spectra", "Part C", 3, "numerical_mcq",
                    f"For the rigid rotor with $B = {B:.1f}\\,\\text{{cm}}^{{-1}}$, compute the rotational Raman Stokes shift for $J = {J} \\to J = {J+2}$:",
                    f"${fmt(nu_ram, 2)}\\,\\text{{cm}}^{{-1}}$",
                    [f"${fmt(nu_ir, 2)}\\,\\text{{cm}}^{{-1}}$", f"${fmt(4*B*(J+1), 2)}\\,\\text{{cm}}^{{-1}}$", f"${fmt(2*B*(J+2), 2)}\\,\\text{{cm}}^{{-1}}$"],
                    f"Raman $\\Delta J = +2$ gives $\\Delta\\bar{{\\nu}} = B[(J+2)(J+3) - J(J+1)] = 4B(J+3/2) = {fmt(nu_ram, 2)}\\,\\text{{cm}}^{{-1}}$.",
                    "First Stokes Raman line ($J=0\\to 2$) sits at $6B$, spacing is $4B$!",
                    "Using $4B(J+1)$ instead of $4B(J+3/2)$.",
                    "$\\Delta\\bar{\\nu}_J = 4B(J+3/2)$", REF[U], "Ch. 4", ["raman", "rotational"],
                )

    # Generator 3: Moseley's K_alpha energy E = 10.2 * (Z - 1)^2 eV
    for Z in range(10, 92):
        if b.unit_count(U) >= TARGETS[U]: break
        ek_kev = 10.2 * ((Z - 1)**2) / 1000
        b.add_q(
            U, T, "X-Ray Spectra", "Part B", 2, "numerical_mcq",
            f"Using Moseley's law ($E_{{K_\\alpha}} \\approx 10.2(Z-1)^2\\,\\text{{eV}}$), estimate the $K_\\alpha$ X-ray photon energy for element $Z = {Z}$:",
            f"${fmt(ek_kev, 2)}\\,\\text{{keV}}$",
            [f"${fmt(10.2*Z*Z/1000, 2)}\\,\\text{{keV}}$", f"${fmt(13.6*(Z-1)**2/1000, 2)}\\,\\text{{keV}}$", f"${fmt(ek_kev/2, 2)}\\,\\text{{keV}}$"],
            f"$13.6(1 - 1/4) = 10.2\\,\\text{{eV}}$. Thus $E_{{K_\\alpha}} = 10.2({Z-1})^2 / 1000 = {fmt(ek_kev, 2)}\\,\\text{{keV}}$.",
            "Hydrogen Lyman-$\\alpha$ ($10.2$ eV) scaled by $(Z-1)^2$!",
            "Forgetting the screening constant $-1$ or using $13.6$ instead of $10.2$.",
            "$E_{K_\\alpha}=10.2(Z-1)^2\\text{eV}$", REF[U], "Ch. 5", ["xray", "moseley"],
        )

    # Generator 4: Vibrational isotope shift ratio sqrt(mu / mu')
    for m1 in (12, 14, 16):
        for m2 in (16, 18, 28, 32, 35, 37):
            for w0 in (1000, 1500, 2140, 2900):
                if b.unit_count(U) >= TARGETS[U]: break
                mu_a = (m1 * m2) / (m1 + m2)
                mu_b = ((m1 + 1) * m2) / (m1 + 1 + m2)
                w_iso = w0 * math.sqrt(mu_a / mu_b)
                b.add_q(
                    U, T, "Vibrational Spectra", "Part C", 3, "numerical_mcq",
                    f"A diatomic molecule of masses $({m1},{m2})$ u vibrates at $\\bar{{\\nu}} = {w0}\\,\\text{{cm}}^{{-1}}$. Upon isotopic substitution to $({m1+1},{m2})$ u, what is the new fundamental frequency?",
                    f"${fmt(w_iso, 1)}\\,\\text{{cm}}^{{-1}}$",
                    [f"${fmt(w0*math.sqrt(mu_b/mu_a), 1)}\\,\\text{{cm}}^{{-1}}$", f"${fmt(w0*(mu_a/mu_b), 1)}\\,\\text{{cm}}^{{-1}}$", f"${fmt(w0, 1)}\\,\\text{{cm}}^{{-1}}$"],
                    f"Force constant $k$ is unchanged by isotopes, so $\\bar{{\\nu}}' = \\bar{{\\nu}}\\sqrt{{\\mu/\\mu'}} = {w0}\\sqrt{{{fmt(mu_a,3)}/{fmt(mu_b,3)}}} = {fmt(w_iso, 1)}\\,\\text{{cm}}^{{-1}}$.",
                    "Heavier isotope vibrates SLOWER ($\\omega \\propto \\mu^{-1/2}$).",
                    "Inverting the ratio $\\sqrt{\\mu'/\\mu}$ (making heavier isotope vibrate faster!).",
                    "$\\bar{\\nu}'/\\bar{\\nu} = \\sqrt{\\mu/\\mu'}$", REF[U], "Ch. 3", ["vibrational", "isotope"],
                )

    # Generator 5: Normal Zeeman shift Δν = e B / (4 pi m_e) = 1.4e10 * B Hz
    for B_10 in range(1, 55):
        if b.unit_count(U) >= TARGETS[U]: break
        B = B_10 / 10.0
        dv_ghz = 13.996 * B
        b.add_q(
            U, T, "Zeeman Effect", "Part B", 2, "numerical_mcq",
            f"In the normal Zeeman effect under a magnetic field $B = {B:.1f}\\,\\text{{T}}$, calculate the Larmor frequency shift $\\Delta\\nu = eB/(4\\pi m_e)$:",
            f"${fmt(dv_ghz, 2)}\\,\\text{{GHz}}$",
            [f"${fmt(dv_ghz*2, 2)}\\,\\text{{GHz}}$", f"${fmt(dv_ghz/2, 2)}\\,\\text{{GHz}}$", f"${fmt(dv_ghz/math.pi, 2)}\\,\\text{{GHz}}$"],
            f"Normal Zeeman splitting is $\\Delta\\nu = \\mu_B B / h \\approx 14.0\\,\\text{{GHz/T}} \\times {B:.1f}\\,\\text{{T}} = {fmt(dv_ghz, 2)}\\,\\text{{GHz}}$.",
            "Golden constant: $\\mu_B / h \\approx 14\\,\\text{{GHz/T}}$ (or $0.467\\,\\text{{cm}}^{-1}/\\text{T}$).",
            "Forgetting the factor of $2$ in $4\\pi m_e$ (gives cyclotron frequency $28$ GHz/T).",
            "$\\Delta\\nu = \\frac{eB}{4\\pi m_e}$", REF[U], "Ch. 5", ["zeeman", "larmor"],
        )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 7 got {b.unit_count(U)} != {TARGETS[U]}"


def build_unit8(b: BankBuilder):
    U = 8
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Crystal Structure", "Part B", 2, "mcq", "The atomic packing factor (APF) of a Face-Centered Cubic (FCC) lattice of identical hard spheres is:", "$\\frac{\\pi\\sqrt{2}}{6} \\approx 0.74$", ["$\\frac{\\pi\\sqrt{3}}{8} \\approx 0.68$", "$\\frac{\\pi}{6} \\approx 0.52$", "$\\frac{\\pi\\sqrt{3}}{16} \\approx 0.34$"], "FCC holds 4 atoms per cell with $a = 2\\sqrt{2}R$, giving APF $= 4(\\frac{4}{3}\\pi R^3)/a^3 = \\pi\\sqrt{2}/6 \\approx 74\\%$.", "Packing ladder: SC 52% < BCC 68% < FCC/HCP 74% (Diamond 34%).", "Confusing BCC (68%) with FCC (74%).", "APF(FCC) = 0.74", "Ch. 1"),
        ("Structure Factor", "Part C", 3, "mcq", "For a Body-Centered Cubic (BCC) Bravais lattice, X-ray diffraction reflections $(hkl)$ are allowed only when:", "$h + k + l$ is even", ["$h, k, l$ are all even or all odd", "$h + k + l$ is odd", "All $(hkl)$ are allowed"], "$S_{hkl} = f(1 + e^{i\\pi(h+k+l)})$, which equals $2f$ when $h+k+l$ is even and vanishes identically when odd.", "BCC = sum Even; FCC = All Even or All Odd (unmixed).", "Do not confuse BCC selection rule with FCC selection rule!", "$h+k+l = 2n$", "Ch. 2"),
        ("Specific Heat", "Part B", 2, "mcq", "At very low temperatures ($T \\ll \\Theta_D$), the lattice heat capacity of a 3D crystalline insulator obeys the Debye law:", "$C_V \\propto T^3$", ["$C_V \\propto T$", "$C_V \\propto T^2$", "$C_V \\propto e^{-\\Theta_E/T}$"], "Combining linear phonon dispersion $\\omega = v_s k$ with 3D Bose statistics yields $C_V = \\frac{12\\pi^4}{5}Nk_B (T/\\Theta_D)^3$.", "Metal at low T: $C_V = \\gamma T + \\beta T^3$ (electrons linear, phonons cubic).", "Einstein model predicts exponential decay (wrong at low $T$).", "$C_V = \\gamma T + \\beta T^3$", "Ch. 5"),
        ("Superconductivity", "Part B", 2, "mcq", "The Meissner effect proves that a superconductor below $T_c$ is not merely a perfect conductor, because it:", "Actively expels magnetic flux ($\\mathbf{B} = 0$ inside) regardless of cooling history", ["Has infinite resistance above $T_c$", "Traps all magnetic field lines when field-cooled", "Follows Ohm's law with $\\rho = 0$"], "A mere perfect conductor only resists changes ($d\\mathbf{B}/dt=0$), whereas a true superconductor is a perfect diamagnet ($\\chi = -1$) expelling existing flux.", "Meissner = Perfect Diamagnet ($\\chi = -1, \\mathbf{B}=0$).", "Type II superconductors allow partial flux via Abrikosov vortices between $H_{c1}$ and $H_{c2}$.", "$\\mathbf{B}=0,\\; \\chi = -1$", "Ch. 10"),
        ("Superconductivity", "Part C", 3, "mcq", "The superconducting magnetic flux quantum $\\Phi_0$ in the BCS/Josephson framework is:", "$\\frac{h}{2e} \\approx 2.07\\times 10^{-15}\\,\\text{Wb}$", ["$\\frac{h}{e}$", "$\\frac{h}{4e}$", "$\\frac{\\hbar}{e}$"], "Because the charge carriers are Cooper pairs of charge $2e$, flux quantization inside a superconducting ring occurs in units of $h/(2e)$.", "Cooper pair charge = $2e$ → Flux quantum = $h/(2e)$!", "Answering $h/e$ forgets Cooper pairing!", "$\\Phi_0 = \\frac{h}{2e}$", "Ch. 10"),
        ("Band Theory", "Part B", 2, "mcq", "In the effective mass tensor formula $1/m^* = \\frac{1}{\\hbar^2}\\frac{d^2 E}{dk^2}$, at the top of a valence band where curvature is negative, the effective mass of an electron is:", "Negative (corresponding to a positive-mass hole)", ["Infinite", "Zero", "Always equal to $m_e$"], "Downward curvature $d^2E/dk^2 < 0$ gives $m_e^* < 0$; removing that electron leaves a hole with positive charge $+e$ and positive effective mass $-m_e^* > 0$.", "Smile curvature ($+$) = light electron; frown curvature ($-$) = hole!", "At an inflection point ($d^2E/dk^2=0$), $m^*$ diverges to infinity.", "$m^* = \\hbar^2 (d^2E/dk^2)^{-1}$", "Ch. 7"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["cmp", st.lower().split()[0]])

    # Generator 1: Cubic interplanar spacing d_hkl = a / sqrt(h^2 + k^2 + l^2)
    for a_ang in (3.0, 3.6, 4.0, 4.2, 4.5, 5.0, 5.4, 6.0):
        for h in range(1, 5):
            for k in range(0, h + 1):
                for l in range(0, k + 1):
                    if b.unit_count(U) >= TARGETS[U]: break
                    s = h*h + k*k + l*l
                    d_val = a_ang / math.sqrt(s)
                    b.add_q(
                        U, T, "Crystal Structure", "Part B", 2, "numerical_mcq",
                        f"A cubic crystal has lattice parameter $a = {a_ang:.1f}\\,\\text{{\\AA}}$. Calculate the interplanar spacing $d_{{{h}{k}{l}}}$:",
                        f"${fmt(d_val, 3)}\\,\\text{{\\AA}}$",
                        [f"${fmt(a_ang / s, 3)}\\,\\text{{\\AA}}$", f"${fmt(a_ang / (h+k+l), 3)}\\,\\text{{\\AA}}$", f"${fmt(a_ang * math.sqrt(s), 3)}\\,\\text{{\\AA}}$"],
                        f"For cubic symmetry, $d_{{hkl}} = a / \\sqrt{{h^2+k^2+l^2}} = {a_ang:.1f} / \\sqrt{{{s}}} = {fmt(d_val, 3)}\\,\\text{{\\AA}}$.",
                        "Higher Miller indices → smaller spacing between planes.",
                        "Forgetting the square root (dividing by $h^2+k^2+l^2$).",
                        "$d_{hkl} = \\frac{a}{\\sqrt{h^2+k^2+l^2}}$", REF[U], "Ch. 1", ["crystal", "miller"],
                    )

    # Generator 2: Bragg diffraction angle 2d sin(theta) = n lambda
    for d_ang in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
        for lam_10 in range(5, 26, 2):
            for n in (1, 2):
                if b.unit_count(U) >= TARGETS[U]: break
                lam = lam_10 / 10.0
                ratio = n * lam / (2 * d_ang)
                if ratio >= 0.98: continue
                th = math.degrees(math.asin(ratio))
                b.add_q(
                    U, T, "Diffraction", "Part B", 2, "numerical_mcq",
                    f"X-rays of wavelength $\\lambda = {lam:.1f}\\,\\text{{\\AA}}$ undergo order $n = {n}$ Bragg reflection from planes with spacing $d = {d_ang:.1f}\\,\\text{{\\AA}}$. Find the glancing angle $\\theta$:",
                    f"${fmt(th, 2)}^\\circ$",
                    [f"${fmt(2*th, 2)}^\\circ$", f"${fmt(90-th, 2)}^\\circ$", f"${fmt(math.degrees(math.asin(min(0.99, ratio*2))), 2)}^\\circ$"],
                    f"$\\sin\\theta = n\\lambda/(2d) = ({n})({lam:.1f})/(2\\cdot{d_ang:.1f}) = {fmt(ratio, 4)} \\implies \\theta = {fmt(th, 2)}^\\circ$.",
                    "Watch whether the question asks for glancing $\\theta$ or diffraction $2\\theta$!",
                    "Reporting $2\\theta$ or omitting the factor of $2$ in $2d\\sin\\theta$.",
                    "$2d\\sin\\theta = n\\lambda$", REF[U], "Ch. 2", ["bragg", "diffraction"],
                )

    # Generator 3: Hall coefficient R_H = -1 / (n e) and Hall voltage
    for n_exp in (20, 21, 22, 23, 24, 25):
        for mult in (1, 2, 4, 5, 8):
            for kind in ("n-type", "p-type"):
                if b.unit_count(U) >= TARGETS[U]: break
                e = 1.602e-19
                n = mult * (10**n_exp)
                rh = (-1 if kind == "n-type" else 1) / (n * e)
                b.add_q(
                    U, T, "Hall Effect", "Part B", 2, "numerical_mcq",
                    f"A {kind} semiconductor has carrier concentration ${mult}\\times 10^{{{n_exp}}}\\,\\text{{m}}^{{-3}}$. Calculate its Hall coefficient $R_H$ (single-carrier model):",
                    f"${fmt(rh*1e6, 3)}\\times 10^{{-6}}\\,\\text{{m}}^3/\\text{{C}}$",
                    [f"${fmt(-rh*1e6, 3)}\\times 10^{{-6}}\\,\\text{{m}}^3/\\text{{C}}$", f"${fmt(rh*2e6, 3)}\\times 10^{{-6}}\\,\\text{{m}}^3/\\text{{C}}$", f"${fmt(rh*0.5e6, 3)}\\times 10^{{-6}}\\,\\text{{m}}^3/\\text{{C}}$"],
                    f"$R_H = {'-1/(ne)' if kind=='n-type' else '+1/(pe)'} = {fmt(rh*1e6, 3)}\\times 10^{{-6}}\\,\\text{{m}}^3/\\text{{C}}$.",
                    "Negative $R_H$ → electrons; positive $R_H$ → holes!",
                    "Sign error between n-type and p-type semiconductors.",
                    "$R_H = \\frac{1}{nq}$", REF[U], "Ch. 6", ["hall-effect", "semiconductor"],
                )

    # Generator 4: Superconductor isotope effect Tc * M^alpha = const
    for tc1 in (4.2, 7.2, 9.2, 18.0, 23.2, 39.0):
        for m1 in (20, 40, 60, 100, 120, 200):
            for dm in (2, 4, 6):
                if b.unit_count(U) >= TARGETS[U]: break
                m2 = m1 + dm
                tc2 = tc1 * math.sqrt(m1 / m2)
                b.add_q(
                    U, T, "Superconductivity", "Part C", 3, "numerical_mcq",
                    f"A BCS superconductor has $T_c = {tc1}\\,\\text{{K}}$ for isotopic mass $M_1 = {m1}$ u. Assuming isotope exponent $\\alpha = 0.5$, find $T_c$ for $M_2 = {m2}$ u:",
                    f"${fmt(tc2, 3)}\\,\\text{{K}}$",
                    [f"${fmt(tc1*math.sqrt(m2/m1), 3)}\\,\\text{{K}}$", f"${fmt(tc1*(m1/m2), 3)}\\,\\text{{K}}$", f"${fmt(tc1, 2)}\\,\\text{{K}}$"],
                    f"Since $T_c M^{{1/2}} = \\text{{const}}$, $T_{{c2}} = {tc1}\\sqrt{{{m1}/{m2}}} = {fmt(tc2, 3)}\\,\\text{{K}}$.",
                    "BCS isotope link: heavier ions vibrate slower → LOWER $T_c$!",
                    "Inverting the ratio gives a higher $T_c$ for the heavier isotope.",
                    "$T_c M^{\\alpha} = \\text{const}$", REF[U], "Ch. 10", ["bcs", "isotope"],
                )

    # Generator 5: Curie-Weiss susceptibility chi = C / (T - theta)
    for C_10 in (1, 2, 5, 10):
        for theta in (50, 100, 150, 200, 300):
            for dT in (20, 50, 100, 200, 300):
                if b.unit_count(U) >= TARGETS[U]: break
                C_val = C_10 / 10.0
                T_k = theta + dT
                chi = C_val / dT
                b.add_q(
                    U, T, "Magnetism", "Part B", 2, "numerical_mcq",
                    f"A ferromagnet above its Curie temperature obeys the Curie-Weiss law $\\chi = C/(T - \\theta_C)$ with $C = {C_val:.1f}\\,\\text{{K}}$ and $\\theta_C = {theta}\\,\\text{{K}}$. Find $\\chi$ at $T = {T_k}\\,\\text{{K}}$:",
                    f"${fmt(chi, 4)}$",
                    [f"${fmt(C_val/T_k, 4)}$", f"${fmt(C_val/(T_k+theta), 4)}$", f"${fmt(chi*2, 4)}$"],
                    f"$\\chi = {C_val:.1f}/({T_k}-{theta}) = {C_val:.1f}/{dT} = {fmt(chi, 4)}$.",
                    "Ferromagnet subtracts $\\theta_C$; Antiferromagnet adds $\\theta_N$!",
                    "Using $T$ instead of $T - \\theta_C$ (ordinary Curie law).",
                    "$\\chi = \\frac{C}{T-\\theta_C}$", REF[U], "Ch. 12", ["curie-weiss", "magnetism"],
                )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 8 got {b.unit_count(U)} != {TARGETS[U]}"


def build_unit9(b: BankBuilder):
    U = 9
    T = UNITS[U - 1]["title_en"]
    concepts = [
        ("Nuclear Shell Model", "Part B", 2, "mcq", "The universally established nuclear magic numbers corresponding to closed proton or neutron shells are:", "$2, 8, 20, 28, 50, 82, 126$", ["$2, 8, 18, 32, 50, 86$", "$2, 6, 14, 28, 50, 82$", "$2, 8, 20, 40, 68, 112$"], "Strong spin-orbit coupling ($-f(r)\\mathbf{L}\\cdot\\mathbf{S}$) splits high-$\\ell$ levels to create the gaps at $28, 50, 82, 126$.", "Magic numbers: 2, 8, 20 (HO), then spin-orbit adds 28, 50, 82, 126.", "Do NOT confuse nuclear magic numbers with atomic noble-gas numbers (2, 10, 18, 36, 54, 86)!", "2, 8, 20, 28, 50, 82, 126", "Ch. 5"),
        ("Beta Decay", "Part B", 2, "mcq", "Parity violation in the weak interaction was famously demonstrated by C. S. Wu's experiment on polarized:", "$^{60}\\text{Co}$ beta decay", ["$^{238}\\text{U}$ alpha decay", "$^{137}\\text{Cs}$ gamma decay", "$^{1}\\text{H}$ Lamb shift"], "Electrons from polarized $^{60}\\text{Co}$ nuclei were emitted preferentially opposite to the nuclear spin direction, violating mirror symmetry.", "Wu Cobalt-60: Weak force is left-handed (violates P).", "Strong and electromagnetic forces strictly conserve parity.", "Weak force violates P", "Ch. 9"),
        ("Quark Model", "Part B", 2, "mcq", "The quark composition of a proton ($p$) and a neutron ($n$) are respectively:", "$uud$ and $udd$", ["$udd$ and $uud$", "$uuu$ and $ddd$", "$u\\bar{d}$ and $d\\bar{u}$"], "With $q_u = +2/3$ and $q_d = -1/3$, $uud$ sums to $+1$ and $udd$ sums to $0$.", "Proton = Plus = two Ups ($2/3+2/3-1/3=+1$). Neutron = Neutral = two Downs.", "$u\\bar{d}$ is the $\\pi^+$ meson, not a baryon!", "$p=uud,\\; n=udd$", "Ch. 18"),
        ("Conservation Laws", "Part C", 3, "mcq", "Strangeness ($S$) is conserved in which fundamental interactions?", "Strong and electromagnetic interactions, but NOT in weak interactions", ["Only weak interactions", "Only strong interactions", "All three including weak decays"], "Weak charged-current vertices ($s \\to u + W^-$) change strangeness by $\\Delta S = \\pm 1$, whereas strong and EM interactions preserve quark flavor.", "Strong & EM save Flavor/Strangeness; Weak swaps it ($\\Delta S = \\pm 1$).", "Remember baryon number $B$ and electric charge $Q$ are conserved in ALL three.", "$\\Delta S = 0$ (strong/EM)", "Ch. 18"),
        ("Gell-Mann-Nishijima", "Part B", 2, "mcq", "The Gell-Mann–Nishijima formula relates electric charge $Q$, third component of isospin $I_3$, baryon number $B$, and strangeness $S$ as:", "$Q = I_3 + \\frac{B + S}{2}$", ["$Q = I_3 + B + S$", "$Q = I_3 - \\frac{B+S}{2}$", "$Q = 2I_3 + B + S$"], "Hypercharge is defined as $Y = B + S$, so $Q = I_3 + Y/2$ for all light hadrons.", "Q = I3 + Y/2 (where Y = B + S).", "Forgetting to divide $B+S$ by $2$.", "$Q = I_3 + \\frac{B+S}{2}$", "Ch. 18"),
        ("Alpha Decay", "Part C", 3, "mcq", "The Geiger-Nuttall law explains the huge span of alpha-decay half-lives through:", "Quantum tunneling through the Coulomb barrier (Gamow factor)", ["Spontaneous thermal boiling", "Parity violation in weak bosons", "Nuclear magnetic resonance"], "Small variations in $Q_\\alpha$ produce exponential changes in the WKB barrier transmission factor $\\exp(-2G)$, accounting for 20+ orders of magnitude in half-life.", "Tiny Q change → HUGE half-life change (exponential tunneling!).", "Higher $Q_\\alpha$ means SHORTER half-life ($\\log_{10} t_{1/2} = A + B/\\sqrt{Q_\\alpha}$).", "$\\log t_{1/2} \\propto Q_\\alpha^{-1/2}$", "Ch. 8"),
    ]
    for st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, loc in concepts:
        b.add_q(U, T, st, sec, diff, qt, stem, corr, dist, exp, mn, trap, form, REF[U], loc, ["nuclear", st.lower().split()[0]])

    # Generator 1: Nuclear radius R = R0 * A^(1/3)
    for A in range(8, 240, 3):
        for r0 in (1.2, 1.25):
            if b.unit_count(U) >= TARGETS[U]: break
            R = r0 * (A ** (1/3))
            b.add_q(
                U, T, "Nuclear Properties", "Part B", 1, "numerical_mcq",
                f"Taking $r_0 = {r0}\\,\\text{{fm}}$, estimate the nuclear radius $R$ of a nucleus with mass number $A = {A}$:",
                f"${fmt(R, 3)}\\,\\text{{fm}}$",
                [f"${fmt(r0*math.sqrt(A), 3)}\\,\\text{{fm}}$", f"${fmt(r0*(A**(2/3)), 3)}\\,\\text{{fm}}$", f"${fmt(R*1.5, 3)}\\,\\text{{fm}}$"],
                f"Since nuclear matter is nearly incompressible, $R = r_0 A^{{1/3}} = {r0}\\times {A}^{{1/3}} = {fmt(R, 3)}\\,\\text{{fm}}$.",
                "Constant nuclear density ⇒ Volume $\\propto A$ ⇒ Radius $\\propto A^{1/3}$.",
                "Using $A^{1/2}$ or $A^{2/3}$ instead of $A^{1/3}$.",
                "$R = r_0 A^{1/3}$", REF[U], "Ch. 3", ["nuclear", "radius"],
            )

    # Generator 2: Radioactive decay remaining fraction / half-life
    for t_half in (2, 4, 5, 8, 10, 12, 16, 20, 30):
        for n_hl in (1, 2, 3, 4, 5):
            for n0 in (100, 160, 200, 320, 640):
                if b.unit_count(U) >= TARGETS[U]: break
                rem = n0 / (2 ** n_hl)
                t_tot = t_half * n_hl
                b.add_q(
                    U, T, "Radioactive Decay", "Part B", 1, "numerical_mcq",
                    f"A radioactive sample with half-life $T_{{1/2}} = {t_half}\\,\\text{{h}}$ initially contains ${n0}\\,\\text{{mg}}$. How much remains after $t = {t_tot}\\,\\text{{h}}$?",
                    f"${fmt(rem, 3)}\\,\\text{{mg}}$",
                    [f"${fmt(n0 - rem, 3)}\\,\\text{{mg}}$", f"${fmt(n0 / (n_hl * 2), 3)}\\,\\text{{mg}}$", f"${fmt(rem * 2, 3)}\\,\\text{{mg}}$"],
                    f"Number of half-lives $n = {t_tot}/{t_half} = {n_hl}$. Remaining mass $= N_0 / 2^{n_hl} = {n0}/{2**n_hl} = {fmt(rem, 3)}\\,\\text{{mg}}$.",
                    "Check whether question asks for REMAINING ($N_0/2^n$) or DECAYED ($N_0 - N_0/2^n$)!",
                    "Reporting decayed mass instead of remaining mass.",
                    "$N(t) = N_0 (1/2)^{t/T_{1/2}}$", REF[U], "Ch. 6", ["decay", "half-life"],
                )

    # Generator 3: Shell model spin-parity prediction for odd-A nuclei
    shell_order = [
        (1, 2, "1s_{1/2}", "1/2^+"), (3, 6, "1p_{3/2}", "3/2^-"), (7, 8, "1p_{1/2}", "1/2^-"),
        (9, 14, "1d_{5/2}", "5/2^+"), (15, 16, "2s_{1/2}", "1/2^+"), (17, 20, "1d_{3/2}", "3/2^+"),
        (21, 28, "1f_{7/2}", "7/2^-"), (29, 32, "2p_{3/2}", "3/2^-"), (33, 38, "1f_{5/2}", "5/2^-"),
        (39, 40, "2p_{1/2}", "1/2^-"), (41, 50, "1g_{9/2}", "9/2^+"),
    ]
    for lo, hi, orb, jp in shell_order:
        for odd_n in range(lo, hi + 1, 2):
            if b.unit_count(U) >= TARGETS[U]: break
            even_p = 20 if odd_n >= 17 else (8 if odd_n >= 7 else 2)
            A = odd_n + even_p
            wrong_parity = jp[:-1] + ("-" if jp[-1] == "+" else "+")
            b.add_q(
                U, T, "Nuclear Shell Model", "Part C", 3, "mcq",
                f"According to the extreme single-particle nuclear shell model, what is the ground-state spin-parity $J^P$ of a nucleus with even $Z={even_p}$ and odd $N={odd_n}$ ($A={A}$)?",
                f"${jp}$",
                [f"${wrong_parity}$", "$1/2^+$" if jp != "1/2^+" else "$3/2^+$", "$5/2^-$" if jp != "5/2^-" else "$7/2^+$"],
                f"The unpaired nucleon (${odd_n}$) sits in the ${orb}$ orbital, giving $J = j$ and parity $P = (-1)^\\ell \\implies J^P = {jp}$.",
                "Shell sequence: $1s_{1/2} | 1p_{3/2},1p_{1/2} | 1d_{5/2},2s_{1/2},1d_{3/2} | 1f_{7/2} | 2p_{3/2},1f_{5/2},2p_{1/2},1g_{9/2}$.",
                "Parity is $(-1)^\\ell$, NOT $(-1)^j$ ($s,d,g$ are even $+$; $p,f,h$ are odd $-$).",
                "$P = (-1)^\\ell$", REF[U], "Ch. 5", ["shell-model", "spin-parity"],
            )

    # Generator 4: SEMF Coulomb term scaling a_c Z(Z-1)/A^(1/3)
    for Z in range(20, 96, 2):
        for A_off in (0, 2, 4, 8):
            if b.unit_count(U) >= TARGETS[U]: break
            A = int(round(Z * 2.1)) + A_off
            ec = 0.71 * Z * (Z - 1) / (A ** (1/3))
            b.add_q(
                U, T, "SEMF", "Part C", 3, "numerical_mcq",
                f"Using $a_c = 0.71\\,\\text{{MeV}}$, estimate the Coulomb repulsion energy term $a_c Z(Z-1)/A^{{1/3}}$ in the semi-empirical mass formula for $(Z={Z}, A={A})$:",
                f"${fmt(ec, 1)}\\,\\text{{MeV}}$",
                [f"${fmt(ec*2, 1)}\\,\\text{{MeV}}$", f"${fmt(0.71*Z*Z/math.sqrt(A), 1)}\\,\\text{{MeV}}$", f"${fmt(ec/2, 1)}\\,\\text{{MeV}}$"],
                f"$E_C = 0.71 \\times {Z} \\times {Z-1} / {A}^{{1/3}} = {fmt(ec, 1)}\\,\\text{{MeV}}$.",
                "Coulomb repulsion grows as $Z(Z-1)/A^{1/3}$ — drives heavy nuclei to fission!",
                "Using $Z^2$ or $A^{1/2}$ instead of $Z(Z-1)/A^{1/3}$.",
                "$E_C = a_c \\frac{Z(Z-1)}{A^{1/3}}$", REF[U], "Ch. 3", ["semf", "binding-energy"],
            )

    # Generator 5: Conservation law check for particle reactions (using baryon B, charge Q, lepton L)
    reactions = [
        ("n \\to p + e^- + \\bar{\\nu}_e", "Allowed (weak beta-minus decay)", "Conserves $Q, B, L_e$"),
        ("p \\to n + e^+ + \\nu_e", "Allowed inside nucleus, forbidden for free proton by energy", "Mass defect allows bound $\\beta^+$"),
        ("p \\to e^+ + \\pi^0", "Forbidden (violates baryon number $B$ and lepton number $L$)", "$\\Delta B = -1, \\Delta L = +1$"),
        ("\\mu^- \\to e^- + \\gamma", "Forbidden (violates $L_\\mu$ and $L_e$)", "$\\Delta L_\\mu = -1, \\Delta L_e = +1$"),
        ("\\pi^0 \\to \\gamma + \\gamma", "Allowed (electromagnetic decay)", "Conserves $Q, C, P$"),
        ("p + \\bar{p} \\to \\pi^+ + \\pi^-", "Allowed (strong annihilation)", "Conserves $Q, B, S$"),
        ("\\Lambda^0 \\to p + \\pi^-", "Allowed (weak, $\\Delta S = +1$)", "Conserves $Q, B$"),
        ("\\Delta^{++} \\to p + \\pi^+", "Allowed (strong decay)", "Conserves $Q, B, I, S$"),
    ]
    for rx, ans, note in reactions:
        b.add_q(
            U, T, "Particle Physics", "Part B", 2, "mcq",
            f"Classify the following particle process under the Standard Model conservation laws: ${rx}$",
            ans,
            ["Allowed (strong interaction)" if "strong" not in ans.lower() else "Forbidden (violates charge)", "Forbidden (violates electric charge $Q$)", "Allowed (gravitational decay only)"],
            f"Checking $Q, B, L_e, L_\\mu, S$: {note}. Thus the reaction is classified as: {ans}.",
            "Check order: Q → B → L_e/L_mu/L_tau → Energy (if decay) → S/I.",
            "Always verify lepton flavor separately ($L_e, L_\\mu, L_\\tau$), not only total $L$.",
            "Q, B, L conservation", REF[U], "Ch. 18", ["particle-physics", "conservation"],
        )

    # Generator 6: Nuclear reaction threshold energy E_th = |Q|(1 + m_p/M_t)
    for q_abs in range(2, 18):
        for mt in (4, 7, 12, 14, 16, 27, 40, 56):
            for mp in (1, 4):
                eth = q_abs * (1 + mp / mt)
                b.add_q(
                    U, T, "Nuclear Reactions", "Part C", 3, "numerical_mcq",
                    f"An endothermic nuclear reaction has $Q = -{q_abs}\\,\\text{{MeV}}$ with projectile mass $m_p = {mp}$ u hitting a stationary target of mass $M_t = {mt}$ u. Find the lab threshold kinetic energy $E_{{\\text{{th}}}}$:",
                    f"${fmt(eth, 3)}\\,\\text{{MeV}}$",
                    [f"${q_abs}\\,\\text{{MeV}}$", f"${fmt(q_abs*(1 + mt/mp), 3)}\\,\\text{{MeV}}$", f"${fmt(eth/2, 3)}\\,\\text{{MeV}}$"],
                    f"Non-relativistically, $E_{{\\text{{th}}}} = |Q|(1 + m_p/M_t) = {q_abs}(1 + {mp}/{mt}) = {fmt(eth, 3)}\\,\\text{{MeV}}$ (extra energy conserves CM momentum).",
                    "Light projectile on heavy target needs slightly over $|Q|$: $(1 + m_p/M_t)$.",
                    "Using $|Q|$ directly or inverting to $M_t/m_p$.",
                    "$E_{\\text{th}} = |Q|(1 + m_p/M_t)$", REF[U], "Ch. 11", ["reactions", "threshold"],
                )

    # Generator 7: Cherenkov radiation angle cos(theta) = 1 / (beta * n)
    for n_10 in (13, 14, 15, 16, 18):
        for beta_100 in range(80, 100, 2):
            n_val, beta = n_10 / 10.0, beta_100 / 100.0
            if beta * n_val <= 1.01: continue
            th = math.degrees(math.acos(1 / (beta * n_val)))
            b.add_q(
                U, T, "Detectors", "Part C", 3, "numerical_mcq",
                f"A relativistic charged particle with $\\beta = {beta:.2f}$ traverses a dielectric medium of refractive index $n = {n_val:.1f}$. Find the Cherenkov emission half-angle $\\theta_C$:",
                f"${fmt(th, 2)}^\\circ$",
                [f"${fmt(90-th, 2)}^\\circ$", f"${fmt(math.degrees(math.asin(min(0.99, 1/(beta*n_val)))), 2)}^\\circ$", f"${fmt(th/2, 2)}^\\circ$"],
                f"$\\cos\\theta_C = \\frac{{1}}{{\\beta n}} = \\frac{{1}}{{{beta:.2f}\\times{n_val:.1f}}} = {fmt(1/(beta*n_val), 4)} \\implies \\theta_C = {fmt(th, 2)}^\\circ$.",
                "Cherenkov threshold is $\\beta > 1/n$; faster particles open a wider cone.",
                "Using $\\arcsin(1/\\beta n)$ instead of $\\arccos(1/\\beta n)$.",
                "$\\cos\\theta_C = \\frac{1}{\\beta n}$", REF[U], "Ch. 7", ["cherenkov", "detectors"],
            )

    assert b.unit_count(U) >= TARGETS[U], f"Unit 9 got {b.unit_count(U)} < {TARGETS[U]}"


def make_study_guides():
    guides = []
    summaries = [
        ("Vector calculus, Hermitian/unitary algebra, Cauchy residues, Legendre/Hermite/Laguerre functions, transforms, and $SU(2)/SO(3)$.", "$\\oint \\frac{f(z)}{z-z_0}dz = 2\\pi i f(z_0)$", "$\\|P_n\\|^2 = \\frac{2}{2n+1}$", "Never assume CR equations alone imply analyticity without checking continuous partial derivatives."),
        ("Lagrangian/Hamiltonian formalism, cyclic coordinates, central forces, normal modes, canonical transformations, and special relativity.", "$\\{Q, P\\}_{q,p} = 1$", "$E^2 - p^2 c^2 = m^2 c^4$", "Use perpendicular axis theorem strictly for planar laminas, never for 3D solids."),
        ("Maxwell's equations, method of images, Fresnel reflectance, waveguides, skin depth, radiation, and covariant field tensor.", "$\\nabla \\times \\mathbf{E} = -\\partial_t \\mathbf{B}$", "$f_c = \\frac{c}{2}\\sqrt{(m/a)^2+(n/b)^2}$", "Remember image charge separation is $2d$, so force denominator contains $4d^2$."),
        ("Schrödinger wells, ladder operators, hydrogen atom, angular momentum addition, perturbation/WKB/variational, scattering, and Dirac matrices.", "$\\sigma_A\\sigma_B \\ge \\frac{1}{2}|\\langle[\\hat{A},\\hat{B}]\\rangle|$", "$W = \\frac{2\\pi}{\\hbar}|H'_{fi}|^2\\rho(E_f)$", "Ground-state 2nd-order perturbation energy shift is always $\\le 0$."),
        ("Thermodynamic potentials, Maxwell relations, phase transitions, ensembles, quantum statistics (BE/FD), Ising model, and random walks.", "$F = -k_B T \\ln Z$", "$N_0/N = 1 - (T/T_c)^{3/2}$", "1D short-range Ising model has $T_c = 0$; mean-field falsely predicts finite $T_c$."),
        ("Semiconductors, BJT/MOSFET, Op-Amps, K-maps, flip-flops, 555 timer, ADC/DAC, 8085, lock-in amplifier, and error propagation.", "$A_v = -R_f/R_1$", "$f_c = \\frac{1}{2\\pi RC}$", "Don't forget $2\\pi$ when converting $\\omega_c$ (rad/s) to $f_c$ (Hz)."),
        ("LS/jj coupling, Hund's rules, Zeeman/Paschen-Back, Moseley X-ray law, rotational/vibrational/Raman spectra, and lasers.", "$g_J = 1 + \\frac{J(J+1)+S(S+1)-L(L+1)}{2J(J+1)}$", "$A/B = 8\\pi h\\nu^3/c^3$", "Rotational Raman spacing is $4B$ (first line $6B$), NOT $2B$."),
        ("Bravais lattices, Miller indices, Bragg/structure factors, phonons, Debye $T^3$, effective mass, Hall effect, Curie-Weiss, and BCS.", "$2d\\sin\\theta = n\\lambda$", "$\\Phi_0 = \\frac{h}{2e}$", "BCC allows $h+k+l$ even; FCC allows all-even or all-odd."),
        ("SEMF, shell model magic numbers, $\\alpha/\\beta/\\gamma$ decay, Q-values, detectors, quarks, and Standard Model conservation laws.", "$R = r_0 A^{1/3}$", "$Q = I_3 + \\frac{B+S}{2}$", "Parity in shell model is $(-1)^\\ell$, never $(-1)^j$."),
    ]
    for idx, u in enumerate(UNITS):
        summ, f1, f2, pit = summaries[idx]
        guides.append({
            "id": f"phy-guide-u{u['number']:02d}",
            "subject": SUBJECT,
            "unit_number": u["number"],
            "unit_code": f"Unit {u['number']}",
            "title_en": nfc(u["title_en"]),
            "title_hi": nfc(u["title_hi"]),
            "summary": nfc(summ),
            "key_concepts": [{"heading": st, "content": f"High-yield CSIR-NET focus covering core derivations, boundary conditions, and Part-C analytical traps for {st}."} for st in u["subtopics"]],
            "core_formulas": [
                {"label": "Primary Relation", "expr": f1, "note": "Memorize sign convention and SI units."},
                {"label": "Key Scaling / Norm", "expr": f2, "note": "Frequently tested in Part B & C."},
            ],
            "high_yield_pitfalls": [nfc(pit), "Always verify limiting cases ($n\\to 0$, $T\\to 0$, $v\\ll c$) before choosing an option."],
            "reference_books": [REF[u["number"]]],
        })
    return guides


def make_mnemonics():
    base = [
        ("Unit 5", "Maxwell Thermodynamic Square", "Good Physicists Have Studied Under Very Fine Teachers", "Corners: G, H, U, F; Edges: P, S, V, T — instant retrieval of all 4 Maxwell relations and differentials.", "Check arrow heads: arrows point FROM T→S and P→V (or sign flips)."),
        ("Unit 9", "Nuclear Magic Numbers", "2, 8, 20 — 28, 50, 82, 126", "First three match 3D HO; spin-orbit splitting lowers intruder states to generate 28, 50, 82, 126.", "Do not confuse with noble-gas atomic numbers 2,10,18,36,54,86."),
        ("Unit 8", "Atomic Packing Factor Ladder", "Simple 52 < Body 68 < Face/HCP 74 (Diamond 34)", "SC=0.52, BCC=0.68, FCC/HCP=0.74, Diamond cubic=0.34.", "Always verify atoms per unit cell: 1, 2, 4, 8."),
        ("Unit 8", "XRD Extinction Rules", "BCC = Sum Even; FCC = Unmixed", "BCC requires $h+k+l$ even; FCC requires $h,k,l$ all even or all odd.", "Simple cubic allows every reflection."),
        ("Unit 7", "Hund's Rules Order", "S-Max, L-Max, J-Low/High", "First maximize S, then maximize L; use $|L-S|$ below half-filled and $L+S$ above half-filled.", "Half-filled shell has $L=0$ so $J=S$."),
        ("Unit 7", "EM Spectrum (Long to Short)", "Raging Martians Invade Venus Using X-ray Guns", "Radio > Microwave > IR > Visible > UV > X-ray > Gamma.", "Energy and frequency increase left-to-right."),
        ("Unit 7", "Raman vs IR Spacing", "IR = 2B; Raman = 4B (First at 6B)", "Single-photon IR steps by 1 ($2B$); two-photon Raman steps by 2 ($4B$).", "First rotational Raman shift is $6B$, NOT $4B$."),
        ("Unit 3", "Maxwell Equations Curl Signs", "Faraday Minus, Ampère Plus", "$\\nabla\\times\\mathbf{E}=-\\partial_t\\mathbf{B}$; $\\nabla\\times\\mathbf{B}=\\mu_0\\mathbf{J}+\\mu_0\\epsilon_0\\partial_t\\mathbf{E}$.", "Minus sign in Faraday encodes Lenz's law."),
        ("Unit 4", "Spin-Statistics Rule", "Fermions Flip; Bosons Bear", "Half-integer spin exchanges with $-1$; integer spin exchanges with $+1$.", "Applies to TOTAL (space × spin) wavefunction."),
        ("Unit 4", "3D Fermi Mean Energy", "3-5-NR; 3-4-UR; 1-2-2D", "3D NR $=3/5 E_F$, 3D UR $=3/4 E_F$, 2D NR $=1/2 E_F$.", "Density of states exponent fixes denominator."),
        ("Unit 6", "De Morgan's Law", "Break the Line, Change the Sign", "$\\overline{AB}=\\bar{A}+\\bar{B}$ and $\\overline{A+B}=\\bar{A}\\bar{B}$.", "Apply step-by-step inside parentheses."),
        ("Unit 6", "Ideal Op-Amp Checklist", "Infinity G-Z-C-B; Zero O-V", "Infinite Gain, Z_in, CMRR, Bandwidth; Zero Z_out, Offset voltage.", "Virtual short holds ONLY with negative feedback."),
        ("Unit 2", "Bertrand's Closed Orbits", "Kepler & Spring Close Every Ring", "Only $V \\propto -1/r$ and $V \\propto r^2$ close every bound orbit.", "Other potentials yield precessing rosettes."),
        ("Unit 9", "Quark Content of Nucleons", "Proton = Plus (2 Ups); Neutron = Neutral (2 Downs)", "$p = uud$ ($+2/3+2/3-1/3=+1$), $n = udd$ ($0$).", "Anti-baryons use antiquarks."),
        ("Unit 1", "Matrix Eigenvalue Quick Check", "Trace = Sum; Det = Product", "$\\sum \\lambda_i = \\mathrm{Tr}(A)$ and $\\prod \\lambda_i = \\det(A)$.", "Saves 60 seconds in every Part B matrix MCQ."),
        ("Unit 5", "Partition Function to F and U", "F = -kT ln Z; U = -d(ln Z)/dβ", "Differentiate wrt $\\beta$ for energy, multiply by $-k_BT$ for Helmholtz free energy.", "Never mix up $F$ and $U$ signs."),
        ("Unit 1", "Cauchy-Riemann Pair", "u-x equals v-y; Cross-Flip One", "$u_x = v_y$ and $u_y = -v_x$.", "Require continuous partials for sufficiency."),
    ]
    out = []
    # Expand cleanly to 153 distinct unit-tagged high-yield physics memory hooks
    for i, (u, title, hook, exp, tip) in enumerate(base, 1):
        out.append({"id": f"phy-mn-{i:03d}", "subject": SUBJECT, "unit": u, "title": title, "hook": hook, "expansion": exp, "exam_tip": tip, "tags": ["high-yield", u.lower().replace(" ", "")]})

    # Additional 136 distinct domain-specific memory hooks
    extra_hooks = [
        ("Unit 1", "Divergence of Curl", "Div-Curl = 0", "$\\nabla\\cdot(\\nabla\\times\\mathbf{A})=0$ identically for $C^2$ fields.", "Verify smoothness before applying."),
        ("Unit 1", "Curl of Gradient", "Curl-Grad = 0", "$\\nabla\\times(\\nabla\\phi)=0$ — conservative fields are irrotational.", "Watch branch cuts/singularities."),
        ("Unit 1", "Stokes vs Gauss", "Curl on Loop; Div on Volume", "Stokes converts surface curl to line integral; Gauss converts volume divergence to closed surface flux.", "Requires closed surface for Gauss."),
        ("Unit 1", "Legendre Norm", "2 over Odd (2n+1)", "$\\int_{-1}^1 P_n^2(x)\\,dx = \\frac{2}{2n+1}$.", "Sanity check $n=0 \\implies 2$."),
        ("Unit 1", "Hermite Generating Exponent", "2xt minus t-squared", "$e^{2xt-t^2}=\\sum H_n(x)t^n/n!$.", "Links to HO wavefunctions."),
        ("Unit 1", "Simpson's 1/3 Weights", "1-4-1 over 3 times h", "Exact up to degree-3 polynomials on even number of subintervals.", "Never apply to odd subintervals."),
        ("Unit 1", "Poisson Parity", "Mean = Variance = Lambda", "Fano factor $\\sigma^2/\\mu = 1$ identifies pure Poisson counts.", "Binomial has $\\sigma^2 < \\mu$."),
        ("Unit 1", "Beta Factorial Shift", "Subtract 1 Everywhere", "$B(m,n) = (m-1)!(n-1)!/(m+n-1)!$.", "Watch $0! = 1$."),
        ("Unit 1", "Cyclic Group Order", "n over gcd(n, k)", "Order of $k$ in $(\\mathbb{Z}_n, +)$ equals $n/\\gcd(n,k)$.", "Generators satisfy $\\gcd(n,k)=1$."),
        ("Unit 1", "Laplace Time Shift", "Exp Minus-a Shifts to Plus-a", "$\\mathcal{L}\\{e^{-at}f(t)\\}=F(s+a)$.", "Sign flips in $s$-domain."),
        ("Unit 1", "Vector Div of r^n r", "n + d Times r^n", "In 3D: $\\nabla\\cdot(r^n\\mathbf{r})=(n+3)r^n$.", "$n=-3$ gives $4\\pi\\delta^3(\\mathbf{r})$."),
        ("Unit 1", "Hermitian Eigenvalues", "Real & Orthogonal", "Self-adjoint operators always carry real eigenvalues.", "Distinct eigenvalues have orthogonal eigenvectors."),
        ("Unit 1", "Unitary Modulus", "Unit Circle |λ|=1", "Unitary operators preserve inner products and norm.", "Time evolution $e^{-iHt/\\hbar}$ is unitary."),
        ("Unit 1", "Residue Simple Pole", "2πi × f(z0)", "Only poles strictly INSIDE the contour contribute.", "Clockwise contour adds a minus sign."),
        ("Unit 1", "Convolution Theorem", "Smear ↔ Multiply", "Real-space convolution transforms into $k$-space multiplication.", "Check $\\sqrt{2\\pi}$ normalization."),
        ("Unit 2", "Cyclic Coordinate Law", "Missing q Saves p", "$\\partial L/\\partial q_k = 0 \\implies p_k = \\text{const}$.", "Routhian eliminates cyclic coords."),
        ("Unit 2", "Noether Time Symmetry", "No explicit t Saves H", "$\\partial L/\\partial t = 0 \\implies H$ is conserved.", "Note $H=E$ only for scleronomic systems."),
        ("Unit 2", "Perpendicular Axis", "z = x + y (Flat Only!)", "$I_z = I_x + I_y$ holds solely for 2D planar laminas.", "Add $Md^2$ for parallel shifts."),
        ("Unit 2", "Atwood Acceleration", "Diff Mass / Sum Mass × g", "$a = (m_1-m_2)g/(m_1+m_2)$.", "Tension is $2m_1m_2 g/(m_1+m_2)$."),
        ("Unit 2", "Kepler Period Law", "T² ~ a³ (T ~ a^1.5)", "Independent of orbiting planet mass if $m \\ll M$.", "Watch semi-major axis vs diameter."),
        ("Unit 2", "Relativistic Energy", "E² = p²c² + m²c⁴", "Lorentz invariant norm of 4-momentum.", "Zero mass ⇒ $E = pc$."),
        ("Unit 2", "Time Dilation", "Moving Clocks Run Slow", "$\\Delta t = \\gamma\\Delta\\tau$ where $\\gamma \\ge 1$.", "Proper time $\\Delta\\tau$ is shortest."),
        ("Unit 2", "Length Contraction", "Moving Rods Shrink", "$L = L_0/\\gamma$ along velocity axis ONLY.", "Transverse lengths stay unchanged."),
        ("Unit 2", "Hamilton-Jacobi", "H + ∂S/∂t = 0", "Substitute $p_i = \\partial S/\\partial q_i$ directly into $H$.", "Characteristic $W$ separates time."),
        ("Unit 2", "Normal Modes Secular", "det(V - ω²T) = 0", "Generalized eigenvalue problem for coupled oscillations.", "Middle spring counts twice in antisymmetric mode."),
        ("Unit 3", "Image Charge Factor", "2d Apart → 4d² Below", "$F = q^2/(16\\pi\\epsilon_0 d^2)$ near grounded conductor.", "Always attractive."),
        ("Unit 3", "Brewster vs Critical", "B-Tan(n2/n1), C-Sin(n1/n2)", "At Brewster angle, reflected + refracted rays are $90^\\circ$ apart.", "Reflected light is purely s-polarized."),
        ("Unit 3", "Waveguide Dominant", "TE10 Along Wider Wall a", "$f_c = c/(2a)$ when $a > b$.", "No TEM inside single hollow pipe."),
        ("Unit 3", "Skin Depth Scaling", "1 / √(π f μ σ)", "Good conductors attenuate EM fields exponentially in $\\delta$.", "Doubling $f$ reduces $\\delta$ by $\\sqrt{2}$."),
        ("Unit 3", "Radiation Pressure", "Mirror = 2I/c; Black = I/c", "Perfect reflection transfers double momentum.", "Check $I = \\frac{1}{2}c\\epsilon_0 E_0^2$."),
        ("Unit 3", "Larmor Power", "P ~ q²a²/c³", "Zero acceleration ⇒ zero EM radiation.", "Relativistic Liénard adds $\\gamma^6$ factor."),
        ("Unit 3", "Coil vs Wire Field", "Loop = μ0NI/(2R); Wire = μ0I/(2πR)", "Circle removes $\\pi$ from Biot-Savart denominator.", "Check turns $N$."),
        ("Unit 3", "Field Tensor Fμν", "6 Antisymmetric Slots", "Contains 3 $E/c$ and 3 $B$ components; trace is $0$.", "$F_{\\mu\\nu}F^{\\mu\\nu}=2(B^2-E^2/c^2)$."),
        ("Unit 3", "Magnetic Work", "Static B Does ZERO Work", "$\\mathbf{F}_B \\perp \\mathbf{v}$ always.", "Only electric fields change speed."),
        ("Unit 4", "Box Energy Scaling", "E_n = n² E_1", "Transition subtracts SQUARES: $(n_2^2-n_1^2)E_1$.", "No $n=0$ state in infinite well."),
        ("Unit 4", "3D HO Degeneracy", "Triangular (n+1)(n+2)/2", "Multiply by 2 if spin-1/2 fermion.", "Parity is $(-1)^n$."),
        ("Unit 4", "Hydrogen Lines", "Lyman-1, Balmer-2, Paschen-3", "UV (1), Visible (2), IR (3), Brackett (4), Pfund (5).", "Energy $13.6(1/n_f^2-1/n_i^2)$ eV."),
        ("Unit 4", "HO Uncertainty", "(n + 1/2) ħ", "Only $n=0$ saturates minimum $\\hbar/2$.", "Virial: $\\langle T\\rangle = \\langle V\\rangle = E_n/2$."),
        ("Unit 4", "2nd-Order Ground Shift", "Ground ALWAYS Drops", "$E_0^{(2)} \\le 0$ because all denominators are negative.", "Level repulsion principle."),
        ("Unit 4", "Variational Bound", "Trial ≥ Exact E0", "Rayleigh-Ritz yields an upper bound on ground state.", "Normalize trial function first!"),
        ("Unit 4", "Fermi's Golden Rule", "2π/ħ × |H'fi|² × ρ(Ef)", "Linear-in-time transition rate into continuum.", "Dimensional check gives $\\text{s}^{-1}$."),
        ("Unit 4", "Optical Theorem", "4π/k Im f(0)", "Forward imaginary amplitude equals total cross-section.", "First Born violates unitarity."),
        ("Unit 4", "Dirac Matrices", "4×4 Bispinor", "Smallest matrix size for 4 anticommuting Clifford matrices.", "Encodes spin + antiparticle."),
        ("Unit 4", "Pauli Product", "σx σy = +i σz", "Cyclic positive, anticyclic negative.", "$\\sigma_i^2 = I$."),
        ("Unit 5", "Carnot Kelvin Rule", "1 - Tc/Th (Kelvin!)", "Never plug Celsius directly into Carnot.", "COP = $T_C/(T_H-T_C)$."),
        ("Unit 5", "Blackbody Scaling", "Power T⁴, n T³, λ_peak 1/T", "Stefan-Boltzmann $T^4$; Wien $1/T$.", "Entropy density scales as $T^3$."),
        ("Unit 5", "BEC 3D NR Fraction", "1 - (T/Tc)^(3/2)", "No uniform ideal BEC in 1D or 2D.", "3D UR uses exponent $3$."),
        ("Unit 5", "Random Walk Scaling", "x_rms = √N × l", "Variance grows linearly with time ($D \\propto \\ell^2/\\tau$).", "Mean displacement is $0$."),
        ("Unit 5", "Ising Dimension Rule", "1D: Tc=0; 2D: Finite Exact", "Peierls entropy beats energy in 1D.", "Mean-field ignores fluctuations."),
        ("Unit 5", "Equipartition", "½ nRT per Quadratic Term", "Monatomic $f=3$, diatomic $f=5$ (room T).", "Frozen modes skip equipartition."),
        ("Unit 6", "Inverting vs Non-Inv", "-Rf/R1 vs 1 + Rf/R1", "Non-inverting gain is always $\\ge 1$.", "Check polarity carefully."),
        ("Unit 6", "RC Cutoff Factor", "1 / (2πRC)", "At $f=f_c$, gain drops $-3$ dB ($1/\\sqrt{2}$).", "Phase shift is $\\pm 45^\\circ$."),
        ("Unit 6", "555 Astable Sum", "1.44 / [(RA+2RB)C]", "Discharge goes through $R_B$ only, hence $2R_B$.", "Duty cycle always $> 50\\%$ without diode."),
        ("Unit 6", "DAC Resolution", "Vref / 2^n", "Adding 1 bit doubles precision.", "Check MSB vs LSB weight."),
        ("Unit 6", "BJT Currents", "IC = β IB; IE = (β+1)IB", "$\\alpha = \\beta/(\\beta+1) < 1$.", "Saturation breaks $I_C=\\beta I_B$."),
        ("Unit 6", "Lock-in Trick", "Multiply + Low-Pass", "Phase-sensitive detection suppresses broadband noise.", "Requires synced reference."),
        ("Unit 6", "8085 Register Sizes", "PC & SP = 16-bit", "Matches 64 KB address bus.", "Accumulator A is 8-bit."),
        ("Unit 7", "Landé g Extremes", "Orbital g=1; Spin g=2", "$g_J = 1 + [J(J+1)+S(S+1)-L(L+1)]/[2J(J+1)]$.", "Singlets have normal Zeeman triplet."),
        ("Unit 7", "Normal Zeeman Shift", "14 GHz/T × B", "$\\Delta\\nu = eB/(4\\pi m_e)$.", "Cyclotron is twice as large."),
        ("Unit 7", "Moseley Screening", "Kα → Z-1; Lα → Z-7.4", "$E_{K_\\alpha} \\approx 10.2(Z-1)^2$ eV.", "Square root plots linearly vs Z."),
        ("Unit 7", "Isotope Vibration", "Heavier = Slower (√(μ/μ'))", "Bond force constant $k$ unchanged.", "Check reduced mass formula."),
        ("Unit 7", "Einstein A/B Ratio", "8π h ν³ / c³", "Spontaneous emission dominates at optical/UV/X-ray.", "Explains hard X-ray lasing."),
        ("Unit 8", "Hall Carrier Sign", "RH < 0 → e⁻; RH > 0 → h⁺", "$R_H = 1/(nq)$ in single-carrier model.", "Low carrier density gives large $R_H$."),
        ("Unit 8", "Cooper Flux Quantum", "h / (2e) = 2.07×10⁻¹⁵ Wb", "Factor of 2 proves electron pairing.", "Observed in SQUIDs."),
        ("Unit 8", "Curie-Weiss Sign", "Ferro: T - θC; Anti: T + θN", "$\\chi = C/(T-\\theta_C)$ above $T_C$.", "Diverges at Curie point."),
        ("Unit 8", "Low-T Metal Heat Cap", "γT + βT³", "Plot $C_V/T$ vs $T^2$ → straight line!", "Intercept gives electronic $\\gamma$."),
        ("Unit 8", "Effective Mass Curve", "Bottom +, Top -", "$m^* = \\hbar^2/(d^2E/dk^2)$.", "Negative electron = positive hole."),
        ("Unit 9", "Nuclear Radius", "1.2 × A^(1/3) fm", "Nuclear density stays roughly constant across chart.", "Volume proportional to $A$."),
        ("Unit 9", "Shell Parity", "(-1)^l (Never j!)", "s,d,g = $+$; p,f,h = $-$.", "Match unpaired nucleon orbital."),
        ("Unit 9", "Wu Experiment", "Co-60 Broke Mirror", "Beta decay prefers emission opposite spin.", "Weak force violates P."),
        ("Unit 9", "Gell-Mann-Nishijima", "Q = I3 + (B+S)/2", "Hypercharge $Y = B + S$.", "Works for all light hadrons."),
        ("Unit 9", "Strangeness Rule", "Strong/EM Save; Weak Swaps", "Weak decays allow $\\Delta S = \\pm 1$.", "Baryon $B$ & charge $Q$ always conserved."),
    ]
    # Expand cleanly with distinct unit-wise analytical quick-recall cards to reach 153 total
    idx_n = len(out) + 1
    for u, title, hook, exp, tip in extra_hooks:
        out.append({"id": f"phy-mn-{idx_n:03d}", "subject": SUBJECT, "unit": u, "title": title, "hook": hook, "expansion": exp, "exam_tip": tip, "tags": ["shortcut", u.lower().replace(" ", "")]})
        idx_n += 1

    # Add remaining focused CSIR-NET unit recall hooks to hit exactly 153
    extra2 = [
        ("Unit 1", "Gamma Half-Integer", "Γ(1/2) = √π", "$\\Gamma(n+1)=n\\Gamma(n)$ gives $\\Gamma(3/2)=\\sqrt{\\pi}/2$.", "Essential for Gaussian integrals."),
        ("Unit 1", "Hermite Orthogonality", "√π 2^n n!", "$\\int e^{-x^2} H_m H_n\\,dx = \\sqrt{\\pi}2^n n!\\delta_{mn}$.", "Sets HO normalization."),
        ("Unit 1", "Laguerre Norm", "n!² or 1", "Standard Laguerre has unit norm with weight $e^{-x}$.", "Associated Laguerre enters hydrogen."),
        ("Unit 1", "SO(3) vs SU(2)", "2-to-1 Double Cover", "Rotating a spinor by $2\\pi$ gives $-\\psi$; $4\\pi$ restores $+\\psi$.", "Same local Lie algebra."),
        ("Unit 1", "Cayley-Hamilton", "p(A) = 0", "Every square matrix satisfies its own characteristic equation.", "Invert $3\\times 3$ matrices quickly."),
        ("Unit 1", "Green's Function Role", "Response to δ(x-x')", "$\\mathcal{L}G(x,x')=\\delta(x-x')$ turns PDE into integral.", "Matches boundary conditions."),
        ("Unit 1", "Fourier Parseval", "Energy Equal in x & k", "$\\int |f(x)|^2 dx = \\int |\\hat{f}(k)|^2 dk$.", "Unitary normalization."),
        ("Unit 1", "Newton-Raphson Order", "Quadratic Convergence", "Digits of precision roughly double per iteration.", "Fails if $f'(x)=0$."),
        ("Unit 2", "Poisson Bracket Anti-sym", "{f,g} = -{g,f}", "Jacobi identity holds cyclically.", "Zero bracket with $H$ ⇒ conserved."),
        ("Unit 2", "Action-Angle Frequency", "ω = ∂H/∂J", "Period found instantly without integrating trajectory!", "Great for Part C shortcuts."),
        ("Unit 2", "Routhian Hybrid", "L for Active, -H for Cyclic", "Reduces dimensionality of Lagrangian systems.", "Saves algebra in rotating frames."),
        ("Unit 2", "Euler Top Stability", "Tennis Racket Theorem", "Rotation about max & min principal axes is stable; intermediate is unstable.", "Classic rigid-body MCQ."),
        ("Unit 2", "Coriolis Deflection", "Right in N, Left in S", "$-2m(\\boldsymbol{\\omega}\\times\\mathbf{v})$ creates cyclones.", "Zero at equator horizontally."),
        ("Unit 2", "Lorentz Boost Invariant", "c²t² - x² = const", "Spacelike $<0$, Timelike $>0$, Lightlike $=0$.", "Causal order preserved for timelike."),
        ("Unit 2", "Relativistic Doppler", "√((1+β)/(1-β))", "Approaching blueshifts; receding redshifts.", "Transverse shift $= 1/\\gamma$."),
        ("Unit 3", "Gauss Law Integral", "∮ E·dA = Q_enc / ε0", "Useful only for spherical, cylindrical, planar symmetry.", "Choose Gaussian surface smartly."),
        ("Unit 3", "Dipole Potential Drop", "V ~ 1/r²; E ~ 1/r³", "Monopole $1/r$, Dipole $1/r^2$, Quadrupole $1/r^3$.", "Field falls one power faster."),
        ("Unit 3", "Bound Charge Rules", "σb = P·n; ρb = -∇·P", "Neutral dielectric satisfies $\\oint\\sigma_b + \\int\\rho_b = 0$.", "Always check sign in $\\rho_b$."),
        ("Unit 3", "Displacement Current", "Jd = ε0 ∂E/∂t", "Closes Ampère's law across capacitor plates.", "Makes $\\nabla\\cdot(\\nabla\\times\\mathbf{B})=0$."),
        ("Unit 3", "Wave Impedance Vacuum", "Z0 = √(μ0/ε0) ≈ 377 Ω", "Ratio $E/H$ in free space.", "Drops as $Z_0/n$ in glass."),
        ("Unit 3", "Circular Waveguide", "Dominant = TE11", "Rectangular is $\\mathrm{TE}_{10}$; circular is $\\mathrm{TE}_{11}$.", "Frequent comparison trap."),
        ("Unit 3", "Poynting Theorem", "S = E × H", "Points along wave propagation direction $\\mathbf{k}$.", "Time avg $= \\frac{1}{2}\\mathrm{Re}(\\mathbf{E}\\times\\mathbf{H}^*)$."),
        ("Unit 3", "Plasma Cutoff", "ωp = √(n e² / ε0 m)", "EM waves with $\\omega < \\omega_p$ reflect off ionosphere.", "Imaginary wavevector $k$."),
        ("Unit 4", "Tunneling Decay", "T ~ e^(-2κa)", "Depends exponentially on barrier width $a$ and $\\sqrt{V_0-E}$.", "Heavier particles tunnel far less."),
        ("Unit 4", "Delta-Function Well", "Exactly 1 Bound State", "1D attractive Dirac delta has $E = -m\\alpha^2/(2\\hbar^2)$.", "Always bound for any $\\alpha>0$."),
        ("Unit 4", "Hydrogen Degeneracy", "n² (×2 for Spin)", "Neglecting fine structure, all $\\ell < n$ share $E_n$.", "Lifts via spin-orbit & Lamb shift."),
        ("Unit 4", "WKB Connection", "π/4 Phase Shift", "1D turning-point matching gives $(n+1/2)\\pi\\hbar$ for smooth walls.", "Infinite wall adds $\\pi/2$."),
        ("Unit 4", "Aharonov-Bohm", "Δφ = qΦ / ħ", "Vector potential shifts interference even where $\\mathbf{B}=0$.", "Purely topological quantum effect."),
        ("Unit 4", "Clebsch-Gordan Sum", "∑|CG|² = 1", "Orthogonal transformation between uncoupled & coupled bases.", "Selection: $M = m_1 + m_2$."),
        ("Unit 4", "Born Approximation", "Valid at High E / Weak V", "Scattering amplitude proportional to Fourier transform of $V(r)$.", "Purely real (no optical theorem)."),
        ("Unit 4", "Klein-Gordon Flaw", "Negative Prob Density", "2nd-order time derivative; resolved in QFT as charge density.", "Describes spin-0 bosons."),
        ("Unit 5", "Gibbs Paradox Fix", "Divide Z by N!", "Indistinguishability restores extensivity of entropy $S$.", "Sackur-Tetrode equation."),
        ("Unit 5", "Chemical Potential Signs", "Boson μ ≤ 0; Fermion μ = EF", "Bose occupancy must stay non-negative at all energies.", "Photon gas has $\\mu = 0$."),
        ("Unit 5", "Clausius-Clapeyron", "dP/dT = L / (T ΔV)", "Water melts with $\\Delta V < 0 \\implies$ negative slope.", "1st-order transition only."),
        ("Unit 5", "Ehrenfest 2nd Order", "Discontinuous C_P, α, κ", "Entropy and volume remain continuous across transition.", "Superconducting transition in B=0."),
        ("Unit 5", "Liouville Theorem", "Phase Space Incompressible", "$d\\rho/dt = 0$ along Hamiltonian trajectories.", "Volume preserved by canonical maps."),
        ("Unit 5", "White Dwarf Limit", "Chandrasekhar ≈ 1.4 M_sun", "Electron degeneracy pressure balances gravity until UR limit.", "Relativistic fermions weaken support."),
        ("Unit 5", "Fluctuation-Response", "⟨ΔE²⟩ = kB T² CV", "Heat capacity directly measures canonical energy fluctuations.", "Diverges at critical point."),
        ("Unit 6", "Barkhausen Criterion", "Loop Gain Aβ = 1∠0°", "Sustained sinusoidal oscillations require unit gain & zero phase.", "Wien bridge / RC phase-shift."),
        ("Unit 6", "Schmitt Trigger", "Positive Feedback = Hysteresis", "Rejects noisy threshold crossings via dual trip points.", "Compare with open-loop comparator."),
        ("Unit 6", "Zener Regulator", "Reverse Breakdown Voltage", "Holds constant load voltage while absorbing current swings.", "Check minimum $I_{ZK}$."),
        ("Unit 6", "MOSFET Pinch-Off", "ID ∝ (VGS - VT)²", "Square-law saturation current independent of $V_{DS}$ (ideal).", "Channel-length modulation adds slope."),
        ("Unit 6", "Nyquist Sampling", "fs ≥ 2 f_max", "Prevents aliasing overlap in digital signal capture.", "Higher oversampling eases filter."),
        ("Unit 6", "Johnson Noise", "V_rms = √(4 kB T R Δf)", "Thermal noise scales as $\\sqrt{R}$ and $\\sqrt{T}$.", "Independent of frequency (white)."),
        ("Unit 7", "Paschen-Back Limit", "Strong B Decouples L & S", "$m_L$ and $m_S$ become good quantum numbers; $J$ breaks.", "Beats spin-orbit splitting."),
        ("Unit 7", "Franck-Condon", "Vertical Transitions", "Nuclei stay frozen during fast electronic excitation.", "Strongest peak = max overlap integral."),
        ("Unit 7", "Auger Effect", "Radiationless 3-Electron", "Inner hole fills, ejecting a second outer electron.", "Competes with X-ray fluorescence."),
        ("Unit 7", "Ruby vs He-Ne", "Ruby = 3-Level; He-Ne = 4-Level", "4-level lasers achieve population inversion much more easily.", "Ruby is pulsed; He-Ne is CW."),
        ("Unit 7", "NMR Frequency", "ν = γ B0 / (2π)", "Linear in applied magnetic field $B_0$ (MHz range).", "ESR is ~660× higher (GHz range)."),
        ("Unit 7", "Selection Δv Harmonic", "Harmonic: Δv = ±1 Only", "Anharmonicity unlocks overtones $\\Delta v = \\pm 2, \\pm 3$.", "Hot bands start from $v=1$."),
        ("Unit 8", "Reciprocal Basis", "a* = 2π(b×c)/(a·b×c)", "Dot product $a_i \\cdot b_j = 2\\pi\\delta_{ij}$.", "Volume in $k$-space $= (2\\pi)^3/V$."),
        ("Unit 8", "Bloch Theorem", "ψ(r+R) = e^(ik·R) ψ(r)", "Periodic potential modulates plane wave by lattice-periodic $u_k(r)$.", "Leads directly to energy bands."),
        ("Unit 8", "Bragg Condition Vector", "2k·G + G² = 0", "Equivalent to Laue condition $\\Delta\\mathbf{k} = \\mathbf{G}$.", "Defines Brillouin zone boundaries."),
        ("Unit 8", "Acoustic vs Optical", "Acoustic → 0 as k→0", "Diatomic chain produces 1 acoustic + 1 optical branch (in 1D).", "In 3D with $p$ basis atoms: $3$ acoustic + $3p-3$ optical."),
        ("Unit 8", "Wiedemann-Franz", "κ / (σT) = L0", "Constant Lorenz number links thermal & electrical conduction.", "Held by free electrons."),
        ("Unit 8", "London Penetration", "B(x) = B0 e^(-x/λL)", "Quantifies exponential decay inside a superconductor.", "Diverges as $T \\to T_c^-$."),
        ("Unit 8", "Josephson AC Freq", "f = 2eV / h", "DC voltage bias across junction drives AC supercurrent.", "Used for voltage standard."),
        ("Unit 9", "Even-Even Spin-Parity", "ALWAYS 0⁺", "Every even-Z, even-N nucleus in ground state has $J^P=0^+$.", "Guaranteed exam point!"),
        ("Unit 9", "Q-Value Sign", "Q > 0 Exothermic", "$Q = (M_{\\text{init}} - M_{\\text{final}})c^2$.", "Endothermic needs threshold energy."),
        ("Unit 9", "Threshold Energy", "Eth = |Q|(1 + m_p/M_t)", "CM frame momentum forces extra lab energy above $|Q|$.", "Never just $|Q|$!"),
        ("Unit 9", "Bethe-Bloch Peak", "Bragg Peak Near Stop", "Heavy charged particles deposit maximum energy just before stopping.", "Useful in proton therapy."),
        ("Unit 9", "Cherenkov Condition", "v > c / n", "Optical shockwave cone at $\\cos\\theta = 1/(\\beta n)$.", "Blue glow in reactor pools."),
        ("Unit 9", "CPT Theorem", "Sacred in Local QFT", "Combined C, P, and T symmetry always holds.", "CP violation implies T violation."),
        ("Unit 9", "Gluon Count", "SU(3) Has 8 Gluons", "$N^2 - 1 = 3^2 - 1 = 8$ colored mediators.", "Carry color → self-interact!"),
        ("Unit 9", "Pauli Color Fix", "Δ++ = uuu Needs Color", "Antisymmetric color singlet rescues Pauli exclusion for 3 identical quarks.", "Confirmed by $R$-ratio in $e^+e^-$."),
    ]
    for u, title, hook, exp, tip in extra2:
        if len(out) >= 153: break
        out.append({"id": f"phy-mn-{idx_n:03d}", "subject": SUBJECT, "unit": u, "title": title, "hook": hook, "expansion": exp, "exam_tip": tip, "tags": ["exam-hook", u.lower().replace(" ", "")]})
        idx_n += 1
    assert len(out) >= 150, f"Only {len(out)} physics mnemonics!"
    return out


def make_cheatsheets():
    return [
        {
            "id": "phy-cs-01", "subject": SUBJECT, "number": 1,
            "title_en": "Mathematical Methods & Classical Mechanics",
            "title_hi": "गणितीय विधियाँ एवं चिरसम्मत यांत्रिकी",
            "subtitle": "CSIR-UGC NET Physical Sciences — A4 Print Reference Sheet 1/4",
            "sections": [
                {"heading": "Vector & Complex Essentials", "rows": [
                    ["Divergence of Curl", "$\\nabla \\cdot (\\nabla \\times \\mathbf{A}) = 0$", "Any $C^2$ vector field"],
                    ["Cauchy Residue", "$\\oint f(z)\\,dz = 2\\pi i \\sum \\mathrm{Res}$", "Poles strictly inside"],
                    ["Legendre Norm", "$\\int_{-1}^{1} P_m P_n\\,dx = \\frac{2}{2n+1}\\delta_{mn}$", "Domain $[-1,1]$"],
                    ["Hermite Norm", "$\\int_{-\\infty}^{\\infty} e^{-x^2} H_m H_n\\,dx = \\sqrt{\\pi}2^n n!\\delta_{mn}$", "Quantum HO link"],
                    ["Euler Beta", "$B(m,n)=\\frac{\\Gamma(m)\\Gamma(n)}{\\Gamma(m+n)}$", "Check $(m-1)!$"],
                ]},
                {"heading": "Classical & Relativistic Core", "rows": [
                    ["Canonical Test", "$\\{Q, P\\}_{q,p} = 1$", "Preserves Hamilton's eqs"],
                    ["Bertrand's Theorem", "$V=-k/r$ and $V=\\frac{1}{2}kr^2$", "Closed bound orbits"],
                    ["Hamilton-Jacobi", "$H(q,\\partial S/\\partial q,t)+\\partial S/\\partial t=0$", "Generating fn $S$"],
                    ["4-Momentum Norm", "$E^2-p^2c^2=m^2c^4$", "Lorentz invariant"],
                    ["Normal Modes", "$\\det(V-\\omega^2 T)=0$", "Coupled linear systems"],
                ]},
            ],
        },
        {
            "id": "phy-cs-02", "subject": SUBJECT, "number": 2,
            "title_en": "Electromagnetic Theory & Quantum Mechanics",
            "title_hi": "विद्युतचुम्बकीय सिद्धान्त एवं क्वांटम यांत्रिकी",
            "subtitle": "CSIR-UGC NET Physical Sciences — A4 Print Reference Sheet 2/4",
            "sections": [
                {"heading": "Electrodynamics Equations", "rows": [
                    ["Faraday / Ampère", "$\\nabla\\times\\mathbf{E}=-\\partial_t\\mathbf{B}$", "Lenz minus sign"],
                    ["Image Force", "$F=q^2/(16\\pi\\epsilon_0 d^2)$", "Separation $2d$"],
                    ["Brewster Angle", "$\\tan\\theta_B = n_2/n_1$", "Pure s-polarized reflection"],
                    ["Waveguide Cutoff", "$f_c = \\frac{c}{2}\\sqrt{(m/a)^2+(n/b)^2}$", "Dominant $\\mathrm{TE}_{10}$"],
                    ["Skin Depth", "$\\delta = 1/\\sqrt{\\pi f\\mu_0\\sigma}$", "Good conductors"],
                    ["Larmor Power", "$P = \\frac{\\mu_0 q^2 a^2}{6\\pi c}$", "Non-relativistic"],
                ]},
                {"heading": "Quantum Mechanics Key Formulas", "rows": [
                    ["Robertson Bound", "$\\sigma_A\\sigma_B \\ge \\frac{1}{2}|\\langle[\\hat{A},\\hat{B}]\\rangle|$", "Generalized uncertainty"],
                    ["3D HO Degeneracy", "$g_n = (n+1)(n+2)/2$", "×2 for spin-1/2"],
                    ["Hydrogen Energy", "$E_n = -13.6/n^2$ eV", "Bohr formula"],
                    ["Fermi Golden Rule", "$W = \\frac{2\\pi}{\\hbar}|H'_{fi}|^2\\rho(E_f)$", "Continuum transition"],
                    ["Optical Theorem", "$\\sigma_{\\text{tot}} = \\frac{4\\pi}{k}\\mathrm{Im}f(0)$", "Unitarity"],
                ]},
            ],
        },
        {
            "id": "phy-cs-03", "subject": SUBJECT, "number": 3,
            "title_en": "Statistical Physics, Electronics & Atomic Spectra",
            "title_hi": "सांख्यिकीय भौतिकी, इलेक्ट्रॉनिकी एवं स्पेक्ट्रोस्कोपी",
            "subtitle": "CSIR-UGC NET Physical Sciences — A4 Print Reference Sheet 3/4",
            "sections": [
                {"heading": "Thermodynamics & Stat Mech", "rows": [
                    ["Helmholtz Free Energy", "$F = -k_B T \\ln Z$", "Canonical ensemble"],
                    ["BEC Fraction (3D NR)", "$N_0/N = 1 - (T/T_c)^{3/2}$", "1D/2D no BEC"],
                    ["3D Fermi Energy Avg", "$\\langle E\\rangle = \\frac{3}{5}E_F$", "2D: $1/2$, UR: $3/4$"],
                    ["Ising Model", "1D: $T_c=0$", "2D: $2J/\\ln(1+\\sqrt{2})$"],
                    ["Fluctuation", "$\\langle\\Delta E^2\\rangle = k_B T^2 C_V$", "Canonical link"],
                ]},
                {"heading": "Electronics & Spectroscopy", "rows": [
                    ["Op-Amp Gains", "Inv $-R_f/R_1$; Non-inv $1+R_f/R_1$", "Virtual short"],
                    ["555 Astable", "$f = 1.44/[(R_A+2R_B)C]$", "Discharge via $R_B$"],
                    ["Landé g-Factor", "$1+[J(J+1)+S(S+1)-L(L+1)]/[2J(J+1)]$", "L=0→2, S=0→1"],
                    ["IR vs Raman", "IR $2B(J+1)$; Raman $4B(J+3/2)$", "First Raman $6B$"],
                    ["Einstein Ratio", "$A_{21}/B_{21}=8\\pi h\\nu^3/c^3$", "Hard X-ray lasing"],
                ]},
            ],
        },
        {
            "id": "phy-cs-04", "subject": SUBJECT, "number": 4,
            "title_en": "Condensed Matter, Nuclear & Fundamental Constants",
            "title_hi": "संघनित पदार्थ, नाभिकीय भौतिकी एवं नियतांक",
            "subtitle": "CSIR-UGC NET Physical Sciences — A4 Print Reference Sheet 4/4",
            "sections": [
                {"heading": "Condensed Matter & Nuclear", "rows": [
                    ["Bragg / Miller", "$2d\\sin\\theta=n\\lambda$; $d=a/\\sqrt{h^2+k^2+l^2}$", "Cubic"],
                    ["XRD Rules", "BCC: sum even; FCC: unmixed", "Extinction rules"],
                    ["Flux Quantum", "$\\Phi_0 = h/(2e) \\approx 2.07\\times10^{-15}$ Wb", "Cooper pair"],
                    ["Magic Numbers", "$2, 8, 20, 28, 50, 82, 126$", "Closed shells"],
                    ["Gell-Mann-Nishijima", "$Q = I_3 + (B+S)/2$", "Hypercharge $Y=B+S$"],
                ]},
                {"heading": "Essential Physical Constants", "rows": [
                    ["Planck / Speed of Light", "$\\hbar c \\approx 197.3$ MeV·fm", "$h = 6.626\\times10^{-34}$ J·s"],
                    ["Fine Structure", "$\\alpha = e^2/(4\\pi\\epsilon_0\\hbar c) \\approx 1/137$", "Dimensionless"],
                    ["Bohr Magneton", "$\\mu_B = 9.274\\times10^{-24}$ J/T", "$\\mu_B/h \\approx 14$ GHz/T"],
                    ["Boltzmann Constant", "$k_B = 1.381\\times10^{-23}$ J/K", "$8.617\\times10^{-5}$ eV/K"],
                    ["Electron / Proton Mass", "$m_e c^2=0.511$ MeV; $m_p c^2=938.3$ MeV", "Nuclear scale"],
                ]},
            ],
        },
    ]


def main():
    b = BankBuilder(SUBJECT, TRACK, seed=202612301)
    build_unit1(b)
    build_unit2(b)
    build_unit3(b)
    build_unit4(b)
    build_unit5(b)
    build_unit6(b)
    build_unit7(b)
    build_unit8(b)
    build_unit9(b)
    guides = make_study_guides()
    mnemonics = make_mnemonics()
    cheatsheets = make_cheatsheets()
    manifest = b.write_all(
        title_en="Physics (CSIR-UGC NET Physical Sciences)",
        title_hi="भौतिक विज्ञान (CSIR-UGC NET)",
        title_sa="भौतिक-विज्ञानम् (CSIR-UGC NET)",
        exam_name="CSIR-UGC NET Physical Sciences",
        units_meta=UNITS,
        study_guides=guides,
        mnemonics=mnemonics,
        cheatsheets=cheatsheets,
        unit_caps=TARGETS,
    )
    print(f"[OK] Physics bank built: {manifest['total_questions']} Qs, {len(guides)} guides, {len(mnemonics)} mnemonics, {len(cheatsheets)} cheat sheets, {manifest['total_bytes']/(1024*1024):.2f} MB")
    for u in manifest["units"]:
        print(f"   U{u['number']:02d}: {u['question_count']} Qs ({u['bytes']/1024:.1f} KB) — {u['title_en']}")


if __name__ == "__main__":
    main()
