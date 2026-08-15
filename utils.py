"""
utils.py — Shared utility functions for SafeSpace AI.
"""
from __future__ import annotations
import streamlit as st

# ── Colour palette ─────────────────────────────────────────────────────────────
PALETTE = {
    "bg": "#ffffff",
    "surface": "#f0f4f8",
    "surface2": "#e8f0fe",
    "border": "#d1dce8",
    "text": "#1a2433",
    "muted": "#4a6080",
    "accent": "#2563eb",
    "accent_light": "#dbeafe",
    "teal": "#0f766e",
    "teal_light": "#ccfbf1",
    "slate": "#334155",
    "green": "#16a34a",
    "yellow": "#ca8a04",
    "orange": "#ea580c",
    "red": "#dc2626",
    "red_light": "#fee2e2",
}

LEVEL_COLOURS = {
    1: ("#16a34a", "#dcfce7"),  # (fg, bg)
    2: ("#ca8a04", "#fef9c3"),
    3: ("#ea580c", "#ffedd5"),
    4: ("#dc2626", "#fee2e2"),
}

LEVEL_LABELS = {
    1: "🟢 Level 1 — Lower Current Concern",
    2: "🟡 Level 2 — Moderate Concern",
    3: "🟠 Level 3 — High Concern",
    4: "🔴 Level 4 — Immediate Safety Concern",
}


def render_css() -> None:
    """Inject global CSS into the Streamlit app."""
    st.markdown(
        f"""
        <style>
        /* ── Global ── */
        html, body, [class*="css"] {{
            font-family: -apple-system, "Segoe UI", system-ui, sans-serif;
            color: {PALETTE['text']};
        }}
        .stApp {{
            background-color: {PALETTE['bg']};
        }}
        /* ── Header ── */
        .ss-header {{
            background: linear-gradient(135deg, #1e3a5f 0%, #1d4ed8 100%);
            padding: 1.25rem 2rem;
            border-radius: 0 0 1rem 1rem;
            margin-bottom: 1.5rem;
        }}
        .ss-header h1 {{
            color: #ffffff;
            margin: 0;
            font-size: 1.6rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }}
        .ss-header p {{
            color: #bfdbfe;
            margin: 0.25rem 0 0;
            font-size: 0.9rem;
        }}
        /* ── Progress bar ── */
        .ss-progress {{
            display: flex;
            gap: 0.35rem;
            margin-bottom: 1.5rem;
            align-items: center;
        }}
        .ss-step {{
            flex: 1;
            height: 6px;
            border-radius: 3px;
            background: {PALETTE['border']};
        }}
        .ss-step.active {{
            background: {PALETTE['accent']};
        }}
        .ss-step.done {{
            background: {PALETTE['teal']};
        }}
        /* ── Cards ── */
        .ss-card {{
            background: {PALETTE['surface']};
            border: 1px solid {PALETTE['border']};
            border-radius: 0.75rem;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
        }}
        .ss-card-title {{
            font-size: 1.05rem;
            font-weight: 600;
            color: {PALETTE['slate']};
            margin-bottom: 0.5rem;
        }}
        /* ── Alert cards ── */
        .ss-alert-critical {{
            background: {PALETTE['red_light']};
            border: 2px solid {PALETTE['red']};
            border-radius: 0.75rem;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
        }}
        .ss-alert-info {{
            background: {PALETTE['accent_light']};
            border: 1px solid {PALETTE['accent']};
            border-radius: 0.75rem;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
        }}
        /* ── Risk gauge ── */
        .ss-risk-bar {{
            width: 100%;
            height: 18px;
            border-radius: 9px;
            background: linear-gradient(to right, #16a34a 0%, #ca8a04 33%, #ea580c 66%, #dc2626 100%);
            position: relative;
            margin: 0.75rem 0;
        }}
        .ss-risk-needle {{
            position: absolute;
            top: -6px;
            width: 6px;
            height: 30px;
            background: {PALETTE['text']};
            border-radius: 3px;
            transform: translateX(-50%);
            transition: left 0.6s ease;
        }}
        /* ── Symptom chips ── */
        .ss-chip-selected {{
            display: inline-block;
            background: {PALETTE['accent']};
            color: #fff;
            padding: 0.3rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.82rem;
            margin: 0.2rem;
            font-weight: 500;
        }}
        .ss-chip-unselected {{
            display: inline-block;
            background: {PALETTE['surface']};
            color: {PALETTE['slate']};
            border: 1px solid {PALETTE['border']};
            padding: 0.3rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.82rem;
            margin: 0.2rem;
        }}
        /* ── Formulation box ── */
        .ss-4p-box {{
            border-left: 4px solid {PALETTE['accent']};
            background: {PALETTE['surface']};
            border-radius: 0 0.5rem 0.5rem 0;
            padding: 0.75rem 1rem;
            margin-bottom: 0.75rem;
        }}
        .ss-4p-label {{
            font-weight: 700;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {PALETTE['accent']};
            margin-bottom: 0.4rem;
        }}
        /* ── Chat ── */
        .ss-chat-user {{
            background: {PALETTE['accent_light']};
            border-radius: 1rem 1rem 0.25rem 1rem;
            padding: 0.6rem 1rem;
            margin: 0.4rem 0;
            max-width: 80%;
            margin-left: auto;
            font-size: 0.92rem;
        }}
        .ss-chat-bot {{
            background: {PALETTE['surface']};
            border: 1px solid {PALETTE['border']};
            border-radius: 1rem 1rem 1rem 0.25rem;
            padding: 0.6rem 1rem;
            margin: 0.4rem 0;
            max-width: 85%;
            font-size: 0.92rem;
            line-height: 1.55;
        }}
        /* ── Nav buttons ── */
        .stButton > button {{
            border-radius: 0.5rem;
            font-weight: 500;
        }}
        /* ── Phase boxes ── */
        .ss-phase {{
            background: {PALETTE['surface2']};
            border-radius: 0.75rem;
            padding: 1rem 1.25rem;
            margin-bottom: 0.75rem;
            border-left: 4px solid {PALETTE['teal']};
        }}
        .ss-phase-num {{
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {PALETTE['teal']};
        }}
        .ss-disclaimer {{
            font-size: 0.8rem;
            color: {PALETTE['muted']};
            border-top: 1px solid {PALETTE['border']};
            padding-top: 0.75rem;
            margin-top: 1rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="ss-header">
            <h1>🛡 SafeSpace AI</h1>
            <p>Empathetic support and early identification for people experiencing relationship abuse</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_progress(current_step: int, total_steps: int) -> None:
    steps_html = ""
    for i in range(total_steps):
        if i < current_step:
            cls = "ss-step done"
        elif i == current_step:
            cls = "ss-step active"
        else:
            cls = "ss-step"
        steps_html += f'<div class="{cls}"></div>'
    st.markdown(
        f'<div class="ss-progress">{steps_html}</div>',
        unsafe_allow_html=True,
    )


def card(title: str, body: str, style: str = "") -> None:
    st.markdown(
        f'<div class="ss-card" style="{style}">'
        f'<div class="ss-card-title">{title}</div>'
        f'{body}'
        f'</div>',
        unsafe_allow_html=True,
    )


def alert(body: str, critical: bool = False) -> None:
    cls = "ss-alert-critical" if critical else "ss-alert-info"
    st.markdown(f'<div class="{cls}">{body}</div>', unsafe_allow_html=True)


def render_risk_gauge(level: int, score: float) -> None:
    """Render an animated gradient risk gauge."""
    # Needle position: level 1=12%, 2=37%, 3=62%, 4=88%
    positions = {1: 12, 2: 37, 3: 62, 4: 88}
    pos = positions.get(level, 50)
    fg, bg = LEVEL_COLOURS.get(level, ("#666", "#eee"))
    label = LEVEL_LABELS.get(level, "")

    st.markdown(
        f"""
        <div style="padding: 1rem 0;">
            <div style="display:flex; justify-content:space-between;
                        font-size:0.75rem; color:#64748b; margin-bottom:0.3rem;">
                <span>Lower</span><span>Moderate</span><span>High</span><span>Immediate</span>
            </div>
            <div class="ss-risk-bar">
                <div class="ss-risk-needle" style="left:{pos}%;"></div>
            </div>
            <div style="margin-top:0.75rem; display:inline-block;
                        background:{bg}; color:{fg};
                        border:2px solid {fg};
                        padding:0.4rem 1rem; border-radius:0.5rem;
                        font-weight:700; font-size:1rem;">
                {label}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def nav_buttons(
    show_back: bool = True,
    back_label: str = "← Back",
    next_label: str = "Continue →",
    next_disabled: bool = False,
) -> tuple[bool, bool]:
    """
    Render Back / Continue navigation buttons.
    Returns (back_clicked, next_clicked).
    """
    cols = st.columns([1, 4, 1])
    back = False
    nxt = False
    if show_back:
        with cols[0]:
            back = st.button(back_label, key=f"back_{st.session_state.get('current_step',0)}")
    with cols[2]:
        nxt = st.button(
            next_label,
            key=f"next_{st.session_state.get('current_step',0)}",
            disabled=next_disabled,
            type="primary",
        )
    return back, nxt


def section_header(title: str, subtitle: str = "") -> None:
    sub = f"<p style='color:#4a6080;margin:0.2rem 0 0;font-size:0.92rem;'>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f"<h2 style='color:#1a2433;margin-bottom:0.25rem;font-size:1.35rem;'>{title}</h2>{sub}",
        unsafe_allow_html=True,
    )
