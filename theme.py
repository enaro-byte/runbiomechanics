"""Identité visuelle de RunBiomechanics : couleurs, CSS et mise en forme des graphiques."""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

BG = "#080F17"
PANEL = "#111D29"
PANEL_2 = "#142331"
LINE = "#233746"
TEXT = "#F0F5F8"
MUTED = "#8FA3B5"
TEAL = "#20DCC3"
BLUE = "#4D9DE0"
AMBER = "#F0B45A"
VIOLET = "#A78BFA"
PINK = "#F1789B"

PALETTE = [TEAL, BLUE, VIOLET, AMBER, PINK]


CSS = f"""
<style>
    .stApp {{ background: {BG}; color: {TEXT}; }}
    .block-container {{ max-width: 1280px; padding: 2rem 1.5rem 4rem; }}

    h1, h2, h3, h4 {{ color: {TEXT} !important; letter-spacing: -0.3px; }}
    h3 {{ margin-top: 1.6rem; font-size: 1.25rem; }}

    [data-testid="stCaptionContainer"], .stCaption {{ color: {MUTED} !important; }}

    section[data-testid="stSidebar"] {{ background: #0B141E; border-right: 1px solid {LINE}; }}

    /* Cartes métriques */
    [data-testid="stMetric"] {{
        background: linear-gradient(160deg, {PANEL}, {PANEL_2});
        border: 1px solid {LINE};
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 6px 24px rgba(0,0,0,0.25);
    }}
    [data-testid="stMetricLabel"] p {{ color: {MUTED} !important; font-size: 0.82rem; }}
    [data-testid="stMetricValue"] {{ color: {TEXT} !important; font-weight: 700; }}

    /* Onglets */
    .stTabs [data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid {LINE}; flex-wrap: wrap; }}
    .stTabs [data-baseweb="tab"] {{
        color: {MUTED}; font-weight: 600; border-radius: 10px 10px 0 0; padding: 10px 14px;
    }}
    .stTabs [aria-selected="true"] {{ color: {TEAL} !important; background: {PANEL}; }}
    .stTabs [data-baseweb="tab-highlight"] {{ background: {TEAL}; }}

    /* Boutons */
    .stButton > button, .stDownloadButton > button {{
        background: {TEAL}; color: #08131B; border: none; border-radius: 10px; font-weight: 700;
    }}
    .stButton > button:hover {{ background: #61EAD8; color: #08131B; }}

    /* Encadrés et tableaux */
    [data-testid="stAlert"] {{ border-radius: 12px; }}
    [data-testid="stDataFrame"], [data-testid="stExpander"] {{
        border: 1px solid {LINE} !important; border-radius: 12px;
    }}
    hr {{ border-color: {LINE}; }}

    /* Bandeau d'accueil */
    .rb-hero {{
        padding: 26px 30px;
        background: radial-gradient(circle at 85% 20%, #12333A 0%, {PANEL} 55%, #0E1C28 100%);
        border: 1px solid #284353; border-radius: 18px; margin-bottom: 22px;
        box-shadow: 0 10px 40px rgba(32,220,195,0.06);
    }}
    .rb-kicker {{ color: {TEAL}; font-size: 12px; font-weight: 700; letter-spacing: 3px; }}
    .rb-title {{ font-size: 36px; font-weight: 800; color: {TEXT}; letter-spacing: -1px; margin: 6px 0; }}
    .rb-title span {{ color: {TEAL}; }}
    .rb-sub {{ color: #A6B8C7; font-size: 16px; }}

    /* Petites étiquettes */
    .rb-chip {{
        display: inline-block; font-size: 12px; color: {TEAL};
        border: 1px solid #20DCC355; border-radius: 999px; padding: 3px 10px; margin: 4px 4px 0 0;
    }}

    /* Mobile */
    @media (max-width: 640px) {{
        .block-container {{ padding: 1rem 0.8rem 3rem; }}
        .rb-title {{ font-size: 26px; }}
        .rb-hero {{ padding: 18px; }}
        [data-testid="stMetricValue"] {{ font-size: 1.4rem; }}
    }}
</style>
"""


def apply_theme() -> None:
    """Injecte le CSS et configure les couleurs par défaut des graphiques Plotly."""
    st.markdown(CSS, unsafe_allow_html=True)
    px.defaults.template = "plotly_dark"
    px.defaults.color_discrete_sequence = PALETTE


def style_figure(fig: go.Figure, height: int = 340) -> go.Figure:
    """Applique le style commun à un graphique Plotly."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, family="Manrope, Arial, sans-serif"),
        legend=dict(font=dict(color=MUTED), orientation="h", y=-0.2),
        margin=dict(l=10, r=10, t=20, b=10),
        height=height,
        hovermode="x unified",
    )
    fig.update_xaxes(gridcolor=LINE, tickfont=dict(color=MUTED), title_font=dict(color=TEXT))
    fig.update_yaxes(gridcolor=LINE, tickfont=dict(color=MUTED), title_font=dict(color=TEXT))
    return fig


def hero(title: str, subtitle: str) -> None:
    """Bandeau d'en-tête."""
    st.markdown(
        f"""
        <div class="rb-hero">
            <div class="rb-kicker">RUNNING PERFORMANCE LAB</div>
            <div class="rb-title">{title}<span>.</span></div>
            <div class="rb-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def install_app_hints() -> None:
    """Demande au navigateur de traiter l'app comme une application installable (manifest + icônes).

    Best effort : le navigateur peut ignorer ces balises selon l'hébergement.
    L'installation sur téléphone reste possible via « Ajouter à l'écran d'accueil ».
    """
    components.html(
        """
        <script>
        try {
          const head = window.parent.document.head;
          const base = window.parent.location.origin;
          const add = (tag, attrs) => {
            if (head.querySelector(`${tag}[data-rb="1"]`)) return;
            const el = document.createElement(tag);
            el.setAttribute("data-rb", "1");
            Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v));
            head.appendChild(el);
          };
          add("link", {rel: "manifest", href: base + "/app/static/manifest.json"});
          add("link", {rel: "apple-touch-icon", href: base + "/app/static/icons/icon-192.png"});
          add("meta", {name: "theme-color", content: "#080F17"});
          add("meta", {name: "apple-mobile-web-app-capable", content: "yes"});
          add("meta", {name: "apple-mobile-web-app-title", content: "RunBiomechanics"});
        } catch (e) {
          // Accès au document parent refusé : on ignore, l'app reste utilisable.
        }
        </script>
        """,
        height=0,
    )
