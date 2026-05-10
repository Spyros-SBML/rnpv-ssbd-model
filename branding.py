"""
Branding helpers — custom CSS injection και logo header για το rNPV app.

Το `inject_css()` καλείται μία φορά στο top του app.py.
Το `render_logo()` βάζει το SVG logo στο header.
"""
import base64
from pathlib import Path
import streamlit as st


# Color palette (συγχρονισμένο με .streamlit/config.toml)
COLOR_PRIMARY   = "#1F3864"   # Deep navy
COLOR_SECONDARY = "#2E75B6"   # Mid blue
COLOR_ACCENT    = "#E69138"   # Orange (highlight ΔrNPV)
COLOR_BG        = "#FFFFFF"
COLOR_BG_LIGHT  = "#F5F8FB"
COLOR_BORDER    = "#E1E8F0"
COLOR_TEXT      = "#1A1A1A"
COLOR_TEXT_MUTED= "#5A6370"


CUSTOM_CSS = f"""
<style>
/* ───────────── Hide Streamlit default chrome ───────────── */
#MainMenu {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{
    background-color: rgba(255,255,255,0.85);
    backdrop-filter: blur(8px);
}}
.stDeployButton {{ display: none; }}
[data-testid="stToolbar"] {{ visibility: hidden; }}

/* ───────────── Typography ───────────── */
html, body, [class*="css"] {{
    font-family: -apple-system, "Segoe UI", "Inter", Roboto,
                 "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
}}

h1, h2, h3 {{
    color: {COLOR_PRIMARY};
    letter-spacing: -0.3px;
}}
h1 {{ font-weight: 700; }}
h2 {{ font-weight: 650; margin-top: 1.4rem; }}
h3 {{ font-weight: 600; }}

/* Title customization */
.block-container h1:first-of-type {{
    font-size: 2rem !important;
    margin-bottom: 0.2rem;
    padding-bottom: 0;
}}

/* ───────────── KPI metric cards ───────────── */
[data-testid="stMetric"] {{
    background: {COLOR_BG_LIGHT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 10px;
    padding: 16px 20px;
    box-shadow: 0 1px 2px rgba(31, 56, 100, 0.04);
    transition: all 0.2s ease;
}}
[data-testid="stMetric"]:hover {{
    box-shadow: 0 4px 12px rgba(31, 56, 100, 0.08);
    border-color: {COLOR_SECONDARY};
}}
[data-testid="stMetricLabel"] {{
    color: {COLOR_TEXT_MUTED};
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}
[data-testid="stMetricValue"] {{
    color: {COLOR_PRIMARY};
    font-size: 1.85rem !important;
    font-weight: 700;
    margin-top: 4px;
}}

/* ───────────── Sidebar styling ───────────── */
[data-testid="stSidebar"] {{
    background-color: {COLOR_BG_LIGHT};
    border-right: 1px solid {COLOR_BORDER};
}}
[data-testid="stSidebar"] .block-container {{
    padding-top: 1.5rem;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] {{
    border: 1px solid {COLOR_BORDER};
    border-radius: 8px;
    background: {COLOR_BG};
    margin-bottom: 8px;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary {{
    font-weight: 600;
    color: {COLOR_PRIMARY};
}}

/* ───────────── Tabs ───────────── */
.stTabs [data-baseweb="tab-list"] {{
    gap: 4px;
    background: {COLOR_BG_LIGHT};
    padding: 6px;
    border-radius: 10px;
    border: 1px solid {COLOR_BORDER};
}}
.stTabs [data-baseweb="tab"] {{
    border-radius: 7px;
    padding: 10px 18px;
    font-weight: 500;
    color: {COLOR_TEXT_MUTED};
    transition: all 0.15s ease;
}}
.stTabs [data-baseweb="tab"]:hover {{
    background: rgba(31, 56, 100, 0.06);
    color: {COLOR_PRIMARY};
}}
.stTabs [aria-selected="true"] {{
    background: {COLOR_BG} !important;
    color: {COLOR_PRIMARY} !important;
    box-shadow: 0 1px 3px rgba(31, 56, 100, 0.10);
    font-weight: 600;
}}

/* ───────────── Buttons ───────────── */
.stButton > button {{
    border-radius: 8px;
    font-weight: 500;
    transition: all 0.15s ease;
    border: 1px solid {COLOR_BORDER};
}}
.stButton > button:hover {{
    border-color: {COLOR_SECONDARY};
    color: {COLOR_PRIMARY};
    box-shadow: 0 2px 6px rgba(31, 56, 100, 0.08);
    transform: translateY(-1px);
}}
.stButton > button:active {{
    transform: translateY(0);
}}
[data-testid="stDownloadButton"] > button {{
    background: {COLOR_PRIMARY};
    color: white;
    border: none;
}}
[data-testid="stDownloadButton"] > button:hover {{
    background: {COLOR_SECONDARY};
    color: white;
}}

/* ───────────── Sliders ───────────── */
.stSlider [data-baseweb="slider"] [role="slider"] {{
    background: {COLOR_PRIMARY};
    border: 2px solid white;
    box-shadow: 0 1px 3px rgba(0,0,0,0.15);
}}

/* ───────────── DataFrames / tables ───────────── */
.stDataFrame {{
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid {COLOR_BORDER};
}}
[data-testid="stDataFrame"] thead th {{
    background-color: {COLOR_PRIMARY} !important;
    color: white !important;
    font-weight: 600;
}}

/* ───────────── Dividers ───────────── */
hr {{
    border-color: {COLOR_BORDER};
    margin: 1.5rem 0;
}}

/* ───────────── Captions ───────────── */
[data-testid="stCaptionContainer"] {{
    color: {COLOR_TEXT_MUTED};
    font-size: 0.85rem;
    font-style: italic;
}}

/* ───────────── Logo header container ───────────── */
.rnpv-logo-container {{
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 8px 0 12px 0;
    border-bottom: 2px solid {COLOR_BORDER};
    margin-bottom: 1rem;
}}
.rnpv-logo-container img {{
    height: 56px;
    width: auto;
}}
.rnpv-logo-container .meta {{
    margin-left: auto;
    text-align: right;
    font-size: 0.78rem;
    color: {COLOR_TEXT_MUTED};
    line-height: 1.4;
}}
.rnpv-logo-container .meta strong {{
    color: {COLOR_PRIMARY};
    font-weight: 600;
}}

/* ───────────── Code blocks (cleaner) ───────────── */
code {{
    background: {COLOR_BG_LIGHT};
    color: {COLOR_PRIMARY};
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 0.92em;
}}

/* ───────────── Expander content padding ───────────── */
[data-testid="stExpander"] > details > div {{
    padding-top: 8px;
}}

/* ───────────── Plotly charts container ───────────── */
.js-plotly-plot {{
    border-radius: 8px;
    overflow: hidden;
}}
</style>
"""


def _read_svg(path: Path) -> str:
    """Read SVG content for inline embedding."""
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def _svg_to_data_uri(svg_text: str) -> str:
    """Convert SVG text to base64 data URI for use in <img src>."""
    b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def inject_css():
    """Inject custom CSS. Call once at top of app.py."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_logo_header(meta_html: str = ""):
    """Render the rNPV logo header at the top of the page.

    meta_html: optional HTML to display on the right side
               (e.g., '<strong>MBA Thesis 2026</strong><br/>Karakitsios')
    """
    logo_path = Path(__file__).parent / "assets" / "logo.svg"
    svg = _read_svg(logo_path)
    if not svg:
        return  # silently skip if logo missing

    data_uri = _svg_to_data_uri(svg)
    meta_block = (
        f'<div class="meta">{meta_html}</div>' if meta_html else ""
    )
    html = (
        f'<div class="rnpv-logo-container">'
        f'<img src="{data_uri}" alt="rNPV SSbD NAMs" />'
        f'{meta_block}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)
