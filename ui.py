"""
ui.py  --  SHARED UI LAYER  --  OWNER: Person 4 (integrator / UI)
=================================================================
One place that controls how EVERY page looks: theme CSS, page headers,
"requirement" badges, callout boxes, the sidebar, and prev/next navigation.

How a page uses it (Person 4 adds these lines during integration):

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from ui import apply_theme, page_header, takeaway, nav_footer   # noqa: E402
    st.set_page_config(...)            # must stay the FIRST Streamlit call
    apply_theme()
    page_header(...)
    ... page content ...
    nav_footer(prev=..., next=...)

RULES FOR ANY AI EDITING THIS FILE:
  * Only standard library + streamlit. No new packages.
  * Never call st.set_page_config here (each page calls it itself, first).
  * Keep the function names and parameters below; pages call them.
"""

import streamlit as st

# Page paths used for navigation (must match the real file names exactly)
PAGES = {
    "home": ("Home.py", "Home", "🔐"),
    "shor": ("pages/1_Shor.py", "Shor's algorithm", "🔓"),
    "lattices": ("pages/2_Lattices.py", "Lattices & SVP", "🔷"),
    "lwe": ("pages/3_LWE_Noise.py", "LWE & noise", "🌫️"),
    "showdown": ("pages/4_Showdown.py", "Showdown", "⚔️"),
}
ORDER = ["home", "shor", "lattices", "lwe", "showdown"]

TEAM_NAME = "Team Name Here"          # <- Person 4: edit
TEAM_MEMBERS = "Person 1 · Person 2 · Person 3 · Person 4"   # <- Person 4: edit

_CSS = """
<style>
/* overall width and typography */
.block-container {max-width: 1150px; padding-top: 3.6rem;}
h1, h2, h3 {letter-spacing: -0.01em;}
/* page header */
.pq-kicker {font-size: 0.78rem; font-weight: 600; letter-spacing: 0.12em;
            text-transform: uppercase; color: #2e86ab; margin-bottom: 0.1rem;}
.pq-title {font-size: 2.1rem; font-weight: 700; line-height: 1.15; margin: 0 0 0.35rem 0;}
.pq-sub {font-size: 1.05rem; color: #4b5563; margin-bottom: 0.6rem;}
.pq-badge {display: inline-block; font-size: 0.78rem; padding: 2px 10px; margin: 0 6px 6px 0;
           border-radius: 999px; border: 1px solid #c7dfea; background: #eef6fa; color: #1f5f7a;}
.pq-rule {border: none; border-top: 1px solid #e5e7eb; margin: 0.6rem 0 1.2rem 0;}
/* takeaway card */
.pq-card {border: 1px solid #e5e7eb; border-left: 4px solid #2e86ab; border-radius: 6px;
          padding: 0.8rem 1rem; background: #fafcfd; margin: 0.8rem 0 1rem 0;}
.pq-card b {color: #111827;}
/* step progress in sidebar */
.pq-step {font-size: 0.88rem; padding: 2px 0; color: #6b7280;}
.pq-step.now {color: #111827; font-weight: 700;}
</style>
"""


def apply_theme():
    """Inject the shared CSS and draw the shared sidebar. Call right after set_page_config."""
    st.markdown(_CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("**Shor vs Lattices**")
        st.caption("An interactive tour of why RSA falls and Kyber stands.")


def _progress(current):
    with st.sidebar:
        st.markdown("---")
        st.caption("Your progress")
        for key in ORDER:
            _, label, icon = PAGES[key]
            cls = "pq-step now" if key == current else "pq-step"
            st.markdown(f"<div class='{cls}'>{icon} {label}</div>", unsafe_allow_html=True)
        st.markdown("---")
        st.caption(f"{TEAM_NAME}  \n{TEAM_MEMBERS}")


def page_header(current, kicker, title, subtitle, badges=()):
    """
    current : one of "home", "shor", "lattices", "lwe", "showdown"
    kicker  : small uppercase line above the title, e.g. "Step 1 of 4 · The threat"
    title   : main title (plain text)
    subtitle: one sentence under the title
    badges  : short labels, e.g. ("Brief requirement 3", "QFT", "Period finding")
    """
    _progress(current)
    badge_html = "".join(f"<span class='pq-badge'>{b}</span>" for b in badges)
    st.markdown(
        f"<div class='pq-kicker'>{kicker}</div>"
        f"<div class='pq-title'>{title}</div>"
        f"<div class='pq-sub'>{subtitle}</div>"
        f"<div>{badge_html}</div><hr class='pq-rule'>",
        unsafe_allow_html=True,
    )


def takeaway(text, title="Key takeaway"):
    """A highlighted summary card. `text` may contain simple HTML like <b>."""
    st.markdown(f"<div class='pq-card'><b>{title}.</b> {text}</div>", unsafe_allow_html=True)


def nav_footer(current):
    """Previous / next page buttons at the bottom of a page."""
    i = ORDER.index(current)
    st.markdown("<hr class='pq-rule'>", unsafe_allow_html=True)
    left, _, right = st.columns([1, 2, 1])
    for col, j, arrow_left in ((left, i - 1, True), (right, i + 1, False)):
        if 0 <= j < len(ORDER):
            path, label, icon = PAGES[ORDER[j]]
            text = f"← {label}" if arrow_left else f"{label} →"
            try:
                col.page_link(path, label=text, icon=icon)
            except Exception:
                # Happens only when a page is run on its own (not via Home.py),
                # e.g. in tests. In the real app the links work.
                col.caption(text)
