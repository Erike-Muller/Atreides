"""
pages/4_Showdown.py  --  OWNER: Person 4 (story, comparison, deployment, writeup)
================================================================================
What this page teaches:
  Side by side: Shor finds the hidden period of RSA (sharp spikes, broken)
  vs. LWE, where noise leaves no known shortcut (attack success collapses).
  Then a comparison table, the conclusion, and answers to likely judge questions.

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS FILE:
  * Only edit THIS file and Home.py. Do not edit pages 1-3 or lattice_utils.py.
  * Session-state keys used here start with "sd_".
  * Facts in the table were checked: FIPS 203 (Aug 2024) standardises ML-KEM;
    ML-KEM-768 encapsulation key = 1184 bytes, ciphertext = 1088 bytes;
    RSA-2048 modulus = 256 bytes. Do not "update" them from memory.
"""

import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="4 · Showdown", page_icon="⚔️", layout="wide")

st.title("⚔️ Showdown: why Shor breaks RSA but not lattices")

left, right = st.columns(2)

# ---------------- left: RSA / Shor ----------------
with left:
    st.subheader("RSA: a hidden repeating pattern")
    N, a, Q = 15, 7, 256
    r = 4
    comb = np.arange(1, Q, r)
    psi = np.zeros(Q, dtype=complex)
    psi[comb] = 1 / math.sqrt(len(comb))
    p = np.abs(np.fft.fft(psi) / math.sqrt(Q)) ** 2
    fig = go.Figure(go.Bar(x=np.arange(Q), y=p, marker_color="#9333ea"))
    fig.update_layout(height=300, xaxis_title="QFT output k", yaxis_title="probability",
                      margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig)
    st.markdown(
        "Factoring has a **hidden period** (7ˣ mod 15 repeats every 4). The QFT turns it into "
        "**four sharp spikes**, so one measurement reveals the period, and the factors follow. "
        "**Result: RSA and ECC are broken** by a large enough quantum computer."
    )

# ---------------- right: LWE ----------------
with right:
    st.subheader("LWE: noise destroys the shortcut")
    rng = np.random.default_rng(0)
    q, n, m, trials = 97, 4, 8, 60

    def solve_mod(A, b):
        M = [list(map(int, A[i])) + [int(b[i])] for i in range(n)]
        for c in range(n):
            piv = next((rr for rr in range(c, n) if M[rr][c] % q), None)
            if piv is None:
                return None
            M[c], M[piv] = M[piv], M[c]
            inv = pow(M[c][c], -1, q)
            M[c] = [(v * inv) % q for v in M[c]]
            for rr in range(n):
                if rr != c and M[rr][c] % q:
                    f = M[rr][c]
                    M[rr] = [(x - f * y) % q for x, y in zip(M[rr], M[c])]
        return np.array([M[i][n] for i in range(n)])

    noises = [0, 1, 2, 3, 4]
    success = []
    for nz in noises:
        wins = 0
        for _ in range(trials):
            A = rng.integers(0, q, size=(m, n))
            s = rng.integers(0, q, size=n)
            e = rng.integers(-nz, nz + 1, size=m)
            b = (A @ s + e) % q
            sh = solve_mod(A[:n], b[:n])
            wins += sh is not None and np.array_equal(sh, s)
        success.append(100 * wins / trials)
    fig2 = go.Figure(go.Bar(x=[str(x) for x in noises], y=success, marker_color="#e4572e",
                            text=[f"{v:.0f}%" for v in success], textposition="outside"))
    fig2.update_xaxes(type="category")
    fig2.update_layout(height=300, xaxis_title="noise size", yaxis_title="attack success (%)",
                       yaxis_range=[0, 115], margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig2)
    st.markdown(
        "Without noise, solving the equations always works. With **even tiny noise** the simple "
        "attack almost always fails (it only wins when the random noise happens to be zero). "
        "What remains is a lattice problem with **no known hidden pattern** for the QFT to find. "
        "**Result: no known efficient attack, classical or quantum.**"
    )

st.divider()
st.header("Side by side")
table = pd.DataFrame({
    "": ["Hard problem", "Hidden repeating pattern?", "Shor's algorithm",
         "Best known quantum attack", "Standard", "Public key size"],
    "RSA / ECC": ["Factoring / discrete logarithm", "Yes, a period", "Breaks it in polynomial time",
                  "Shor: efficient", "Legacy (being phased out)", "RSA-2048: 256 bytes"],
    "Kyber / ML-KEM": ["Module Learning With Errors", "None known", "Doesn't apply",
                       "Only small speed-ups, still exponential", "NIST FIPS 203 (2024)",
                       "ML-KEM-768: 1184 bytes"],
}).set_index("")
st.table(table)

st.header("Takeaway")
st.markdown(
    "1. **RSA's weakness is structure:** a hidden period that the QFT detects through interference.  \n"
    "2. **LWE's strength is noise:** small random errors turn easy algebra into a high-dimensional "
    "closest-vector problem.  \n"
    "3. **That's why the world is migrating now:** data recorded today could be decrypted later "
    "(*harvest now, decrypt later*), so systems are moving to ML-KEM before large quantum computers exist."
)

with st.expander("❓ Questions judges may ask"):
    st.markdown(
        "- **Is your QFT real?** It's computed classically for N = 15, but the probabilities are "
        "exactly what an ideal quantum computer produces. The speed-up only matters for huge N.  \n"
        "- **Why not just use bigger RSA keys?** Shor runs in polynomial time, so bigger keys "
        "only slow it down a little.  \n"
        "- **Is Kyber proven quantum-safe?** No proof exists. There's no known efficient quantum "
        "attack, and LWE is backed by worst-case lattice hardness results (Regev, 2005), "
        "plus years of public cryptanalysis during NIST's competition."
    )
