"""
pages/1_Shor.py  --  OWNER: Person 1 (Shor's algorithm & the QFT)
=================================================================
What this page teaches:
  Step 1  Factoring N reduces to finding the period r of f(x) = a^x mod N
  Step 2  Measuring register 2 leaves a "comb" of x values spaced r apart
  Step 3  The QFT turns that comb into sharp spikes at multiples of Q/r
  Step 4  Measuring a spike -> recover r -> gcd -> factors of N
  Step 5  WHY spikes appear: arrows (phasors) line up only at the right k

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS FILE:
  * Only edit THIS file. Do not touch other pages or lattice_utils.py.
  * Session-state keys used here all start with "shor_". Keep that prefix.
  * The QFT is computed classically with numpy's FFT on a tiny N. Its output
    probabilities are exactly what an ideal quantum computer would produce.
    Never claim this page runs on real quantum hardware.
"""

import math
from fractions import Fraction

import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="1 · Shor's algorithm", page_icon="🔓", layout="wide", initial_sidebar_state="collapsed")

import os, sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import ui  # noqa: E402
ui.apply_theme("shor")
ui.cinema("shor", height=1140)

# ----------------------------------------------------------------- helpers
def period(a, N):
    """Classical period finding (only possible because N is tiny)."""
    x, val = 1, a % N
    while val != 1:
        val = (val * a) % N
        x += 1
    return x


def q_size(N):
    """Smallest power of two Q with Q >= N^2 (standard choice for Shor)."""
    Q = 1
    while Q < N * N:
        Q *= 2
    return Q


def qft_probs(comb, Q):
    """Probabilities after the QFT of a uniform superposition over `comb`."""
    psi = np.zeros(Q, dtype=complex)
    psi[comb] = 1 / math.sqrt(len(comb))
    amp = np.fft.fft(psi) / math.sqrt(Q)   # same magnitudes as the QFT
    p = np.abs(amp) ** 2
    return p / p.sum()


def recover_period(k, Q, N, a):
    """Continued fractions: k/Q ~ s/r  ->  candidate r (denominator)."""
    if k == 0:
        return None, "Measured k = 0. That tells us nothing (0/Q = 0/r). Run again."
    frac = Fraction(k, Q).limit_denominator(N)
    r0 = frac.denominator
    for mult in range(1, N + 1):
        r = r0 * mult
        if r > N:
            break
        if pow(a, r, N) == 1:
            extra = "" if mult == 1 else f" (the fraction gave {r0}, a divisor of r, so we tried multiples)"
            return r, f"k/Q = {k}/{Q} ≈ {frac.numerator}/{frac.denominator} → r = {r}{extra}"
    return None, f"k/Q ≈ {frac} but no multiple of {r0} satisfies a^r ≡ 1 (mod N). Run again."


# ----------------------------------------------------------------- page
ui.section("Go deeper", "Shor's algorithm: how a quantum computer finds the period")
st.markdown(
    "RSA is safe only because **factoring big numbers is hard**. Shor's algorithm turns "
    "factoring into **finding the period of a repeating sequence**, and a quantum computer "
    "can find periods using the **Quantum Fourier Transform (QFT)**. We use tiny numbers "
    "so you can see every step."
)

c1, c2 = st.columns(2)
with c1:
    N = st.selectbox("Number to factor, N", [15, 21], key="shor_N")
with c2:
    choices = [a for a in range(2, N) if math.gcd(a, N) == 1]
    default_a = 7 if N == 15 else 2
    a = st.selectbox("Random base, a (must share no factor with N)", choices,
                     index=choices.index(default_a), key="shor_a")

r_true = period(a, N)
Q = q_size(N)

# Reset stored measurements when N or a changes
if st.session_state.get("shor_params") != (N, a):
    st.session_state["shor_params"] = (N, a)
    st.session_state.pop("shor_x0", None)
    st.session_state.pop("shor_k", None)

# ---- Step 1 --------------------------------------------------------------
ui.step("1", "The repeating sequence f(x) = aˣ mod N")
xs = np.arange(0, 3 * r_true + 4)
fx = [pow(int(a), int(x), int(N)) for x in xs]
fig1 = go.Figure(go.Bar(x=xs, y=fx, marker_color="#2F80FF"))
fig1.update_layout(height=300, xaxis_title="x", yaxis_title=f"{a}^x mod {N}",
                   margin=dict(l=10, r=10, t=10, b=10))
st.plotly_chart(fig1)
st.markdown(
    f"The values repeat every **r = {r_true}** steps. If we know r, we can factor N. "
    f"For big N, a classical computer needs about r tries to see the repeat, and r can be "
    f"almost as large as N, so that's hopeless for 2048-bit RSA. A quantum computer finds r differently."
)

# ---- Step 2 --------------------------------------------------------------
ui.step("2", "Superposition, then measure register 2")
st.markdown(
    f"Register 1 holds **every x from 0 to Q−1 at once** (Q = {Q}, the first power of 2 ≥ N²). "
    f"Register 2 gets f(x). When we **measure register 2** we see one value, say f(x₀), and "
    f"register 1 collapses to only the x values that give that same value: x₀, x₀+r, x₀+2r, … "
    f"That's a **comb** with spacing r. We still don't know r: we can't read the whole comb, "
    f"we only get one measurement."
)
if st.button("Measure register 2", key="shor_measure2"):
    st.session_state["shor_x0"] = int(np.random.randint(0, r_true))
    st.session_state.pop("shor_k", None)

if "shor_x0" in st.session_state:
    x0 = st.session_state["shor_x0"]
    comb = np.arange(x0, Q, r_true)
    seen = pow(int(a), int(x0), int(N))
    st.success(f"Register 2 showed **{seen}**. Register 1 is now an equal superposition of "
               f"{len(comb)} values: {', '.join(map(str, comb[:6]))}, …")
    show = min(Q, 64)
    amp = np.zeros(show)
    amp[comb[comb < show]] = 1
    fig2 = go.Figure(go.Bar(x=np.arange(show), y=amp, marker_color="#FFB340"))
    fig2.update_layout(height=220, xaxis_title=f"x (first {show} of {Q})",
                       yaxis_title="present?", margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig2)

    # ---- Step 3 ----------------------------------------------------------
    ui.step("3", "Apply the Quantum Fourier Transform")
    probs = qft_probs(comb, Q)
    fig3 = go.Figure(go.Bar(x=np.arange(Q), y=probs, marker_color="#5AC8FA"))
    fig3.update_layout(height=300, xaxis_title="k (QFT output)", yaxis_title="probability",
                       margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig3)
    peaks = np.where(probs > 0.5 * probs.max())[0]
    st.markdown(
        f"The comb (spacing {r_true}) turns into **spikes near multiples of Q/r = {Q}/{r_true} "
        f"≈ {Q / r_true:.2f}** (big spikes at k = {', '.join(map(str, peaks[:8]))}). The "
        f"spike spacing reveals r. "
        + ("Because r divides Q exactly, the spikes are perfectly sharp."
           if Q % r_true == 0 else
           "Because r doesn't divide Q exactly, the spikes are slightly blurred; continued fractions still recover r.")
    )

    # ---- Step 4 ----------------------------------------------------------
    ui.step("4", "Measure, recover r, compute the factors")
    if st.button("Measure the QFT output", key="shor_measurek"):
        st.session_state["shor_k"] = int(np.random.choice(Q, p=probs))
    if "shor_k" in st.session_state:
        k = st.session_state["shor_k"]
        st.write(f"Measured **k = {k}**.")
        r, msg = recover_period(k, Q, N, a)
        if r is None:
            st.warning(msg)
        else:
            st.info(msg)
            if r % 2 == 1:
                st.warning(f"r = {r} is odd, so this a doesn't work. Pick another a (Shor does this automatically).")
            elif pow(int(a), r // 2, int(N)) == N - 1:
                st.warning(f"a^(r/2) ≡ −1 (mod N), which only gives trivial factors. Pick another a.")
            else:
                h = pow(int(a), r // 2, int(N))
                f1, f2 = math.gcd(h - 1, N), math.gcd(h + 1, N)
                st.success(
                    f"a^(r/2) mod N = {a}^{r // 2} mod {N} = {h}.  \n"
                    f"gcd({h} − 1, {N}) = **{f1}**,  gcd({h} + 1, {N}) = **{f2}**  \n"
                    f"**{N} = {f1} × {f2}**")

    # ---- Step 5 ----------------------------------------------------------
    ui.step("5", "Why spikes? Interference, not 'trying every answer'")
    st.markdown(
        "For each output k, the QFT adds up one arrow per comb value x, each arrow turned by "
        "angle 2π·x·k/Q. Place the arrows head-to-tail: when the angles **line up** the arrows "
        "make a long line (big probability); when they **spread around the circle** they "
        "cancel and you end up near where you started (probability ≈ 0). Move the slider."
    )
    default_k = int(round(Q / r_true))
    k_sel = st.slider("Choose k", 0, Q - 1, default_k, key="shor_kslider")
    angles = 2 * np.pi * comb * k_sel / Q
    steps = np.exp(1j * angles) / len(comb)
    path = np.concatenate([[0], np.cumsum(steps)])
    fig5 = go.Figure()
    fig5.add_trace(go.Scatter(x=path.real, y=path.imag, mode="lines+markers",
                              marker=dict(size=4), line=dict(color="#2F80FF"),
                              name="arrows head-to-tail"))
    fig5.add_trace(go.Scatter(x=[0, path[-1].real], y=[0, path[-1].imag], mode="lines",
                              line=dict(color="#FFB340", width=4), name="total (resultant)"))
    fig5.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
    fig5.update_xaxes(range=[-1.1, 1.1])
    fig5.update_yaxes(range=[-1.1, 1.1], scaleanchor="x", scaleratio=1)
    st.plotly_chart(fig5)
    length = abs(path[-1])
    st.metric("Length of total arrow (0 = cancel, 1 = perfect alignment)", f"{length:.3f}")
    st.caption(f"Try k = {default_k} (a multiple of Q/r) and then k = {default_k + 3}. "
               "Probability at k is proportional to this length squared.")
else:
    st.info("Press **Measure register 2** to continue.")

st.divider()
st.caption("This page computes the QFT classically (numpy FFT) for a tiny N. The probabilities "
           "are exactly what an ideal quantum computer would produce. The quantum advantage only "
           "matters for huge N, such as 2048-bit RSA keys.")

ui.footer("shor")
