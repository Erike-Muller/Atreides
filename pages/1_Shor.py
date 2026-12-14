"""
pages/1_Shor.py  --  OWNER: Person 1 (Shor's algorithm & the QFT)

What this page teaches (one screen per step, PhET-style):
  Screen 1  Factoring N reduces to finding the period r of f(x) = a^x mod N
  Screen 2  Measuring register 2 leaves a "comb" of x values spaced r apart
  Screen 3  The QFT turns that comb into sharp spikes at multiples of Q/r
  Screen 4  Measuring a spike -> recover r -> gcd -> factors of N
  Screen 5  WHY spikes appear: arrows line up only at the right k

IMPORTANT FOR ANY AI ASSISTANT EDITING THIS FILE:
- Only edit THIS file. Do not touch other pages or lattice_utils.py.
- Session-state keys used here all start with "shor_". Keep that prefix.
    (Container keys used for styling also start with "shor_".)
- The QFT is computed classically with numpy's FFT on a tiny N. Its output
    probabilities are exactly what an ideal quantum computer would produce.
    Never claim this page runs on real quantum hardware.
"""

import math
import os
from fractions import Fraction

import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="1 · Shor's algorithm", layout="wide")

# ---------- palette (Matte Carbon + Signal Orange) ----------
ACCENT = "#FF5722"
ACCENT_DIM = "rgba(255, 87, 34, 0.25)"
PRIMARY_BAR = "#E4E4E7"
MUTED_BAR = "#2E323B"
GHOST_BAR = "#1D2026"
INK = "#F4F4F5"
SUBTLE = "#8B909A"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

.stApp p, .stApp label, .stApp li, .stApp input, .stApp button,
.stApp [data-baseweb="select"] div, .stApp summary p,
.stApp div[data-testid="stMarkdownContainer"] {
  font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
  background-color: #0E0F11;
  color: #F4F4F5;
}
header[data-testid="stHeader"] { background: transparent !important; }
.block-container {
  padding-top: 2rem;
  padding-bottom: 2.5rem;
  max-width: 1240px;
}

/* Top header bar */
.hdr-title {
  font-size: 1.55rem;
  font-weight: 700;
  color: #F4F4F5;
  letter-spacing: -0.03em;
  line-height: 1.1;
}
.hdr-sub {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.78rem;
  color: #7E848F;
  margin-top: 4px;
  letter-spacing: 0.01em;
}

/* Inputs */
.stApp label, .stApp label p {
  color: #8B909A !important;
  font-size: 0.74rem !important;
  font-weight: 600 !important;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
div[data-baseweb="input"],
div[data-baseweb="select"] > div {
  background-color: #16181C !important;
  border: 1px solid #282C34 !important;
  border-radius: 6px !important;
  color: #F4F4F5 !important;
}
div[data-baseweb="input"] input,
div[data-baseweb="select"] span,
div[data-baseweb="select"] div {
  color: #F4F4F5 !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 0.88rem !important;
}
div[data-baseweb="input"] button {
  background: transparent !important;
  color: #8B909A !important;
  border-color: #282C34 !important;
}
div[data-baseweb="popover"] ul[data-baseweb="menu"] {
  background-color: #16181C !important;
  border: 1px solid #282C34 !important;
}
div[data-baseweb="popover"] li[role="option"] {
  color: #E4E4E7 !important;
  font-family: 'JetBrains Mono', monospace !important;
}
div[data-baseweb="popover"] li[role="option"]:hover {
  background-color: #22262E !important;
}

/* Editorial underline navigation tabs */
.stTabs [role="tablist"], .stTabs [data-baseweb="tab-list"] {
  background: transparent !important;
  border-bottom: 1px solid #23262D;
  padding: 0 !important;
  gap: 24px !important;
  margin-top: 0.6rem;
  margin-bottom: 1.25rem;
}
.stTabs [role="tab"] {
  background: transparent !important;
  border: none !important;
  border-bottom: 2px solid transparent !important;
  border-radius: 0 !important;
  padding: 10px 2px !important;
  height: auto !important;
  margin: 0 0 -1px 0 !important;
}
.stTabs [role="tab"] p {
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 0.82rem !important;
  font-weight: 500 !important;
  color: #7E848F !important;
  letter-spacing: 0.01em;
}
.stTabs [role="tab"]:hover p { color: #D4D4D8 !important; }
.stTabs [role="tab"][aria-selected="true"] {
  border-bottom: 2px solid #FF5722 !important;
}
.stTabs [role="tab"][aria-selected="true"] p {
  color: #F4F4F5 !important;
  font-weight: 600 !important;
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"],
.stTabs .react-aria-SelectionIndicator { display: none !important; }

/* Horizontal KPI telemetry strip */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 12px;
}
.kpi-grid.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.kpi-card {
  background: #16181C;
  border: 1px solid #23262D;
  border-radius: 8px;
  padding: 12px 15px;
}
.kpi-lab {
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: #7E848F;
  margin-bottom: 4px;
}
.kpi-val {
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.25rem;
  font-weight: 600;
  color: #F4F4F5;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.kpi-val.accent { color: #FF5722; }

/* Stage & Dock containers */
div[class*="st-key-shor_stage"],
div[class*="st-key-shor_dock"],
div[class*="st-key-shor_empty"] {
  background: #16181C;
  border: 1px solid #23262D;
  border-radius: 8px;
  padding: 16px 18px;
}
div[class*="st-key-shor_dock"] {
  padding: 12px 16px;
  margin-bottom: 12px;
}
div[class*="st-key-shor_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }

.stage-top {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 6px;
}
.stage-title {
  font-size: 0.92rem;
  font-weight: 600;
  color: #E4E4E7;
}
.stage-meta {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.76rem;
  color: #7E848F;
}
.note {
  color: #8B909A;
  font-size: 0.85rem;
  line-height: 1.45;
}
.note strong { color: #E4E4E7; font-weight: 600; }

/* Outcome banners */
.outcome-ok {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  background: #1A1D22;
  border: 1px solid #2F343D;
  border-left: 3px solid #FF5722;
  border-radius: 6px;
  padding: 12px 16px;
  margin-top: 10px;
}
.outcome-eq {
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.45rem;
  font-weight: 700;
  color: #F4F4F5;
  letter-spacing: -0.02em;
}
.outcome-eq span { color: #FF5722; }
.outcome-steps {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.78rem;
  color: #9CA3AF;
}
.outcome-warn {
  background: #1E1B16;
  border: 1px solid #3D3220;
  border-left: 3px solid #EAB308;
  border-radius: 6px;
  padding: 10px 14px;
  margin-top: 10px;
  font-size: 0.85rem;
  color: #FDE68A;
}

/* Linear meter for Screen 5 */
.meter-wrap { margin: 8px 0 12px 0; }
.meter-track {
  height: 6px;
  background: #23262D;
  border-radius: 3px;
  overflow: hidden;
}
.meter-fill {
  height: 100%;
  background: #FF5722;
  border-radius: 3px;
}

/* Primary action buttons: crisp high-contrast white -> orange on hover */
div.stButton > button {
  background: #F4F4F5;
  color: #0E0F11 !important;
  border: 1px solid #F4F4F5;
  border-radius: 6px;
  padding: 0.48rem 1rem;
  transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease;
}
div.stButton > button p {
  font-weight: 600;
  font-size: 0.84rem;
  color: #0E0F11 !important;
}
div.stButton > button:hover {
  background: #FF5722;
  border-color: #FF5722;
}
div.stButton > button:hover p { color: #FFFFFF !important; }

/* Secondary buttons: Reset & Phase nudges */
div.st-key-shor_reset button,
div[class*="st-key-shor_nudge"] button,
div.st-key-shor_snap button {
  background: #1B1E24;
  border: 1px solid #2C3039;
}
div.st-key-shor_reset button p,
div[class*="st-key-shor_nudge"] button p,
div.st-key-shor_snap button p {
  color: #D4D4D8 !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 0.8rem !important;
}
div.st-key-shor_reset button:hover,
div[class*="st-key-shor_nudge"] button:hover,
div.st-key-shor_snap button:hover {
  background: #262A33;
  border-color: #3E4452;
}
div.st-key-shor_reset button:hover p,
div[class*="st-key-shor_nudge"] button:hover p,
div.st-key-shor_snap button:hover p { color: #FFFFFF !important; }

/* Toggle label */
div[data-testid="stCheckbox"] label p {
  text-transform: none !important;
  letter-spacing: 0 !important;
  font-size: 0.84rem !important;
  color: #D4D4D8 !important;
}

/* Expander & Footer */
div[data-testid="stExpander"] details {
  background: #131518;
  border: 1px solid #23262D;
  border-radius: 8px;
  margin-top: 10px;
}
div[data-testid="stExpander"] summary p {
  color: #D4D4D8 !important;
  font-size: 0.85rem;
  font-weight: 500;
}
div[data-testid="stExpander"] div[data-testid="stMarkdownContainer"] p {
  color: #9CA3AF;
  font-size: 0.86rem;
  line-height: 1.55;
}
.stCaption, [data-testid="stCaptionContainer"] p {
  color: #646A75 !important;
  font-size: 0.76rem;
  margin-top: 0.75rem;
}

@media (max-width: 768px) {
  .kpi-grid, .kpi-grid.cols-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------- helpers: maths ----------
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


def validate_n(N):
    """Return an error message if N is not an odd composite with >=2 distinct prime factors."""
    if N % 2 == 0:
        return f"{N} is even, so 2 is already a factor. Try an odd composite like 15, 21, 33 or 35."
    factors = set()
    d, temp = 3, N
    while d * d <= temp:
        while temp % d == 0:
            factors.add(d)
            temp //= d
        d += 2
    if temp > 1:
        factors.add(temp)
    if len(factors) == 1:
        p = next(iter(factors))
        if p == N:
            return f"{N} is prime, so there is nothing to factor. Try 15, 21, 33 or 35."
        return (
            f"{N} is a power of {p}. That case is easy classically (take roots). "
            "Pick a number with two different prime factors, like 15, 21, 33 or 35."
        )
    return None


def qft_probs(comb, Q):
    """Probabilities after the QFT of a uniform superposition over `comb`."""
    psi = np.zeros(Q, dtype=complex)
    psi[comb] = 1 / math.sqrt(len(comb))
    amp = np.fft.fft(psi) / math.sqrt(Q)  # same magnitudes as the QFT
    p = np.abs(amp) ** 2
    return p / p.sum()


def recover_period(k, Q, N, a):
    """Continued fractions: k/Q ~ s/r  ->  candidate r (denominator)."""
    if k == 0:
        return None, "k = 0 gives 0/Q, which says nothing about r. Press Measure k again."
    frac = Fraction(k, Q).limit_denominator(N)
    r0 = frac.denominator
    for mult in range(1, N + 1):
        r = r0 * mult
        if r > N:
            break
        if pow(a, r, N) == 1:
            extra = "" if mult == 1 else f" (fraction gave {r0}; its multiple {r} works)"
            return r, f"period r = {r}{extra}"
    return None, f"k/Q ≈ {frac}, but no multiple of {r0} satisfies aʳ ≡ 1 (mod N). Press Measure k again."


# ---------- helpers: UI ----------
def box(key):
    """Keyed container (styled by CSS). Falls back to a bordered one on old Streamlit."""
    try:
        return st.container(key=key)
    except TypeError:
        return st.container(border=True)


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def kpi_strip(items, cols=4):
    cls = "kpi-grid cols-3" if cols == 3 else "kpi-grid"
    cards = []
    for item in items:
        label, value = item[0], item[1]
        accent = item[2] if len(item) > 2 else False
        v_cls = "kpi-val accent" if accent else "kpi-val"
        cards.append(
            f"<div class='kpi-card'>"
            f"<div class='kpi-lab'>{label}</div>"
            f"<div class='{v_cls}'>{value}</div>"
            f"</div>"
        )
    html(f"<div class='{cls}'>{''.join(cards)}</div>")


def stage_header(title, meta=""):
    html(
        f"<div class='stage-top'>"
        f"<div class='stage-title'>{title}</div>"
        f"<div class='stage-meta'>{meta}</div>"
        f"</div>"
    )


def note(text):
    html(f"<div class='note'>{text}</div>")


PLOT_CFG = {"displayModeBar": False}


def style(fig, height, xt, yt):
    fig.update_layout(
        height=height,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="JetBrains Mono, monospace", size=11, color="#8B909A"),
        margin=dict(l=52, r=14, t=12, b=42),
        showlegend=False,
        bargap=0.22,
    )
    fig.update_xaxes(
        title=xt,
        title_font=dict(color="#7E848F", size=11),
        showgrid=False,
        linecolor="#262930",
        tickcolor="#262930",
        ticks="outside",
        zeroline=False,
    )
    fig.update_yaxes(
        title=yt,
        title_font=dict(color="#7E848F", size=11),
        showgrid=True,
        gridcolor="#1E2128",
        linecolor="#262930",
        tickcolor="#262930",
        ticks="outside",
        zeroline=False,
    )
    return fig


def not_ready(key):
    with box(key):
        c1, c2 = st.columns([3.2, 1.2], vertical_alignment="center")
        with c1:
            stage_header("Register 2 has not been measured yet")
            note("Go to <strong>02 Comb</strong> to collapse register 1, or run the measurement directly from here.")
        with c2:
            st.button(
                "Measure register 2",
                key=f"{key}_btn",
                on_click=measure_reg2,
                args=(r_true,),
                use_container_width=True,
            )


# ---------- callbacks ----------
def reset_all():
    for k in [k for k in st.session_state.keys() if str(k).startswith("shor_")]:
        del st.session_state[k]


def measure_reg2(r):
    st.session_state["shor_x0"] = int(np.random.randint(0, r))
    st.session_state.pop("shor_k", None)
    st.session_state["shor_khist"] = []


def measure_k(p):
    k = int(np.random.choice(len(p), p=p))
    st.session_state["shor_k"] = k
    st.session_state["shor_khist"] = st.session_state.get("shor_khist", []) + [k]


def set_k(v, Q):
    st.session_state["shor_kslider"] = int(v) % Q


def nudge(d, Q):
    st.session_state["shor_kslider"] = (st.session_state.get("shor_kslider", 0) + d) % Q


# ---------- top command bar ----------
t_col, n_col, a_col, r_col = st.columns([4.4, 1.35, 1.35, 0.85], vertical_alignment="bottom")
with t_col:
    html(
        "<div class='hdr-title'>Shor's Algorithm</div>"
        "<div class='hdr-sub'>PERIOD FINDING FOR f(x) = a^x mod N</div>"
    )
with n_col:
    N = int(
        st.number_input(
            "Number N", min_value=15, max_value=45, value=15, step=2, key="shor_N"
        )
    )

n_err = validate_n(N)
if n_err:
    with r_col:
        st.button("Reset", key="shor_reset", on_click=reset_all, use_container_width=True)
    st.warning(n_err)
    st.stop()

with a_col:
    choices = [x for x in range(2, N) if math.gcd(x, N) == 1]
    default_a = 7 if N == 15 else 2
    a = st.selectbox("Base a", choices, index=choices.index(default_a), key="shor_a")
with r_col:
    st.button("Reset", key="shor_reset", on_click=reset_all, use_container_width=True)

r_true = period(a, N)
Q = q_size(N)

# Reset stored measurements when N or a changes
if st.session_state.get("shor_params") != (N, a):
    st.session_state["shor_params"] = (N, a)
    for key in ("shor_x0", "shor_k", "shor_khist", "shor_kslider"):
        st.session_state.pop(key, None)

measured = "shor_x0" in st.session_state
if measured:
    x0 = st.session_state["shor_x0"]
    comb = np.arange(x0, Q, r_true)
    probs = qft_probs(comb, Q)
    spike_mask = probs > 0.5 * probs.max()
    spikes = np.where(spike_mask)[0]

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["01 Sequence", "02 Comb", "03 QFT", "04 Factor N", "05 Interference"]
)

# ======================= Screen 1 =======================
with tab1:
    show_r_state = st.session_state.get("shor_showr", False)
    kpi_strip([
        ("Function", f"{a}<sup>x</sup> mod {N}"),
        ("Period r", r_true if show_r_state else "?", show_r_state),
        ("Classical steps", f"~{r_true}" if show_r_state else "?"),
        ("RSA-2048 steps", "~2<sup>2048</sup>"),
    ])

    with box("shor_dock_1"):
        c1, c2 = st.columns([3.5, 1.1], vertical_alignment="center")
        with c1:
            note("Count the bars until the sequence repeats, then toggle <strong>Show period r</strong> to verify.")
        with c2:
            show_r = st.toggle("Show period r", key="shor_showr")

    with box("shor_stage_1"):
        stage_header("Modular Exponentiation", f"N = {N} / a = {a}")
        xs = np.arange(0, 3 * r_true + 4)
        fx = [pow(a, int(x), N) for x in xs]
        colors = [ACCENT if (x // r_true) % 2 == 0 else PRIMARY_BAR for x in xs] if show_r else PRIMARY_BAR
        fig1 = go.Figure(go.Bar(x=xs, y=fx, marker_color=colors))
        style(fig1, 360, "x", f"{a}^x mod {N}")
        if show_r:
            top = max(fx) * 1.12
            x_lo, x_hi = -0.4, r_true - 0.6
            fig1.add_shape(type="line", x0=x_lo, x1=x_hi, y0=top, y1=top, line=dict(color=ACCENT, width=2))
            for xe in (x_lo, x_hi):
                fig1.add_shape(
                    type="line", x0=xe, x1=xe, y0=top - max(fx) * 0.04, y1=top + max(fx) * 0.04,
                    line=dict(color=ACCENT, width=2),
                )
            fig1.add_annotation(
                x=(r_true - 1) / 2, y=top, text=f"<b>r = {r_true}</b>",
                showarrow=False, yshift=14, font=dict(size=13, color=ACCENT),
            )
            fig1.update_yaxes(range=[0, max(fx) * 1.32])
        st.plotly_chart(fig1, config=PLOT_CFG, key="shor_fig1")

    with st.expander("What's going on?"):
        st.markdown(
            f"The values of {a}ˣ mod {N} repeat every r steps. If you know r, a couple of gcd "
            f"calculations give you the factors of {N}. A classical computer finds r by stepping "
            "through the sequence, which is hopeless for a 2048-bit RSA number. "
            "Shor's algorithm finds r with a quantum Fourier transform instead."
        )

# ======================= Screen 2 =======================
with tab2:
    if measured:
        kpi_strip([
            ("Register 1 size Q", Q),
            ("Register 2 read", pow(a, int(x0), N), True),
            ("Comb start x0", x0),
            ("Surviving values", f"{len(comb)} (step {r_true})"),
        ])
    else:
        kpi_strip([
            ("Register 1 size Q", Q),
            ("Register 2 read", "--"),
            ("Comb start x0", "--"),
            ("Surviving values", f"{Q} (all x)"),
        ])

    with box("shor_dock_2"):
        c1, c2 = st.columns([1.3, 3.3], vertical_alignment="center")
        with c1:
            st.button(
                "Measure register 2",
                key="shor_measure2",
                on_click=measure_reg2,
                args=(r_true,),
                use_container_width=True,
            )
        with c2:
            if measured:
                note(
                    f"Only <strong>x = {', '.join(map(str, comb[:7]))}, ...</strong> remain in register 1, "
                    f"spaced every <strong>r = {r_true}</strong> steps."
                )
            else:
                note("Register 1 currently holds every integer from 0 to Q - 1 in equal superposition.")

    with box("shor_stage_2"):
        show = min(Q, 64)
        stage_header("Register 1 State", f"FIRST {show} OF {Q} STATES")
        xs2 = np.arange(show)
        fig2 = go.Figure()
        if measured:
            present = np.isin(xs2, comb)
            fig2.add_trace(go.Bar(x=xs2, y=np.ones(show), width=0.76, marker_color=GHOST_BAR))
            fig2.add_trace(go.Bar(x=xs2[present], y=np.ones(present.sum()), width=0.76, marker_color=ACCENT))
            fig2.update_layout(barmode="overlay")
        else:
            fig2.add_trace(go.Bar(x=xs2, y=np.ones(show), width=0.76, marker_color=MUTED_BAR))
        style(fig2, 310, f"x (first {show} of {Q})", "amplitude")
        fig2.update_yaxes(range=[0, 1.15], showticklabels=False, showgrid=False)
        st.plotly_chart(fig2, config=PLOT_CFG, key="shor_fig2")

    with st.expander("What's going on?"):
        st.markdown(
            "Register 1 starts with every x in it at once, and register 2 holds f(x). "
            "Reading register 2 gives one value, and register 1 keeps only the x's that "
            "produce that value: x₀, x₀ + r, x₀ + 2r, … That evenly spaced pattern is the comb."
        )

# ======================= Screen 3 =======================
with tab3:
    if not measured:
        not_ready("shor_empty_3")
    else:
        kpi_strip([
            ("Register size Q", Q),
            ("True period r", r_true),
            ("Spacing Q / r", f"{Q / r_true:.2f}", True),
            ("Spikes found", len(spikes)),
        ])

        with box("shor_dock_3"):
            c1, c2 = st.columns([3.3, 1.3], vertical_alignment="center")
            with c1:
                if Q % r_true == 0:
                    note("r divides Q evenly, so every probability spike lands cleanly on an integer k.")
                else:
                    note("r does not divide Q evenly, so each spike leaks slightly into neighbouring k values.")
            with c2:
                marks = st.toggle("Show multiples of Q/r", key="shor_marks")

        with box("shor_stage_3"):
            spike_str = ", ".join(map(str, spikes[:8])) + (" ..." if len(spikes) > 8 else "")
            stage_header("QFT Probability Distribution", f"SPIKES AT k = {spike_str}")
            bar_colors = [ACCENT if s else MUTED_BAR for s in spike_mask]
            fig3 = go.Figure(go.Bar(x=np.arange(Q), y=probs, marker_color=bar_colors))
            style(fig3, 360, "k (QFT output)", "probability")
            if marks:
                for m in range(r_true):
                    fig3.add_vline(x=m * Q / r_true, line=dict(color="#525866", dash="dash", width=1))
            st.plotly_chart(fig3, config=PLOT_CFG, key="shor_fig3")

        with st.expander("What's going on?"):
            st.markdown(
                f"The QFT turns a comb with spacing r = {r_true} into spikes with spacing "
                f"Q/r = {Q / r_true:.2f}. It doesn't matter where the comb started (x₀): "
                "the spikes always land in the same places, so they carry the period and nothing else."
            )

# ======================= Screen 4 =======================
with tab4:
    if not measured:
        not_ready("shor_empty_4")
    else:
        hist = st.session_state.get("shor_khist", [])
        k_val = st.session_state.get("shor_k", None)
        frac_str, r_str, outcome, gcd_line = "--", "--", None, ""

        if k_val is not None:
            if k_val != 0:
                frac = Fraction(k_val, Q).limit_denominator(N)
                frac_str = f"{frac.numerator}/{frac.denominator}"
            r_rec, msg = recover_period(k_val, Q, N, a)
            if r_rec is None:
                outcome = ("warn", msg)
            else:
                r_str = str(r_rec)
                if r_rec % 2 == 1:
                    outcome = ("warn", f"r = {r_rec} is odd, so it cannot split {N}. Pick another base a.")
                elif pow(a, r_rec // 2, N) == N - 1:
                    outcome = ("warn", f"a^(r/2) ≡ -1 (mod {N}) only gives trivial factors. Pick another base a.")
                else:
                    h = pow(a, r_rec // 2, N)
                    f1, f2 = math.gcd(h - 1, N), math.gcd(h + 1, N)
                    gcd_line = f"a^(r/2) mod N = {h}  |  gcd({h}-1, {N}) = {f1}  |  gcd({h}+1, {N}) = {f2}"
                    outcome = ("ok", (f1, f2))

        kpi_strip([
            ("Samples taken", len(hist)),
            ("Measured k", k_val if k_val is not None else "--", k_val is not None),
            ("Closest s / r", frac_str),
            ("Recovered r", r_str),
        ])

        with box("shor_dock_4"):
            c1, c2 = st.columns([1.2, 3.4], vertical_alignment="center")
            with c1:
                st.button(
                    "Measure k",
                    key="shor_measurek",
                    on_click=measure_k,
                    args=(probs,),
                    use_container_width=True,
                )
            with c2:
                if k_val is not None:
                    note(f"Sampled <strong>k = {k_val}</strong> from Q = {Q} (ratio <strong>{k_val}/{Q}</strong>).")
                else:
                    note("Press <strong>Measure k</strong> to sample a single outcome from the QFT probability distribution.")

            if outcome:
                kind, payload = outcome
                if kind == "ok":
                    f1, f2 = payload
                    html(
                        "<div class='outcome-ok'>"
                        f"<div class='outcome-eq'>{N} = <span>{f1}</span> x <span>{f2}</span></div>"
                        f"<div class='outcome-steps'>{gcd_line}</div>"
                        "</div>"
                    )
                else:
                    html(f"<div class='outcome-warn'>{payload}</div>")

        with box("shor_stage_4"):
            stage_header("Measurement Sampling", f"HISTORY: {len(hist)} DRAWS")
            fig4 = go.Figure(go.Bar(x=np.arange(Q), y=probs, marker_color=MUTED_BAR))
            if hist:
                hy = [probs[h] for h in hist]
                fig4.add_trace(
                    go.Scatter(
                        x=hist[:-1], y=hy[:-1], mode="markers",
                        marker=dict(symbol="triangle-down", size=10, color="#7E848F"),
                    )
                )
                fig4.add_trace(
                    go.Scatter(
                        x=[hist[-1]], y=[hy[-1]], mode="markers",
                        marker=dict(
                            symbol="triangle-down", size=16, color=ACCENT,
                            line=dict(color="#F4F4F5", width=1.5),
                        ),
                    )
                )
            style(fig4, 315, "k", "probability")
            fig4.update_yaxes(range=[0, probs.max() * 1.25])
            st.plotly_chart(fig4, config=PLOT_CFG, key="shor_fig4")

        with st.expander("What's going on?"):
            st.markdown(
                "Measuring gives one k, usually on a spike. Then k/Q is close to a fraction s/r, "
                "and continued fractions find that fraction, so the denominator gives r. "
                "With an even r, gcd(a^(r/2) ± 1, N) gives the factors. "
                "If k lands on 0 or the fraction reduces too far, you just measure again."
            )

# ======================= Screen 5 =======================
with tab5:
    if not measured:
        not_ready("shor_empty_5")
    else:
        default_k = int(round(Q / r_true)) % Q
        if "shor_kslider" not in st.session_state:
            st.session_state["shor_kslider"] = default_k

        k_sel = st.session_state["shor_kslider"]
        angles = 2 * np.pi * comb * k_sel / Q
        steps = np.exp(1j * angles) / len(comb)
        path = np.concatenate([[0], np.cumsum(steps)])
        length = abs(path[-1])

        kpi_strip(
            [
                ("Selected k", k_sel, True),
                ("Resultant length", f"{length:.3f}"),
                ("Probability P(k)", f"{probs[k_sel]:.4f}"),
            ],
            cols=3,
        )

        left, right = st.columns([1.2, 1.0], gap="medium")
        with left:
            with box("shor_stage_5"):
                stage_header("Phasor Interference", f"ANGLE STEP = 2pi * r * {k_sel} / {Q}")
                t = np.linspace(0, 2 * np.pi, 200)
                fig5 = go.Figure()
                fig5.add_trace(
                    go.Scatter(
                        x=np.cos(t), y=np.sin(t), mode="lines",
                        line=dict(color="#282C34", width=1.2, dash="dot"),
                    )
                )
                fig5.add_trace(
                    go.Scatter(
                        x=path.real, y=path.imag, mode="lines+markers",
                        marker=dict(size=4, color=PRIMARY_BAR),
                        line=dict(color=PRIMARY_BAR, width=1.8),
                    )
                )
                fig5.add_annotation(
                    x=path[-1].real, y=path[-1].imag, ax=0, ay=0,
                    xref="x", yref="y", axref="x", ayref="y",
                    showarrow=True, arrowhead=3, arrowsize=1.2,
                    arrowwidth=3.5, arrowcolor=ACCENT, text="",
                )
                style(fig5, 415, "", "")
                fig5.update_xaxes(
                    range=[-1.12, 1.12], showline=False, ticks="",
                    zeroline=True, zerolinecolor="#23262D", showticklabels=False,
                )
                fig5.update_yaxes(
                    range=[-1.12, 1.12], showline=False, ticks="",
                    scaleanchor="x", scaleratio=1, zeroline=True,
                    zerolinecolor="#23262D", showticklabels=False, showgrid=False,
                )
                fig5.update_layout(margin=dict(l=8, r=8, t=8, b=8))
                st.plotly_chart(fig5, config=PLOT_CFG, key="shor_fig5")

        with right:
            with box("shor_dock_5"):
                stage_header("Scrub k", f"0 TO {Q - 1}")
                st.slider("k", 0, Q - 1, key="shor_kslider", label_visibility="collapsed")
                b1, b2, b3 = st.columns(3)
                with b1:
                    st.button("-1", key="shor_nudge_m", on_click=nudge, args=(-1, Q), use_container_width=True)
                with b2:
                    st.button("Spike", key="shor_snap", on_click=set_k, args=(default_k, Q), use_container_width=True)
                with b3:
                    st.button("+1", key="shor_nudge_p", on_click=nudge, args=(1, Q), use_container_width=True)

                html(
                    "<div class='meter-wrap'>"
                    "<div class='meter-track'>"
                    f"<div class='meter-fill' style='width:{length * 100:.1f}%'></div>"
                    "</div></div>"
                )
                note(f"Try <strong>k = {default_k}</strong>, then <strong>{(default_k + 3) % Q}</strong>. Probability scales with length².")

            with box("shor_stage_5mini"):
                stage_header("Spectrum Position", f"k = {k_sel}")
                mini = go.Figure(go.Bar(x=np.arange(Q), y=probs, marker_color=MUTED_BAR))
                mini.add_vline(x=k_sel, line=dict(color=ACCENT, width=2))
                style(mini, 195, "k", "")
                mini.update_layout(margin=dict(l=8, r=8, t=6, b=32))
                mini.update_yaxes(showticklabels=False, showgrid=False)
                st.plotly_chart(mini, config=PLOT_CFG, key="shor_fig5mini")

        with st.expander("What are these arrows?"):
            st.markdown(
                "Each value in the comb adds one small arrow, turned by an angle of 2π·x·k/Q. "
                "They are placed head to tail (white), and the orange arrow is where you end up. "
                "On a multiple of Q/r every arrow points the same way, so the orange arrow is long. "
                "Anywhere else the arrows wind around the circle and cancel out. "
                "Shor's algorithm works because of this interference, not because it tries every answer at once."
            )

# ---------- footer ----------
st.caption(
    "Probabilities are computed classically with NumPy's FFT for a small N. "
    "They match what an ideal quantum computer would give. No quantum hardware is used here."
)

if os.path.exists("assets/shor_qiskit_histogram.png"):
    with st.expander("Compare with a Qiskit circuit simulation (N = 15, a = 7)"):
        st.image(
            "assets/shor_qiskit_histogram.png",
            caption="Qiskit Aer simulation of the Shor circuit for N=15, a=7: spikes at 0, 64, 128, 192.",
        )
