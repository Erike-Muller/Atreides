"""
pages/2_Lattices.py  --  OWNER: Person 2 (Lattices & the Shortest Vector Problem)
=================================================================================
What this page teaches:
  Part A  A lattice = all whole-number combinations of two basis vectors
  Part B  The same lattice has GOOD and BAD bases (scramble / reduce)
  Part C  SVP: find the shortest non-zero lattice vector
  Part D  Babai rounding: a good basis finds the closest point, a bad one fails
          (this is the "trapdoor" idea behind lattice cryptography)
  Part E  3D lattice you can rotate

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS FILE:
  * Only edit THIS file (and, if really needed, ADD functions to lattice_utils.py;
    never rename/remove existing ones - pages 3 and 4 import them).
  * Session-state keys used here all start with "lat_". Keep that prefix.
  * Widgets whose value is changed by buttons are updated ONLY inside on_click
    callbacks. Setting st.session_state["lat_b1x"] after the slider is drawn
    raises a StreamlitAPIException - do not "simplify" the callbacks away.
"""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # find lattice_utils.py
import lattice_utils as lu  # noqa: E402

st.set_page_config(page_title="2 · Lattices & SVP", page_icon="🔷", layout="wide", initial_sidebar_state="collapsed")

import os, sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import ui  # noqa: E402
ui.apply_theme("lattices")
ui.cinema("lattices", height=1170)

VIEW = 12
SLIDER_MAX = 30
GOOD_DEFAULT = ((4, 1), (1, 3))

# ---------------------------------------------------------------- state
for key, val in {"lat_b1x": GOOD_DEFAULT[0][0], "lat_b1y": GOOD_DEFAULT[0][1],
                 "lat_b2x": GOOD_DEFAULT[1][0], "lat_b2y": GOOD_DEFAULT[1][1]}.items():
    st.session_state.setdefault(key, val)
st.session_state.setdefault("lat_steps", None)


def current_basis():
    s = st.session_state
    return ((s["lat_b1x"], s["lat_b1y"]), (s["lat_b2x"], s["lat_b2y"]))


def set_basis(b):
    s = st.session_state
    s["lat_b1x"], s["lat_b1y"] = int(round(b[0][0])), int(round(b[0][1]))
    s["lat_b2x"], s["lat_b2y"] = int(round(b[1][0])), int(round(b[1][1]))


def cb_scramble():
    rng = np.random.default_rng()
    set_basis(lu.random_unimodular_scramble(current_basis(), rng, n_ops=3, limit=SLIDER_MAX))
    st.session_state["lat_steps"] = None


def cb_reduce():
    steps = lu.gauss_reduce_steps(current_basis())
    st.session_state["lat_steps"] = steps
    set_basis((steps[-1]["b1"], steps[-1]["b2"]))


def cb_reset():
    set_basis(GOOD_DEFAULT)
    st.session_state["lat_steps"] = None


# ---------------------------------------------------------------- page
ui.section("Go deeper", "Lattices and the Shortest Vector Problem (SVP)")
st.markdown(
    "A **lattice** is every point you can reach by adding **whole-number** multiples of two "
    "**basis vectors** b₁ and b₂, like a never-ending, slanted grid. Lattice-based "
    "cryptography (such as Kyber / ML-KEM) is secure because some questions about lattices "
    "are easy in 2 dimensions but **hopeless in hundreds of dimensions**."
)

left, right = st.columns([1, 2])
with left:
    st.subheader("Basis vectors")
    st.slider("b₁ x", -SLIDER_MAX, SLIDER_MAX, key="lat_b1x")
    st.slider("b₁ y", -SLIDER_MAX, SLIDER_MAX, key="lat_b1y")
    st.slider("b₂ x", -SLIDER_MAX, SLIDER_MAX, key="lat_b2x")
    st.slider("b₂ y", -SLIDER_MAX, SLIDER_MAX, key="lat_b2y")
    st.button("Scramble (same lattice, bad basis)", on_click=cb_scramble, key="lat_btn_scramble")
    st.button("Reduce (Gauss reduction)", on_click=cb_reduce, key="lat_btn_reduce")
    st.button("Reset to the starting basis", on_click=cb_reset, key="lat_btn_reset")
    show_svp = st.checkbox("Show shortest vector", value=True, key="lat_show_svp")

basis = current_basis()
d = lu.det2(basis)

with right:
    if d == 0:
        st.error("b₁ and b₂ point along the same line (determinant = 0), so they don't form "
                 "a 2D lattice. Move a slider.")
    else:
        view = max(VIEW, int(max(abs(c) for v in basis for c in v)) + 2)
        fig = lu.lattice_figure(basis, view=view, height=560)
        if show_svp:
            v, length, (ca, cc) = lu.shortest_vector(basis)
            lu.add_arrow(fig, (0, 0), v, lu.COLOR_HIGHLIGHT,
                         name=f"shortest vector, length {length:.2f}", width=5)
        st.plotly_chart(fig)

if d != 0:
    n1, n2 = np.hypot(*basis[0]), np.hypot(*basis[1])
    m1, m2, m3 = st.columns(3)
    m1.metric("|b₁|", f"{n1:.2f}")
    m2.metric("|b₂|", f"{n2:.2f}")
    m3.metric("Area |det| (never changes for the same lattice)", f"{abs(d)}")

st.markdown(
    "**Try this:** press **Scramble** a few times. The grey points don't move (it's the "
    "*same lattice*) but the arrows become long and nearly parallel: a **bad basis**. The "
    "area stays the same. Now press **Reduce** to get a short, nearly perpendicular "
    "**good basis** back."
)

# ---- Reduction steps -----------------------------------------------------
if st.session_state["lat_steps"]:
    with st.expander("Gauss reduction, step by step", expanded=True):
        for i, s in enumerate(st.session_state["lat_steps"]):
            b1s = tuple(int(round(x)) for x in s["b1"])
            b2s = tuple(int(round(x)) for x in s["b2"])
            st.write(f"**{i}.** b₁ = {b1s}, b₂ = {b2s}: {s['note']}")
        st.caption("In 2D this always finds a shortest vector. Its big brother LLL works in n "
                   "dimensions, but in high dimensions it only finds *approximately* short vectors.")

# ---- SVP explanation -----------------------------------------------------
ui.step("A", "The Shortest Vector Problem")
st.markdown(
    "**SVP:** find the shortest non-zero point of the lattice. In 2D we just try every "
    "combination a·b₁ + c·b₂ with small a, c (25 × 25 = 625 tries). In **n dimensions**, the "
    "same search needs about 25ⁿ tries, and the best known algorithms, on classical *or* "
    "quantum computers, still take time exponential in n. Kyber works in dimensions around "
    "**512 to 1024**."
)
dims = np.array([2, 10, 50, 100, 250, 512, 768, 1024])
fig_s = go.Figure(go.Bar(x=[str(x) for x in dims], y=dims * np.log10(25), marker_color="#2F80FF"))
fig_s.update_xaxes(type="category")
fig_s.update_layout(height=280, xaxis_title="dimension n",
                    yaxis_title="digits in 25ⁿ (brute-force tries)",
                    margin=dict(l=10, r=10, t=10, b=10))
st.plotly_chart(fig_s)

# ---- Babai -----------------------------------------------------------------
ui.step("B", "Good basis = secret key, bad basis = public key")
st.markdown(
    "**Closest Vector Problem (CVP):** given a target point, find the nearest lattice point. "
    "A quick trick (**Babai rounding**) writes the target in basis coordinates and rounds. "
    "With a **good basis** it usually lands on the right point. With a **bad basis** it often "
    "lands far away. Real lattice schemes give everyone a bad description of the lattice and "
    "keep the good one secret."
)
if d != 0:
    tc1, tc2 = st.columns(2)
    tx = tc1.slider("target x", -8.0, 8.0, 2.3, 0.1, key="lat_tx")
    ty = tc2.slider("target y", -8.0, 8.0, 3.6, 0.1, key="lat_ty")
    target = (tx, ty)
    good = lu.gauss_reduce_steps(basis)[-1]
    good_basis = (good["b1"], good["b2"])
    bad_basis = lu.random_unimodular_scramble(good_basis, np.random.default_rng(7),
                                              n_ops=4, limit=VIEW - 1)
    true_pt = lu.closest_point(basis, target)
    p_good = lu.babai_round(good_basis, target)
    p_bad = lu.babai_round(bad_basis, target)

    cg, cb = st.columns(2)
    for col, b_used, p, label in [(cg, good_basis, p_good, "Good (reduced) basis"),
                                  (cb, bad_basis, p_bad, "Bad (scrambled) basis")]:
        col.subheader(label)
        f = lu.base_figure(view=VIEW, height=430)
        lu.add_points(f, lu.lattice_points(basis, view=VIEW))
        lu.add_arrow(f, (0, 0), b_used[0], lu.COLOR_B1, name="b1")
        lu.add_arrow(f, (0, 0), b_used[1], lu.COLOR_B2, name="b2")
        ok = np.allclose(p, true_pt)
        f.add_trace(go.Scatter(x=[tx], y=[ty], mode="markers", name="target",
                               marker=dict(color=lu.COLOR_TARGET, size=14, symbol="x")))
        f.add_trace(go.Scatter(x=[p[0]], y=[p[1]], mode="markers",
                               name="Babai answer" + (" ✓" if ok else " ✗"),
                               marker=dict(color=lu.COLOR_HIGHLIGHT if ok else lu.COLOR_WRONG,
                                           size=16, symbol="circle-open", line=dict(width=4))))
        col.plotly_chart(f)
        dist = np.hypot(p[0] - tx, p[1] - ty)
        if ok:
            col.success(f"Found the true closest point {tuple(int(v) for v in p)} (distance {dist:.2f}).")
        else:
            col.error(f"Got {tuple(int(v) for v in p)} at distance {dist:.2f}. The true closest "
                      f"point is {tuple(int(v) for v in true_pt)}.")
    st.caption("Move the target around: the good basis is almost always right, the bad basis is often wrong.")

# ---- 3D ----------------------------------------------------------------------
ui.step("C", "Bonus: a 3D lattice (drag to rotate)")
st.markdown("Same idea in 3D. Real schemes use **hundreds** of dimensions, which nobody can picture, "
            "and that's exactly why these problems are hard.")
B3 = np.array([[3, 1, 0], [1, 3, 1], [0, 1, 3]])
r = np.arange(-3, 4)
A, C, E = np.meshgrid(r, r, r)
coeffs = np.stack([A.ravel(), C.ravel(), E.ravel()], axis=1)
P = coeffs @ B3
fig3 = go.Figure(go.Scatter3d(x=P[:, 0], y=P[:, 1], z=P[:, 2], mode="markers",
                              marker=dict(size=3, color=P[:, 2], colorscale=[[0,"#1B3A8A"],[0.5,"#2F80FF"],[1,"#FFB340"]]),
                              name="lattice points"))
for vec, colr, nm in zip(B3, [lu.COLOR_B1, lu.COLOR_B2, lu.COLOR_HIGHLIGHT], ["b1", "b2", "b3"]):
    fig3.add_trace(go.Scatter3d(x=[0, vec[0]], y=[0, vec[1]], z=[0, vec[2]], mode="lines",
                                line=dict(color=colr, width=8), name=nm))
fig3.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0))
st.plotly_chart(fig3)

ui.footer("lattices")
