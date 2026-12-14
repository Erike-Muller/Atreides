---
title: Shor vs Lattices
emoji: 🔐
colorFrom: purple
colorTo: blue
sdk: docker
app_port: 8501
pinned: false
---

# Shor vs Lattices: an interactive post-quantum cryptography explainer

Quantum Learn-a-thon · Track 04 (PQC).

Run locally:

    pip install -r requirements.txt
    streamlit run Home.py

---

## Visual redesign (dark, cinematic UI)

| File | What it does | Owner |
|---|---|---|
| `ui.py` | Dark theme, top navigation, section headings, cards, footer, chart theme | Person 4 |
| `.streamlit/config.toml` | Dark Streamlit theme, sidebar hidden | Person 4 |
| `components/home.html` | Home hero: lattice assembles, beam sweep, headline | Person 4 |
| `components/shor.html` | Chapter 1 stage: superposition → comb → QFT interference → measurement → factors | Person 1 |
| `components/lattices.html` | Chapter 2 stage: tilting lattice, shortest-vector hunt, dimension slider | Person 2 |
| `components/lwe.html` | Chapter 3 stage: 289 candidate tiles, noise slider, secret rank | Person 3 |
| `components/showdown.html` | Chapter 4 stage: one attack against RSA and ML-KEM | Person 4 |

Each page calls `ui.apply_theme(...)` and `ui.cinema(...)` at the top and `ui.footer(...)` at the end. The original teaching sections and math are unchanged below each stage.

**Do not run `integrate.py` again.** The pages are already wired to the new `ui.py`. Running it would add old headers back.

Run locally: `pip install -r requirements.txt` then `streamlit run Home.py`. Check with `python tests/smoke_test.py`.
