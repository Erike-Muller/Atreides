"""
pages/2_Lattices.py  --  OWNER: Person 2 (Lattices & the Shortest Vector Problem)
=================================================================================
What this page teaches:
  Part A  SVP GAME: click the lattice dot you think is closest to the origin.
          New random lattices, or type in your own basis b1, b2.
          "Reveal the shortest" and "Show a good basis" (Gauss reduction).
  Part B  Why SVP is hopeless in hundreds of dimensions (chart)
  Part C  Babai rounding: a good basis finds the closest point, a bad one fails
          (the "trapdoor" idea behind lattice cryptography)
  Part D  3D lattice you can rotate

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS FILE:
  * Only edit THIS file (and, if really needed, ADD functions to lattice_utils.py;
    never rename/remove existing ones - pages 3 and 4 import them).
  * Session-state keys used here all start with "lat_". Keep that prefix.
  * Clicking a dot works through st.plotly_chart(..., on_select="rerun",
    selection_mode="points"). The chart key changes (lat_chart_<round>) every
    time a new lattice starts - that is what clears the old click. Keep it.
  * The same click is reported again on every rerun, so a click is only counted
    when it differs from st.session_state["lat_last_sel"]. Keep that check.
  * Buttons change state ONLY inside on_click callbacks.
"""

import math
import os
import sys

import numpy as np
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # find lattice_utils.py
import lattice_utils as lu  # noqa: E402

st.set_page_config(page_title="2 · Lattices & SVP", page_icon="🔷", layout="wide")

# ----------------------------------------------------------------- colours (game)
INK = "#1b2238"        # dots + your pick
BLUE = "#2346d8"       # basis you were given
GOLD = "#f5c518"       # shortest (after reveal)
GREEN = "#17a34a"      # good basis
FILL = "rgba(35,70,216,0.10)"
MAX_ENTRY = 12         # limit for typed-in basis coordinates

# ----------------------------------------------------------------- state
st.session_state.setdefault("lat_basis", ((1, 4), (-2, -2)))
st.session_state.setdefault("lat_picks", [])        # list of (x, y) the player tried
st.session_state.setdefault("lat_current", None)    # last picked point
st.session_state.setdefault("lat_revealed", False)
st.session_state.setdefault("lat_show_good", False)
st.session_state.setdefault("lat_round", 0)
st.session_state.setdefault("lat_last_sel", None)
st.session_state.setdefault("lat_msg", None)


def reset_game():
    s = st.session_state
    s["lat_picks"], s["lat_current"] = [], None
    s["lat_revealed"], s["lat_show_good"] = False, False
    s["lat_last_sel"], s["lat_msg"] = None, None
    s["lat_round"] += 1            # new chart key -> old click forgotten


def random_bad_basis(rng):
    """Random small good basis, then scrambled into a longer, skewed one."""
    for _ in range(500):
        g = (tuple(int(v) for v in rng.integers(-3, 4, size=2)),
             tuple(int(v) for v in rng.integers(-3, 4, size=2)))
        d = abs(lu.det2(g))
        if not 3 <= d <= 9:
            continue
        red = lu.gauss_reduce_steps(g)[-1]
        if math.hypot(*red["b1"]) < 1.9:          # avoid trivially tiny shortest vectors
            continue
        bad = lu.random_unimodular_scramble(g, rng, n_ops=2, limit=7)
        if min(math.hypot(*bad[0]), math.hypot(*bad[1])) > math.hypot(*red["b1"]) + 0.5:
            return bad
    return ((1, 4), (-2, -2))


def cb_new_lattice():
    st.session_state["lat_basis"] = random_bad_basis(np.random.default_rng())
    reset_game()


def cb_reveal():
    st.session_state["lat_revealed"] = True


def cb_good_basis():
    st.session_state["lat_show_good"] = not st.session_state["lat_show_good"]


def cb_use_typed():
    s = st.session_state
    b = ((int(s["lat_in_b1x"]), int(s["lat_in_b1y"])), (int(s["lat_in_b2x"]), int(s["lat_in_b2y"])))
    if lu.det2(b) == 0:
        s["lat_msg"] = ("error", "b₁ and b₂ point along the same line (determinant = 0), so they don't "
                                 "make a 2D lattice. Try different numbers.")
        return
    s["lat_basis"] = b
    reset_game()
    s["lat_msg"] = ("success", f"Now playing with your basis b₁ = {b[0]}, b₂ = {b[1]}.")


def shortest_info(basis):
    """Shortest length and ALL lattice vectors of that length (e.g. v and -v)."""
    red = lu.gauss_reduce_steps(basis)[-1]
    r1, r2 = np.array(red["b1"], float), np.array(red["b2"], float)
    best = math.hypot(*r1)
    vecs = []
    for a in range(-3, 4):
        for c in range(-3, 4):
            v = a * r1 + c * r2
            n = math.hypot(*v)
            if n > 1e-9 and abs(n - best) < 1e-9:
                vecs.append((int(round(v[0])), int(round(v[1]))))
    return best, sorted(set(vecs)), (red["b1"], red["b2"])


def is_lattice_point(basis, p):
    B = np.array(basis, float).T
    coeffs = np.linalg.solve(B, np.array(p, float))
    return np.allclose(coeffs, np.round(coeffs), atol=1e-6), np.round(coeffs).astype(int)


def stat(label, value, sub=None):
    sub_html = f"<div style='color:#4b5563;font-size:0.95rem'>{sub}</div>" if sub else ""
    st.markdown(
        f"<div style='color:#6b7280;font-size:0.9rem;margin-top:0.4rem'>{label}</div>"
        f"<div style='font-size:1.7rem;font-weight:700;color:{INK};line-height:1.2'>{value}</div>{sub_html}",
        unsafe_allow_html=True)


# ----------------------------------------------------------------- page intro
st.title("Lattices and the Shortest Vector Problem (SVP)")
st.markdown(
    "A **lattice** is every point you can reach by adding **whole-number** multiples of two "
    "**basis vectors** b₁ and b₂, like a never-ending, slanted grid. The **Shortest Vector "
    "Problem** asks: which dot (other than the origin) is closest to the origin? Lattice-based "
    "cryptography such as Kyber / ML-KEM relies on questions like this being easy in 2 dimensions "
    "but **hopeless in hundreds**. Try it yourself."
)

basis = st.session_state["lat_basis"]
best_len, best_vecs, good_basis = shortest_info(basis)
b_lens = [math.hypot(*basis[0]), math.hypot(*basis[1])]

# ----------------------------------------------------------------- the game
head_l, head_r = st.columns([1, 1])
head_l.subheader("The lattice")
head_r.markdown(
    f"<div style='text-align:right;color:#6b7280;padding-top:0.9rem'>Basis b₁ = {basis[0]}, "
    f"b₂ = {basis[1]}</div>", unsafe_allow_html=True)

left, right = st.columns([3, 2], gap="large")

with left:
    view = max(6, min(15, int(math.ceil(max(b_lens))) + 2))
    fig = go.Figure()
    # parallelogram of the given basis
    o, b1, b2 = np.zeros(2), np.array(basis[0], float), np.array(basis[1], float)
    corners = [o, b1, b1 + b2, b2, o]
    fig.add_trace(go.Scatter(x=[c[0] for c in corners], y=[c[1] for c in corners], fill="toself",
                             fillcolor=FILL, mode="lines", line=dict(width=0), hoverinfo="skip",
                             showlegend=False))
    # lattice dots (clickable) - origin drawn separately
    pts = lu.lattice_points(basis, view=view)
    pts = pts[~np.all(np.isclose(pts, 0), axis=1)]
    fig.add_trace(go.Scatter(
        x=pts[:, 0], y=pts[:, 1], mode="markers", name="lattice dots",
        marker=dict(color=INK, size=11), showlegend=False,
        hovertemplate="(%{x:.0f}, %{y:.0f})<extra>click to pick</extra>",
        selected=dict(marker=dict(color=INK, size=14)),
        unselected=dict(marker=dict(opacity=1))))
    # origin
    fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers", hoverinfo="skip", showlegend=False,
                             marker=dict(color="white", size=13, line=dict(color=INK, width=2.5))))
    # given basis arrows + labels
    for vec, lab in ((basis[0], "b₁"), (basis[1], "b₂")):
        lu.add_arrow(fig, (0, 0), vec, BLUE, width=3)
        n = math.hypot(*vec) or 1.0
        fig.add_annotation(x=vec[0], y=vec[1], text=f"<i>{lab}</i>", showarrow=False,
                           xshift=16 * vec[0] / n, yshift=16 * vec[1] / n,
                           font=dict(color=BLUE, size=16))
    # good basis (toggle)
    if st.session_state["lat_show_good"]:
        for vec in good_basis:
            lu.add_arrow(fig, (0, 0), vec, GREEN, width=3)
    # shortest (after reveal)
    if st.session_state["lat_revealed"]:
        for v in best_vecs:
            lu.add_arrow(fig, (0, 0), v, GOLD, width=6)
    # your pick
    cur = st.session_state["lat_current"]
    if cur is not None:
        lu.add_arrow(fig, (0, 0), cur, INK, width=3)
    # legend entries (dummy traces)
    for nm, colr in (("Basis you were given", BLUE), ("Your pick", INK), ("Shortest (after reveal)", GOLD)) + \
            ((("Good basis", GREEN),) if st.session_state["lat_show_good"] else ()):
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name=nm,
                                 line=dict(color=colr, width=5)))
    fig.update_layout(
        height=560, margin=dict(l=0, r=0, t=0, b=0), plot_bgcolor="white",
        clickmode="event+select", dragmode=False, hovermode="closest",
        legend=dict(orientation="h", yanchor="top", y=-0.02, x=0, font=dict(size=13)))
    fig.update_xaxes(range=[-view - 0.5, view + 0.5], dtick=1, showticklabels=False, showgrid=True,
                     gridcolor="#eef0f3", zeroline=True, zerolinecolor="#d9dce1", fixedrange=True)
    fig.update_yaxes(range=[-view - 0.5, view + 0.5], dtick=1, showticklabels=False, showgrid=True,
                     gridcolor="#eef0f3", zeroline=True, zerolinecolor="#d9dce1", fixedrange=True,
                     scaleanchor="x", scaleratio=1)
    event = st.plotly_chart(fig, on_select="rerun", selection_mode="points",
                            key=f"lat_chart_{st.session_state['lat_round']}",
                            config={"displayModeBar": False})

# ---- handle a click (only when it is a NEW click)
try:
    sel_pts = event.selection.points if event and event.selection else []
except AttributeError:
    sel_pts = []
if sel_pts:
    p = sel_pts[0]
    clicked = (int(round(p["x"])), int(round(p["y"])))
    if clicked != st.session_state["lat_last_sel"]:
        st.session_state["lat_last_sel"] = clicked
        ok, _ = is_lattice_point(basis, clicked)
        if ok and clicked != (0, 0):
            st.session_state["lat_current"] = clicked
            if clicked not in st.session_state["lat_picks"]:
                st.session_state["lat_picks"].append(clicked)
            st.rerun()   # redraw so the pick arrow appears immediately

# ---- right panel
with right:
    picks = st.session_state["lat_picks"]
    cur = st.session_state["lat_current"]
    if cur is None:
        stat("Your pick", "None yet", "Click a dot")
        stat("Length", "–")
    else:
        stat("Your pick", f"({cur[0]}, {cur[1]})", "")
        stat("Length", f"{math.hypot(*cur):.2f}")
    if picks:
        best_pick = min(picks, key=lambda q: math.hypot(*q))
        stat("Your shortest so far", f"{math.hypot(*best_pick):.2f}",
             f"{len(picks)} dot{'s' if len(picks) != 1 else ''} tried")
    else:
        stat("Your shortest so far", "–", "0 dots tried")

    # hint box
    if st.session_state["lat_revealed"]:
        hint = (f"The shortest length is <b>{best_len:.2f}</b>, at {', '.join(map(str, best_vecs))}. "
                f"A computer finds it in 2D by checking every small combination a·b₁ + c·b₂. "
                f"In 500+ dimensions there are far too many to check.")
    elif not picks:
        hint = ("Both basis arrows are long. Is there anything shorter hiding in there?"
                if min(b_lens) > best_len + 1e-9 else
                "Click the dot you think is closest to the origin (the white circle).")
    elif math.hypot(*min(picks, key=lambda q: math.hypot(*q))) <= best_len + 1e-9:
        hint = " <b>You found a shortest vector!</b> Press <i>Show a good basis</i> to see why it was hiding."
    elif math.hypot(*cur) < min(b_lens) - 1e-9:
        hint = "Shorter than both basis arrows! Can you go even shorter?"
    else:
        hint = "Not shorter than the basis arrows. Look at the dots closest to the white circle."
    st.markdown(f"<div style='background:#f3f4f6;border-radius:10px;padding:0.9rem 1rem;"
                f"margin:0.8rem 0;color:#374151;font-size:1.02rem'>{hint}</div>",
                unsafe_allow_html=True)

    st.button("Reveal the shortest", type="primary", on_click=cb_reveal, key="lat_btn_reveal",
              width="stretch")
    st.button("Hide the good basis" if st.session_state["lat_show_good"] else "Show a good basis",
              on_click=cb_good_basis, key="lat_btn_good", width="stretch")
        # "New lattice" and "Own basis" side by side.
    # st.popover = a button that opens a small floating box (like a right-click menu).
    col_new, col_own = st.columns(2)
    col_new.button("New lattice", on_click=cb_new_lattice, key="lat_btn_new", width="stretch")
    with col_own.popover("Enter Own basis", width="stretch"):
        st.caption(f"Whole numbers from −{MAX_ENTRY} to {MAX_ENTRY}. Long, nearly parallel vectors make it harder.")
        with st.form("lat_form", border=False):
            c1, c2 = st.columns(2)
            c1.number_input("b₁ x", -MAX_ENTRY, MAX_ENTRY, int(basis[0][0]), step=1, key="lat_in_b1x")
            c2.number_input("b₁ y", -MAX_ENTRY, MAX_ENTRY, int(basis[0][1]), step=1, key="lat_in_b1y")
            c1.number_input("b₂ x", -MAX_ENTRY, MAX_ENTRY, int(basis[1][0]), step=1, key="lat_in_b2x")
            c2.number_input("b₂ y", -MAX_ENTRY, MAX_ENTRY, int(basis[1][1]), step=1, key="lat_in_b2y")
            st.form_submit_button("Use this basis", on_click=cb_use_typed, type="primary", width="stretch")
    msg = st.session_state["lat_msg"]
    if msg:
        (st.error if msg[0] == "error" else st.success)(msg[1])

# ---- good basis explanation (when shown)
if st.session_state["lat_show_good"]:
    gb1 = tuple(int(round(v)) for v in good_basis[0])
    gb2 = tuple(int(round(v)) for v in good_basis[1])
    st.info(f"**Good basis (green): b₁ = {gb1}, b₂ = {gb2}.** It draws exactly the same dots, and the "
            f"shaded area per dot stays |det| = {abs(lu.det2(basis))}. The arrows are short and nearly "
            f"perpendicular, and the shorter one *is* a shortest vector. The basis you were given hid it "
            f"behind long, skewed arrows. That's what a **bad basis** does.")
    with st.expander("🔍 How the good basis was found: Gauss reduction, step by step"):
        for i, s in enumerate(lu.gauss_reduce_steps(basis)):
            st.write(f"**{i}.** b₁ = {tuple(int(round(x)) for x in s['b1'])}, "
                     f"b₂ = {tuple(int(round(x)) for x in s['b2'])}: {s['note']}")
        st.caption("In 2D this always finds a shortest vector. Its big brother LLL works in n dimensions, "
                   "but in high dimensions it only finds *approximately* short vectors.")

# ----------------------------------------------------------------- Part B
st.header("Why this is hopeless in hundreds of dimensions")
st.markdown(
    "In 2D you can spot the answer by eye, and a computer can try every combination "
    "a·b₁ + c·b₂ with small a, c (25 × 25 = 625 tries). In **n dimensions** that search needs about "
    "25ⁿ tries, and the best known algorithms, on classical *or* quantum computers, still take "
    "time exponential in n. Kyber works in dimensions around **512 to 1024**."
)
dims = np.array([2, 10, 50, 100, 250, 512, 768, 1024])
fig_s = go.Figure(go.Bar(x=[str(x) for x in dims], y=dims * np.log10(25), marker_color="#2e86ab"))
fig_s.update_xaxes(type="category")
fig_s.update_layout(height=280, xaxis_title="dimension n",
                    yaxis_title="digits in 25ⁿ (brute-force tries)",
                    margin=dict(l=10, r=10, t=10, b=10))
st.plotly_chart(fig_s)

# ----------------------------------------------------------------- Part C: Babai
st.header("Good basis = secret key, bad basis = public key")
st.markdown(
    "**Closest Vector Problem (CVP):** given a target point, find the nearest lattice point. "
    "A quick trick (**Babai rounding**) writes the target in basis coordinates and rounds. "
    "With a **good basis** it usually lands on the right point. With a **bad basis** it often "
    "lands far away. Real lattice schemes give everyone a bad description of the lattice and "
    "keep the good one secret. (This uses the same lattice as the game above.)"
)
VIEW = 12
tc1, tc2 = st.columns(2)
tx = tc1.slider("target x", -8.0, 8.0, 2.3, 0.1, key="lat_tx")
ty = tc2.slider("target y", -8.0, 8.0, 3.6, 0.1, key="lat_ty")
target = (tx, ty)
gb = (good_basis[0], good_basis[1])
bad_basis = lu.random_unimodular_scramble(gb, np.random.default_rng(7), n_ops=4, limit=VIEW - 1)
true_pt = lu.closest_point(basis, target)
cg, cb = st.columns(2)
for col, b_used, label in [(cg, gb, "Good (reduced) basis"), (cb, bad_basis, "Bad (scrambled) basis")]:
    p = lu.babai_round(b_used, target)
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
    col.plotly_chart(f, key=f"lat_babai_{label}")
    dist = np.hypot(p[0] - tx, p[1] - ty)
    if ok:
        col.success(f"Found the true closest point {tuple(int(v) for v in p)} (distance {dist:.2f}).")
    else:
        col.error(f"Got {tuple(int(v) for v in p)} at distance {dist:.2f}. The true closest point is "
                  f"{tuple(int(v) for v in true_pt)}.")
st.caption("Move the target around: the good basis is almost always right, the bad basis is often wrong.")

# ----------------------------------------------------------------- Part D: 3D
st.header("Bonus: a 3D lattice (drag to rotate)")
st.markdown("Same idea in 3D. Real schemes use **hundreds** of dimensions, which nobody can picture, "
            "and that's exactly why these problems are hard.")
B3 = np.array([[3, 1, 0], [1, 3, 1], [0, 1, 3]])
r = np.arange(-3, 4)
A, C, E = np.meshgrid(r, r, r)
coeffs = np.stack([A.ravel(), C.ravel(), E.ravel()], axis=1)
P = coeffs @ B3
fig3 = go.Figure(go.Scatter3d(x=P[:, 0], y=P[:, 1], z=P[:, 2], mode="markers",
                              marker=dict(size=3, color=P[:, 2], colorscale="Viridis"),
                              name="lattice points"))
for vec, colr, nm in zip(B3, [lu.COLOR_B1, lu.COLOR_B2, lu.COLOR_HIGHLIGHT], ["b1", "b2", "b3"]):
    fig3.add_trace(go.Scatter3d(x=[0, vec[0]], y=[0, vec[1]], z=[0, vec[2]], mode="lines",
                                line=dict(color=colr, width=8), name=nm))
fig3.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0))
st.plotly_chart(fig3, key="lat_3d")
