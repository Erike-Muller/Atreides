"""
lattice_utils.py  --  SHARED HELPER FILE (owner: Person 2)
==========================================================
Used by:  pages/2_Lattices.py  (Person 2)
          pages/3_LWE_Noise.py (Person 3)
          pages/4_Showdown.py  (Person 4)

RULE: do NOT rename or delete any function in this file, and do NOT change
what a function returns. Other pages depend on these exact names.
You may ADD new functions at the bottom.

Convention: a 2D basis is a list of two vectors [b1, b2],
each vector is a tuple/list (x, y) of numbers.
"""

import math
import numpy as np
import plotly.graph_objects as go

# Colours shared by every page (keep the app looking consistent)
COLOR_POINT = "#C8D6FF"      # grey lattice points
COLOR_B1 = "#FFB340"         # basis vector 1 (amber)
COLOR_B2 = "#2F80FF"         # basis vector 2 (blue)
COLOR_HIGHLIGHT = "#30D158"  # green: correct / shortest
COLOR_WRONG = "#FF453A"      # red: wrong answer
COLOR_TARGET = "#FF6FD8"     # pink: target point


def det2(basis):
    """Determinant of the 2x2 basis = signed area of the parallelogram."""
    (a, b), (c, d) = basis
    return a * d - b * c


def lattice_points(basis, view=12, coeff_range=40):
    """
    Return an (N, 2) numpy array of lattice points a*b1 + c*b2
    that fall inside the square [-view, view] x [-view, view].
    coeff_range = how many multiples of each vector to try.
    """
    # Generate from the REDUCED basis of the same lattice, so we never miss
    # points when the given basis is long and skewed.
    if abs(det2(basis)) > 1e-9:
        red = gauss_reduce_steps(basis)[-1]
        basis = (red["b1"], red["b2"])
        shortest = math.hypot(*basis[0])
        coeff_range = max(coeff_range, int(2 * view / max(shortest, 1e-9)) + 2)
    b1 = np.array(basis[0], dtype=float)
    b2 = np.array(basis[1], dtype=float)
    r = np.arange(-coeff_range, coeff_range + 1)
    A, C = np.meshgrid(r, r)
    pts = A.reshape(-1, 1) * b1 + C.reshape(-1, 1) * b2
    mask = (np.abs(pts[:, 0]) <= view) & (np.abs(pts[:, 1]) <= view)
    return pts[mask]


def shortest_vector(basis, coeff_range=12):
    """
    Brute-force SVP in 2D: try every a*b1 + c*b2 with |a|,|c| <= coeff_range
    (except 0,0) and return (vector, length, (a, c)).
    Fine in 2D. In 500+ dimensions this search is hopeless - that is the point.
    """
    b1 = np.array(basis[0], dtype=float)
    b2 = np.array(basis[1], dtype=float)
    best = None
    for a in range(-coeff_range, coeff_range + 1):
        for c in range(-coeff_range, coeff_range + 1):
            if a == 0 and c == 0:
                continue
            v = a * b1 + c * b2
            n = float(np.hypot(v[0], v[1]))
            if best is None or n < best[1] - 1e-9:
                best = (v, n, (a, c))
    return best


def gauss_reduce_steps(basis, max_steps=50):
    """
    Lagrange-Gauss reduction (the 2D version of LLL).
    Returns a list of steps. Each step is a dict:
      {"b1": (x,y), "b2": (x,y), "note": "what happened"}
    The LAST step contains the reduced basis; its b1 is a shortest vector.
    """
    b1 = np.array(basis[0], dtype=float)
    b2 = np.array(basis[1], dtype=float)
    steps = [{"b1": tuple(b1), "b2": tuple(b2), "note": "Start"}]
    for _ in range(max_steps):
        if np.dot(b1, b1) > np.dot(b2, b2):
            b1, b2 = b2, b1
            steps.append({"b1": tuple(b1), "b2": tuple(b2),
                          "note": "Swap so that b1 is the shorter vector"})
        mu = round(float(np.dot(b1, b2) / np.dot(b1, b1)))
        if mu == 0:
            steps.append({"b1": tuple(b1), "b2": tuple(b2),
                          "note": "No more improvement: basis is reduced. b1 is a shortest vector."})
            break
        b2 = b2 - mu * b1
        steps.append({"b1": tuple(b1), "b2": tuple(b2),
                      "note": f"b2 <- b2 - ({mu}) * b1   (subtract the closest whole multiple of b1)"})
    return steps


def babai_round(basis, target):
    """
    Babai rounding: write target in basis coordinates, round each coordinate,
    and map back. Returns the lattice point (numpy array).
    Works well with a GOOD (short, near-perpendicular) basis,
    often gives the WRONG point with a BAD (long, skewed) basis.
    """
    B = np.array(basis, dtype=float).T          # columns are b1, b2
    coords = np.linalg.solve(B, np.array(target, dtype=float))
    return B @ np.round(coords)


def closest_point(basis, target, search=3):
    """True closest lattice point to target (2D): reduce the basis, round,
    then check every nearby combination."""
    red = gauss_reduce_steps(basis)[-1]
    B = np.array([red["b1"], red["b2"]], dtype=float).T
    t = np.array(target, dtype=float)
    c0 = np.round(np.linalg.solve(B, t))
    best, best_d = None, float("inf")
    for i in range(-search, search + 1):
        for j in range(-search, search + 1):
            p = B @ (c0 + np.array([i, j]))
            dd = float(np.hypot(*(p - t)))
            if dd < best_d - 1e-9:
                best, best_d = p, dd
    return best


def random_unimodular_scramble(basis, rng, n_ops=3, limit=30):
    """
    Make a 'bad' basis for the SAME lattice by repeatedly adding integer
    multiples of one vector to the other (these moves never change the lattice).
    Keeps every coordinate within +-limit so it still fits on screen.
    """
    b1 = np.array(basis[0], dtype=int)
    b2 = np.array(basis[1], dtype=int)
    for _ in range(200):
        c1, c2 = b1.copy(), b2.copy()
        for i in range(n_ops):
            k = int(rng.choice([1, 2, -1, -2]))
            if i % 2 == 0:
                c2 = c2 + k * c1
            else:
                c1 = c1 + k * c2
        if np.all(np.abs(c1) <= limit) and np.all(np.abs(c2) <= limit) and \
                (np.dot(c1, c1) + np.dot(c2, c2)) > (np.dot(b1, b1) + np.dot(b2, b2)):
            return (tuple(int(x) for x in c1), tuple(int(x) for x in c2))
    return (tuple(int(x) for x in b1), tuple(int(x) for x in b2))


def base_figure(view=12, height=520, title=None):
    """Empty square plotly figure with equal axis scaling."""
    fig = go.Figure()
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=40 if title else 10, b=10),
        title=title, showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0),
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(range=[-view, view], zeroline=True, zerolinecolor="rgba(255,255,255,.18)",
                     gridcolor="rgba(255,255,255,.05)")
    fig.update_yaxes(range=[-view, view], zeroline=True, zerolinecolor="rgba(255,255,255,.18)",
                     gridcolor="rgba(255,255,255,.05)", scaleanchor="x", scaleratio=1)
    return fig


def add_points(fig, pts, name="lattice points", color=COLOR_POINT, size=7, symbol="circle"):
    fig.add_trace(go.Scatter(x=pts[:, 0], y=pts[:, 1], mode="markers", name=name,
                             marker=dict(color=color, size=size, symbol=symbol)))
    return fig


def add_arrow(fig, start, end, color, name=None, width=3):
    """Draw an arrow from start to end (data coordinates)."""
    fig.add_annotation(x=end[0], y=end[1], ax=start[0], ay=start[1],
                       xref="x", yref="y", axref="x", ayref="y",
                       showarrow=True, arrowhead=3, arrowsize=1.2,
                       arrowwidth=width, arrowcolor=color, text="")
    if name:
        # invisible trace so the arrow appears in the legend
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name=name,
                                 line=dict(color=color, width=width)))
    return fig


def add_parallelogram(fig, basis, origin=(0, 0), color="rgba(47,128,255,0.14)"):
    """Shade the fundamental parallelogram spanned by b1, b2."""
    o = np.array(origin, dtype=float)
    b1 = np.array(basis[0], dtype=float)
    b2 = np.array(basis[1], dtype=float)
    corners = [o, o + b1, o + b1 + b2, o + b2, o]
    fig.add_trace(go.Scatter(x=[c[0] for c in corners], y=[c[1] for c in corners],
                             fill="toself", fillcolor=color, mode="lines",
                             line=dict(color="rgba(47,128,255,0.55)", width=1),
                             name=f"parallelogram (area = |det| = {abs(det2(basis)):g})"))
    return fig


def lattice_figure(basis, view=12, height=520, title=None, show_parallelogram=True):
    """One-call helper: points + basis arrows (+ parallelogram)."""
    fig = base_figure(view=view, height=height, title=title)
    if show_parallelogram and abs(det2(basis)) > 1e-9:
        add_parallelogram(fig, basis)
    add_points(fig, lattice_points(basis, view=view))
    add_arrow(fig, (0, 0), basis[0], COLOR_B1, name="b1")
    add_arrow(fig, (0, 0), basis[1], COLOR_B2, name="b2")
    return fig
