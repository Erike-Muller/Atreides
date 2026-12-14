"""
Home.py  --  HOME PAGE  --  OWNER: Person 4
==========================================
Start the whole app with:   streamlit run Home.py
Streamlit automatically adds every file in the pages/ folder to the sidebar,
ordered by the number at the start of the file name.

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS PROJECT:
  * This file must stay named Home.py and stay in the project root.
    The Dockerfile (Hugging Face deployment) runs exactly "streamlit run Home.py".
  * Do not rename the pages/ folder or the files inside it.
  * Do not add packages unless they are also added to requirements.txt.
"""

import streamlit as st

st.set_page_config(page_title="Shor vs Lattices: Post-Quantum Cryptography",
                   page_icon="🔐", layout="wide")

st.title("🔐 Shor vs Lattices")
st.subheader("Why quantum computers break RSA, and why lattice cryptography survives")

st.markdown(
    """
Every time you open a secure website, your browser uses public-key cryptography such as
**RSA** or **elliptic curves (ECC)**. Their security rests on one assumption: some maths
problems (factoring, discrete logarithms) are too hard to solve.

A large quantum computer running **Shor's algorithm** would solve them quickly. Even
before that machine exists, attackers can **record encrypted traffic today and decrypt it
later** (*harvest now, decrypt later*). That's why NIST standardised a replacement in
2024: **ML-KEM (Kyber)**, built on **lattices** and **Learning With Errors**.
"""
)

st.header("The story in 5 steps")
cols = st.columns(5)
steps = [
    ("1 · The lock", "RSA is safe because factoring huge numbers is hard."),
    ("2 · The crack", "Factoring hides a repeating pattern. The QFT finds it, and Shor breaks RSA."),
    ("3 · New ground", "Lattices: grids of points in hundreds of dimensions, with no known hidden pattern."),
    ("4 · The noise", "Add tiny errors to easy equations (LWE) and they become a hard lattice puzzle."),
    ("5 · The standard", "Kyber / ML-KEM (NIST FIPS 203) uses LWE to replace RSA key exchange."),
]
for c, (t, d) in zip(cols, steps):
    with c:
        st.markdown(f"**{t}**")
        st.write(d)

st.header("How to use this app")
st.markdown(
    """
Open the pages in the **sidebar** in order:

1. **Shor**: watch the QFT turn a repeating pattern into spikes, then factor 15.
2. **Lattices**: drag basis vectors, find the shortest vector, see good vs bad bases.
3. **LWE Noise**: add noise to equations and watch the attack fall apart.
4. **Showdown**: the two side by side, plus the key facts.

Every chart is interactive: move the sliders and press the buttons.
"""
)
st.info("Two common misconceptions we avoid:  \n"
        "• Quantum computers don't 'try every answer at once'. Shor works through **interference**.  \n"
        "• Lattices aren't *proven* quantum-safe. There's simply **no known** efficient quantum attack.")
st.caption("Built for the Quantum Learn-a-thon · Track 04 (PQC)")
