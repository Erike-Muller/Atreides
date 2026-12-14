"""
pages/3_LWE_Noise.py  --  OWNER: Person 3 (Learning With Errors & noise)
========================================================================
What this page teaches:
  Part A  Without noise, b = A·s (mod q) is solved instantly (Gaussian elimination)
  Part B  Add small noise e: b = A·s + e  ->  elimination returns garbage
  Part C  Geometric view: b is a point NEAR a lattice point; noise blurs which one
  Part D  Scaling: why this is hopeless in Kyber's dimensions (even for quantum)
  Part E  Toy encryption of one bit, and why noise must be balanced

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS FILE:
  * Only edit THIS file. lattice_utils.py belongs to Person 2: import from it,
    never edit it (ask Person 2 if a new helper is needed).
  * Session-state keys used here all start with "lwe_". Keep that prefix.
  * q = 97 must stay PRIME, otherwise division mod q (modular inverse) breaks.
  * Honest wording only: "no KNOWN efficient quantum algorithm", never "impossible"
    or "proven quantum-proof".
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # find lattice_utils.py
import lattice_utils as lu  # noqa: E402

st.set_page_config(page_title="3 · LWE & noise", page_icon="🌫️", layout="wide", initial_sidebar_state="collapsed")

import os, sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import ui  # noqa: E402
ui.apply_theme("lwe")
ui.cinema("lwe", height=1110)

Q = 97          # modulus (prime!)
N_SECRET = 4    # length of secret s
M_EQ = 8        # number of equations


# ------------------------------------------------------------- math helpers
def solve_mod(A, b, q):
    """Solve A x = b (mod q) for square A by Gaussian elimination. Returns x or None."""
    A = [list(map(int, row)) for row in A]
    b = [int(v) for v in b]
    n = len(A)
    M = [A[i] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] % q != 0), None)
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, q)
        M[col] = [(v * inv) % q for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] % q:
                f = M[r][col]
                M[r] = [(vr - f * vc) % q for vr, vc in zip(M[r], M[col])]
    return np.array([M[i][n] for i in range(n)])


def centered(x, q):
    """Map x mod q into the range -q/2 .. q/2 (so 'small' looks small)."""
    x = np.asarray(x) % q
    return np.where(x > q // 2, x - q, x)


def make_problem(seed):
    """Random A (with invertible top 4x4 block) and secret s."""
    rng = np.random.default_rng(seed)
    while True:
        A = rng.integers(0, Q, size=(M_EQ, N_SECRET))
        if solve_mod(A[:N_SECRET], np.zeros(N_SECRET), Q) is not None:
            break
    s = rng.integers(0, Q, size=N_SECRET)
    signs = np.random.default_rng(seed + 1).uniform(-1, 1, size=M_EQ)
    return A, s, signs


# ------------------------------------------------------------- page
ui.section("Go deeper", "Learning With Errors: how a little noise makes a lock")
st.markdown(
    "Kyber / ML-KEM, the new NIST standard (FIPS 203), is built on **Learning With Errors "
    "(LWE)**. The idea: take a system of linear equations, which is easy to solve, and add "
    "**a tiny bit of random noise** to every answer. That small change turns it into a "
    "lattice problem that nobody knows how to solve efficiently, **not even with a quantum "
    "computer**."
)

st.session_state.setdefault("lwe_seed", 42)
if st.button("New random problem", key="lwe_new"):
    st.session_state["lwe_seed"] = int(np.random.randint(0, 1_000_000))

noise = st.slider("Noise size (each error is a whole number between −noise and +noise)",
                  0, 6, 0, key="lwe_noise")

A, s, signs = make_problem(st.session_state["lwe_seed"])
# every error is non-zero when noise > 0 (so the demo never "accidentally" works)
e = (np.where(signs >= 0, 1, -1) * np.maximum(1, np.rint(np.abs(signs) * noise))).astype(int) \
    if noise > 0 else np.zeros(M_EQ, dtype=int)
b = (A @ s + e) % Q

# ---- Part A/B ------------------------------------------------------------------
ui.step("A", "The equations (everything is mod 97)")
st.markdown("Public: the numbers **A** and **b**. Secret: **s = (s₁, s₂, s₃, s₄)**. "
            "Each row says: a₁·s₁ + a₂·s₂ + a₃·s₃ + a₄·s₄ + (noise) ≡ b (mod 97).")
df = pd.DataFrame(A, columns=["a₁", "a₂", "a₃", "a₄"])
df["b"] = b
df.index = [f"eq {i + 1}" for i in range(M_EQ)]
st.dataframe(df)

st.subheader("Attack: Gaussian elimination")
st.markdown("Solve equations 1–4 exactly (like in school, but mod 97), then **check** the "
            "answer against equations 5–8.")
if st.button("Solve it", key="lwe_solve"):
    s_hat = solve_mod(A[:N_SECRET], b[:N_SECRET], Q)
    st.write(f"Recovered secret guess: **s = {tuple(int(v) for v in s_hat)}**")
    rows = []
    for i in range(N_SECRET, M_EQ):
        lhs = int(A[i] @ s_hat % Q)
        rows.append({"equation": f"eq {i + 1}", "A·s_guess mod 97": lhs, "b": int(b[i]),
                     "match?": "✅" if lhs == b[i] else "❌"})
    st.table(pd.DataFrame(rows))
    if np.array_equal(s_hat, s):
        st.success("With zero noise the attacker recovers the secret instantly. No security at all.")
    else:
        st.error("With noise the elimination gives **garbage**. It mixes the small errors together "
                 "and multiplies them, so the 'answer' fits none of the other equations. "
                 "The noise doesn't just hide s a little, it destroys the shortcut.")
    with st.expander("Reveal the real secret"):
        st.write(f"s = {tuple(int(v) for v in s)},  noise e = {tuple(int(v) for v in e)}")

# ---- Part C --------------------------------------------------------------------
ui.step("B", "Why it's a lattice problem")
st.markdown(
    "Make it tiny: one secret number s and two equations, mod 17. All possible "
    "noise-free answers (a₁·s, a₂·s) form a **lattice** (grey dots). The public value b is that "
    "lattice point **plus noise**. Recovering s means finding the **closest lattice point** "
    "to b (the CVP from the lattice page). With small noise that's easy. With bigger noise "
    "the cloud of possible b's reaches other lattice points and the answer becomes ambiguous. "
    "In hundreds of dimensions, even modest noise makes it hopeless."
)
q2, a2 = 17, 5
basis2 = ((1, a2), (0, q2))          # lattice {(s, 5s mod 17) + 17·z}
cc1, cc2 = st.columns(2)
s2 = cc1.slider("secret s", 0, q2 - 1, 3, key="lwe_s2")
noise2 = cc2.slider("noise radius", 0.0, 6.0, 1.0, 0.5, key="lwe_noise2")
true_pt = np.array([s2, (a2 * s2) % q2], dtype=float)
rng2 = np.random.default_rng(s2 * 31 + int(noise2 * 10))
ang = rng2.uniform(0, 2 * np.pi)
e2 = np.rint(noise2 * rng2.uniform(0.6, 1.0) * np.array([np.cos(ang), np.sin(ang)]))
b2 = true_pt + e2
guess = lu.closest_point(basis2, b2)
view2 = 22
fig = lu.base_figure(view=view2, height=560)
fig.update_xaxes(range=[-3, view2])
fig.update_yaxes(range=[-3, view2])
pts = lu.lattice_points(basis2, view=view2 + 5)
lu.add_points(fig, pts)
theta = np.linspace(0, 2 * np.pi, 80)
fig.add_trace(go.Scatter(x=true_pt[0] + noise2 * np.cos(theta), y=true_pt[1] + noise2 * np.sin(theta),
                         fill="toself", fillcolor="rgba(90,200,250,0.10)", mode="lines",
                         line=dict(color="rgba(90,200,250,0.6)"), name="where noise can push b"))
fig.add_trace(go.Scatter(x=[true_pt[0]], y=[true_pt[1]], mode="markers", name="secret point A·s",
                         marker=dict(color=lu.COLOR_HIGHLIGHT, size=13)))
fig.add_trace(go.Scatter(x=[b2[0]], y=[b2[1]], mode="markers", name="public b = A·s + e",
                         marker=dict(color=lu.COLOR_TARGET, size=14, symbol="x")))
ok = np.allclose(guess, true_pt)
fig.add_trace(go.Scatter(x=[guess[0]], y=[guess[1]], mode="markers",
                         name="attacker's closest-point guess" + (" ✓" if ok else " ✗"),
                         marker=dict(color=lu.COLOR_HIGHLIGHT if ok else lu.COLOR_WRONG, size=20,
                                     symbol="circle-open", line=dict(width=4))))
st.plotly_chart(fig)
sv = lu.shortest_vector(basis2)[1]
st.caption(f"The closest two lattice points here are {sv:.2f} apart. Once the noise radius "
           f"approaches half of that ({sv / 2:.2f}), the closest point to b may no longer be the secret one.")
if ok:
    st.success("The closest lattice point to b is the secret point, so the attacker wins (in 2D).")
else:
    st.error("The noise pushed b closer to a different lattice point, so the attacker gets the wrong secret.")

# ---- Part D --------------------------------------------------------------------
ui.step("C", "Scaling up: why nobody can solve it (classical or quantum)")
st.markdown(
    "Kyber's secret has **512, 768 or 1024** small numbers (each between −2 and 2 or −3 and 3). "
    "Just guessing would take 5ⁿ tries. The chart shows the **number of digits** in that count."
)
dims = np.array([4, 16, 64, 128, 256, 512, 768, 1024])
digits = dims * np.log10(5)
colors = ["#3A3A44"] * 5 + ["#FFB340"] * 3
figd = go.Figure(go.Bar(x=[str(d) for d in dims], y=digits, marker_color=colors,
                        text=[f"10^{d:.0f}" for d in digits], textposition="outside"))
figd.update_xaxes(type="category")
figd.add_hline(y=80, line_dash="dash", line_color="#2F80FF",
               annotation_text="10^80 ≈ atoms in the observable universe")
figd.update_layout(height=380, xaxis_title="dimension n (orange = ML-KEM-512 / 768 / 1024)",
                   yaxis_title="digits in 5ⁿ", margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(figd)
st.info(
    "**Honest note:** real attacks (lattice reduction such as BKZ, and sieving) are much smarter "
    "than guessing, but they still take time **exponential** in n. Quantum computers only give "
    "these attacks a **small** speed-up. Shor's trick needs a hidden *repeating pattern*, and "
    "noisy lattices have no known pattern like that. So the claim is: **no known efficient "
    "quantum algorithm**, not a proof that one can't exist."
)

# ---- Part E --------------------------------------------------------------------
ui.step("D", "Bonus: encrypting one bit with LWE (and why noise must be *balanced*)")
st.markdown(
    "**Key:** public (A, b = A·s + e), secret s.  \n"
    "**Encrypt bit m:** pick a random 0/1 vector r, send u = rᵀA and v = rᵀb + m·⌊q/2⌋.  \n"
    "**Decrypt:** compute v − u·s = rᵀe + m·⌊q/2⌋. The noise rᵀe is small, so the result lands "
    "near **0** (bit 0) or near **q/2 = 48** (bit 1)."
)
m_bit = st.radio("Bit to encrypt", [0, 1], horizontal=True, key="lwe_bit")
noise_e = st.slider("Noise size for the key", 0, 12, 2, key="lwe_noise_enc")
trials = 300
rng3 = np.random.default_rng(12345)
fails, values = 0, []
for t in range(trials):
    e3 = rng3.integers(-noise_e, noise_e + 1, size=M_EQ)
    b3 = (A @ s + e3) % Q
    r = rng3.integers(0, 2, size=M_EQ)
    u = (r @ A) % Q
    v = (r @ b3 + m_bit * (Q // 2)) % Q
    dval = int((v - u @ s) % Q)
    values.append(dval)
    dec = 1 if Q // 4 < dval < 3 * Q // 4 else 0
    fails += dec != m_bit
vals = np.array(values)
ang_v = 2 * np.pi * vals / Q
figc = go.Figure()
circ = np.linspace(0, 2 * np.pi, 200)
figc.add_trace(go.Scatter(x=np.cos(circ), y=np.sin(circ), mode="lines",
                          line=dict(color="rgba(255,255,255,.18)"), name="numbers 0..96 around a circle"))
figc.add_trace(go.Scatter(x=[1], y=[0], mode="markers+text", text=["0  (bit 0)"],
                          textposition="middle right", marker=dict(size=10, color="#F5F5F7"),
                          name="0"))
figc.add_trace(go.Scatter(x=[-1], y=[0], mode="markers+text", text=["48  (bit 1)"],
                          textposition="middle left", marker=dict(size=10, color="#F5F5F7"),
                          name="q/2"))
jit = 1 + np.random.default_rng(1).uniform(-0.08, 0.08, size=trials)
figc.add_trace(go.Scatter(x=jit * np.cos(ang_v), y=jit * np.sin(ang_v), mode="markers",
                          marker=dict(size=6, color="#5AC8FA", opacity=0.5),
                          name=f"{trials} decryptions"))
figc.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10), showlegend=False)
figc.update_xaxes(range=[-1.8, 1.8], visible=False)
figc.update_yaxes(range=[-1.3, 1.3], visible=False, scaleanchor="x", scaleratio=1)
st.plotly_chart(figc)
rate = 100 * fails / trials
if noise_e == 0:
    st.warning("Zero noise: decryption is perfect, but the key is broken instantly (see the attack above).")
elif rate == 0:
    st.success(f"Decryption failures: 0 / {trials}. The noise is big enough to hide s and small enough to decrypt.")
else:
    st.error(f"Decryption failures: {fails} / {trials} ({rate:.1f}%). Too much noise and even the owner "
             f"can't decrypt. Real Kyber picks parameters so failures are astronomically rare.")

ui.footer("lwe")
