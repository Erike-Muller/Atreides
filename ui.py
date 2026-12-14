"""
ui.py  --  SHARED UI LAYER  --  OWNER: Person 4 (integrator / UI)
=================================================================
Controls how every page looks: the dark theme, the top navigation,
section headings, cards, the cinematic components and the footer.

How a page uses it:

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import ui                                    # noqa: E402
    st.set_page_config(...)                      # must stay the FIRST Streamlit call
    ui.apply_theme("shor")                       # theme + top navigation
    ui.cinema("shor", height=780)                # the page's animated hero
    ui.section("Go deeper", "Step 1", "The repeating sequence")
    ... page content ...
    ui.footer("shor")

Rules: only standard library + streamlit + plotly. Never call
st.set_page_config here. Keep these function names; pages call them.
"""

import os

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
import streamlit.components.v1 as components

HERE = os.path.dirname(os.path.abspath(__file__))

PAGES = {
    "home": ("Home.py", "Overview"),
    "shor": ("pages/1_Shor.py", "Shor"),
    "lattices": ("pages/2_Lattices.py", "Lattices"),
    "lwe": ("pages/3_LWE_Noise.py", "Noise"),
    "showdown": ("pages/4_Showdown.py", "Showdown"),
}
ORDER = ["home", "shor", "lattices", "lwe", "showdown"]

TEAM_NAME = "Atredies"
TEAM_MEMBERS = ["Sai Manindhira (25BYB1200)", "Tarun Shakthi (25BYB1214)",
                "Akshayan S (25BAI1758)", "Kausal E (25BYB1191)"]
COLLEGE = "VIT Chennai"

# Palette (also used by lattice_utils for charts)
BLUE = "#2F80FF"
CYAN = "#5AC8FA"
AMBER = "#FFB340"
RED = "#FF453A"
GREEN = "#30D158"
TEXT = "#F5F5F7"
MUTED = "#86868B"

_CSS = """
<style>
:root{
  --bg:#000; --panel:#0B0B0F; --panel2:#111117; --line:rgba(255,255,255,.08); --line2:rgba(255,255,255,.14);
  --text:#F5F5F7; --muted:#86868B; --dim:#6E6E73; --blue:#2F80FF; --cyan:#5AC8FA; --amber:#FFB340; --red:#FF453A; --green:#30D158;
  --display:-apple-system,BlinkMacSystemFont,"SF Pro Display","Segoe UI Variable Display","Segoe UI","Helvetica Neue",Arial,sans-serif;
  --mono:"SF Mono","Cascadia Mono",ui-monospace,Menlo,Consolas,monospace;
}
html,body,.stApp{background:var(--bg)!important;color:var(--text);font-family:var(--display);-webkit-font-smoothing:antialiased}
/* hide Streamlit chrome */
header[data-testid="stHeader"],[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],[data-testid="stToolbar"],[data-testid="stDecoration"],
[data-testid="stStatusWidget"],#MainMenu,footer,[data-testid="stAppDeployButton"]{display:none!important}
.block-container{max-width:1180px;padding-top:0!important;padding-bottom:4rem}
[data-testid="stAppViewContainer"]>.main{padding-top:0}
/* top navigation */
.pq-nav{position:sticky;top:0;z-index:999;margin:0 -9999px 0;padding:0 9999px;background:rgba(0,0,0,.72);
  backdrop-filter:saturate(180%) blur(20px);-webkit-backdrop-filter:saturate(180%) blur(20px);border-bottom:1px solid var(--line)}
.pq-nav-in{display:flex;align-items:center;height:52px;gap:28px}
.pq-brand{font-weight:600;font-size:17px;letter-spacing:-.01em;color:var(--text)!important;text-decoration:none!important;display:flex;align-items:center;gap:10px}
.pq-brand i{width:18px;height:18px;border-radius:5px;background:conic-gradient(from 200deg,var(--blue),var(--cyan),var(--amber),var(--blue));display:inline-block}
.pq-links{display:flex;gap:4px;margin-left:auto}
.pq-links a{font-size:13px;color:#C7C7CC!important;text-decoration:none!important;padding:6px 12px;border-radius:999px;transition:color .2s,background .2s;letter-spacing:.01em}
.pq-links a:hover{color:#fff!important;background:rgba(255,255,255,.08)}
.pq-links a.on{color:#fff!important;background:rgba(255,255,255,.12)}
.pq-progress{height:2px;background:var(--line);position:relative}
.pq-progress b{position:absolute;left:0;top:0;height:2px;background:linear-gradient(90deg,var(--blue),var(--cyan));box-shadow:0 0 12px var(--blue)}
@media (max-width:560px){.pq-links a{padding:6px 8px;font-size:12px}}
/* typography */
h1,h2,h3,h4{font-family:var(--display)!important;color:var(--text)!important;letter-spacing:-.025em!important}
.stMarkdown p,.stMarkdown li{color:#C7C7CC;font-size:17px;line-height:1.6}
.stMarkdown strong{color:#fff}
[data-testid="stHeadingWithActionElements"] a,[data-testid="stHeaderActionElements"]{display:none!important}
.pq-sec{margin:96px 0 28px}
.pq-sec .k{font-size:14px;font-weight:600;color:var(--blue);margin-bottom:10px;letter-spacing:.01em}
.pq-sec h2{font-size:clamp(34px,4.6vw,56px)!important;line-height:1.04!important;font-weight:700!important;margin:0 0 14px!important;padding:0!important}
.pq-sec p{font-size:19px;color:var(--muted);max-width:720px;line-height:1.5;margin:0}
.pq-step{display:flex;align-items:baseline;gap:14px;margin:56px 0 14px}
.pq-step .n{font:600 13px var(--mono);color:var(--blue);border:1px solid rgba(47,128,255,.45);border-radius:999px;padding:3px 10px}
.pq-step h3{font-size:28px!important;margin:0!important;padding:0!important;font-weight:650!important}
.pq-card{border:1px solid var(--line);border-radius:22px;background:linear-gradient(180deg,#0E0E13,#08080B);padding:26px 28px;margin:14px 0 18px}
.pq-card .t{font-size:13px;font-weight:600;color:var(--amber);margin-bottom:6px}
.pq-card p{color:#C7C7CC;font-size:17px;line-height:1.55;margin:0}
.pq-card p b{color:#fff}
.pq-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:10px 0}
@media (max-width:900px){.pq-grid{grid-template-columns:1fr}}
.pq-tile{border:1px solid var(--line);border-radius:24px;background:#0A0A0E;padding:28px;min-height:250px;position:relative;overflow:hidden}
.pq-tile .k{font-size:13px;color:var(--muted);font-weight:500}
.pq-tile h4{font-size:26px!important;line-height:1.1!important;margin:8px 0 10px!important;padding:0!important;font-weight:650!important}
.pq-tile p{color:var(--muted);font-size:15px;line-height:1.5;margin:0;max-width:320px}
.pq-tile svg{position:absolute;right:-10px;bottom:-10px;opacity:.95}
/* widgets */
.stButton>button,[data-testid="stPageLink"] a{border-radius:999px!important;border:1px solid var(--line2)!important;background:rgba(255,255,255,.04)!important;
  color:var(--text)!important;font-weight:500!important;padding:.5rem 1.2rem!important;transition:all .2s!important}
.stButton>button:hover,[data-testid="stPageLink"] a:hover{background:#fff!important;color:#000!important;border-color:#fff!important}
.stButton>button:hover p,[data-testid="stPageLink"] a:hover p,[data-testid="stPageLink"] a:hover span{color:#000!important}
.stButton>button[kind="primary"]{background:var(--blue)!important;border-color:var(--blue)!important;color:#fff!important;box-shadow:0 8px 30px -8px rgba(47,128,255,.8)}
[data-testid="stSlider"] [role="slider"]{background:#fff!important;box-shadow:0 0 0 4px rgba(47,128,255,.35),0 0 18px rgba(47,128,255,.8)!important;border:none!important}
[data-testid="stSlider"] label p,[data-testid="stWidgetLabel"] p{color:var(--muted)!important;font-size:14px!important}
[data-testid="stMetric"]{border:1px solid var(--line);border-radius:18px;padding:16px 20px;background:#0A0A0E}
[data-testid="stMetricValue"]{font-variant-numeric:tabular-nums;letter-spacing:-.02em}
[data-testid="stMetricLabel"] p{color:var(--muted)!important}
[data-testid="stExpander"]{border:1px solid var(--line)!important;border-radius:18px!important;background:#0A0A0E}
[data-testid="stAlert"]{border-radius:16px!important;border:1px solid var(--line2)!important;background:#0D0D12!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{border-radius:16px;overflow:hidden;border:1px solid var(--line)}
[data-testid="stPlotlyChart"]{border:1px solid var(--line);border-radius:22px;background:#07070A;padding:8px}
iframe[title="st.iframe"],iframe{border:none!important}
.stCaption,[data-testid="stCaptionContainer"]{color:var(--dim)!important}
/* footer */
.pq-foot{margin-top:110px;border-top:1px solid var(--line);padding:28px 0 10px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;color:var(--dim);font-size:13px}
.pq-foot b{color:#C7C7CC;font-weight:600}
</style>
"""


def _plotly_theme():
    t = go.layout.Template()
    t.layout = go.Layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="-apple-system, Segoe UI, Helvetica, Arial", color="#C7C7CC", size=13),
        colorway=[BLUE, AMBER, CYAN, GREEN, RED, "#BF5AF2"],
        xaxis=dict(gridcolor="rgba(255,255,255,.06)", zerolinecolor="rgba(255,255,255,.18)", linecolor="rgba(255,255,255,.12)"),
        yaxis=dict(gridcolor="rgba(255,255,255,.06)", zerolinecolor="rgba(255,255,255,.18)", linecolor="rgba(255,255,255,.12)"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#C7C7CC")),
        hoverlabel=dict(bgcolor="#111117", bordercolor="#2F80FF", font=dict(color="#fff")),
        bargap=0.15,
    )
    pio.templates["pq"] = t
    pio.templates.default = "plotly_dark+pq"


def _nav(current):
    i = ORDER.index(current)
    links = []
    for j, key in enumerate(ORDER[1:], start=1):
        path, label = PAGES[key]
        url = "./" + os.path.splitext(os.path.basename(path))[0].split("_", 1)[1]
        cls = "on" if key == current else ""
        links.append(f"<a class='{cls}' href='{url}' target='_self'><span class='t'>{label}</span></a>")
    pct = int(100 * i / (len(ORDER) - 1))
    st.markdown(
        f"<div class='pq-nav'><div class='pq-nav-in'><a class='pq-brand' href='./' target='_self'><i></i>After Shor</a>"
        f"<div class='pq-links'>{''.join(links)}</div></div>"
        f"<div class='pq-progress'><b style='width:{pct}%'></b></div></div>",
        unsafe_allow_html=True)


def apply_theme(current="home"):
    """Inject the theme and draw the top navigation. Call right after set_page_config."""
    st.markdown(_CSS, unsafe_allow_html=True)
    _plotly_theme()
    _nav(current)


def cinema(name, height=720):
    """Embed components/<name>.html: the page's animated, interactive hero."""
    with open(os.path.join(HERE, "components", f"{name}.html"), encoding="utf-8") as f:
        components.html(f.read(), height=height, scrolling=False)


def section(kicker, title, subtitle=""):
    """Big Apple-style section heading."""
    st.markdown(f"<div class='pq-sec'><div class='k'>{kicker}</div><h2>{title}</h2>"
                f"{f'<p>{subtitle}</p>' if subtitle else ''}</div>", unsafe_allow_html=True)


def step(number, title):
    """Numbered sub-heading inside a section."""
    st.markdown(f"<div class='pq-step'><span class='n'>{number}</span><h3>{title}</h3></div>",
                unsafe_allow_html=True)


def takeaway(text, title="Key takeaway"):
    """A highlighted card. `text` may contain simple HTML like <b>."""
    st.markdown(f"<div class='pq-card'><div class='t'>{title}</div><p>{text}</p></div>",
                unsafe_allow_html=True)


# kept for older pages that still call it
def page_header(current, kicker, title, subtitle, badges=()):
    section(kicker, title, subtitle)


def footer(current):
    """Next-chapter link and team credits."""
    i = ORDER.index(current)
    if i + 1 < len(ORDER):
        path, label = PAGES[ORDER[i + 1]]
        st.markdown("<div style='height:60px'></div>", unsafe_allow_html=True)
        try:
            st.page_link(path, label=f"Next: {label}")
        except Exception:
            # only when a page is run on its own (e.g. in tests)
            st.caption(f"Next: {label}")
    team = (f"<b>{TEAM_NAME}</b>, " if TEAM_NAME else "") + f"{COLLEGE}"
    st.markdown(f"<div class='pq-foot'><span>{team}<br><b>{' · '.join(TEAM_MEMBERS)}</b></span>"
                f"<span>Quantum Learn-a-thon 2026, Track 4: Post-Quantum Cryptography</span></div>",
                unsafe_allow_html=True)


nav_footer = footer
