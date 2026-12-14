"""
Home.py  --  HOME PAGE  --  OWNER: Person 4
==========================================
Start the whole app with:   streamlit run Home.py

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS PROJECT:
  * This file must stay named Home.py and stay in the project root.
    The Dockerfile (Hugging Face deployment) runs exactly "streamlit run Home.py".
  * Do not rename the pages/ folder or the files inside it.
  * Do not add packages unless they are also added to requirements.txt.
"""

import streamlit as st

import ui

st.set_page_config(page_title="After Shor: post-quantum cryptography, explained by doing",
                   page_icon="🔐", layout="wide", initial_sidebar_state="collapsed")
ui.apply_theme("home")
ui.cinema("home", height=760)

ui.section("Why now",
           "Record today. Decrypt tomorrow.",
           "Attackers can store encrypted traffic now and unlock it once a large quantum computer exists. "
           "That's why NIST published a replacement in 2024: ML-KEM, built on lattices and Learning With Errors.")

TILES = [
    ("Chapter 1", "Find the rhythm. Break the lock.",
     "Run Shor's algorithm on an 8-qubit simulation and watch 15 split into 3 × 5.",
     """<svg width="230" height="140" viewBox="0 0 230 140"><g fill="#2F80FF">
     <rect x="20" y="120" width="8" height="8" rx="2"><animate attributeName="height" values="8;8;90;90;8" dur="4s" repeatCount="indefinite"/><animate attributeName="y" values="120;120;38;38;120" dur="4s" repeatCount="indefinite"/></rect>
     <rect x="70" y="120" width="8" height="8" rx="2"><animate attributeName="height" values="8;8;90;90;8" dur="4s" begin=".1s" repeatCount="indefinite"/><animate attributeName="y" values="120;120;38;38;120" dur="4s" begin=".1s" repeatCount="indefinite"/></rect>
     <rect x="120" y="120" width="8" height="8" rx="2"><animate attributeName="height" values="8;8;90;90;8" dur="4s" begin=".2s" repeatCount="indefinite"/><animate attributeName="y" values="120;120;38;38;120" dur="4s" begin=".2s" repeatCount="indefinite"/></rect>
     <rect x="170" y="120" width="8" height="8" rx="2" fill="#FFB340"><animate attributeName="height" values="8;8;90;90;8" dur="4s" begin=".3s" repeatCount="indefinite"/><animate attributeName="y" values="120;120;38;38;120" dur="4s" begin=".3s" repeatCount="indefinite"/></rect></g></svg>""",
     "pages/1_Shor.py"),
    ("Chapter 2", "A short arrow, hidden in plain sight.",
     "Hunt for the shortest vector in a lattice, then see why 768 dimensions makes it hopeless.",
     """<svg width="230" height="150" viewBox="0 0 230 150"><g fill="#C8D6FF">""" +
     "".join(f'<circle cx="{40 + i * 34 + j * 12}" cy="{30 + j * 30 + i * 9}" r="2.6"/>' for i in range(6) for j in range(4)) +
     """</g><line x1="108" y1="99" x2="120" y2="69" stroke="#FFB340" stroke-width="3" stroke-linecap="round" stroke-dasharray="40" stroke-dashoffset="40">
     <animate attributeName="stroke-dashoffset" values="40;0;0;40" dur="3.5s" repeatCount="indefinite"/></line>
     <circle cx="108" cy="99" r="5" fill="none" stroke="#FFB340" stroke-width="2"/></svg>""",
     "pages/2_Lattices.py"),
    ("Chapter 3", "Add a little noise.",
     "Blur 289 candidate secrets with tiny errors and watch the real one sink in the rankings.",
     """<svg width="230" height="150" viewBox="0 0 230 150">""" +
     "".join(f'<rect x="{40 + c * 22}" y="{20 + r * 22}" width="18" height="18" rx="4" fill="#2F80FF" opacity="{0.15 + ((c * 7 + r * 3) % 5) * 0.12:.2f}">'
             f'<animate attributeName="opacity" values="{0.15 + ((c * 7 + r * 3) % 5) * 0.12:.2f};{0.1 + ((c * 3 + r * 5) % 5) * 0.15:.2f};{0.15 + ((c * 7 + r * 3) % 5) * 0.12:.2f}" dur="{1.6 + ((c + r) % 4) * 0.4:.1f}s" repeatCount="indefinite"/></rect>'
             for c in range(8) for r in range(6)) +
     """<rect x="106" y="64" width="18" height="18" rx="4" fill="#FFB340"/></svg>""",
     "pages/3_LWE_Noise.py"),
]

cols = st.columns(3, gap="medium")
for col, (k, title, body, art, path) in zip(cols, TILES):
    with col:
        st.markdown(f"<div class='pq-tile'><div class='k'>{k}</div><h4>{title}</h4><p>{body}</p>{art}</div>",
                    unsafe_allow_html=True)
        st.page_link(path, label=f"Open {k.lower()}")

ui.section("The finale", "Same attack. Two endings.",
           "Chapter 4 runs one quantum attack against RSA and ML-KEM side by side, with the facts that matter.")
st.page_link("pages/4_Showdown.py", label="Go to the showdown")

ui.section("Honest by design", "Two myths this app avoids.")
c1, c2 = st.columns(2, gap="medium")
with c1:
    ui.takeaway("Quantum computers don't “try every answer at once”. Shor works because amplitudes "
                "<b>interfere</b>: wrong answers cancel, the period adds up.", "Myth 1")
with c2:
    ui.takeaway("Lattices aren't <b>proven</b> quantum-safe. There's simply no known efficient quantum "
                "attack, after years of public cryptanalysis.", "Myth 2")

ui.footer("home")
