"""Aspecto visual de NOVA. Se activa con: import estilo; estilo.aplicar()"""
import re

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
import streamlit.components.v1 as components

# color antiguo (oscuro) -> color nuevo (claro)
COLORES = {
    # fondos y bordes
    "#0e1626": "#f4f5f3", "#121c2e": "#ffffff", "#141f33": "#ffffff", "#131d30": "#ffffff",
    "#172236": "#ffffff", "#1a2740": "#f6f7f5", "#223354": "#ecefec", "#26427a": "#ffffff",
    "#2c3a52": "#e1e4e0", "#34425c": "#d9dcd8", "#4a639b": "#b9c2be",
    "#ffffff12": "#0000000d", "#ffffff14": "#0000000d", "#ffffff10": "#0000000a",
    # texto
    "#f1f5fb": "#1c2327", "#a9b6ca": "#626c72", "#8fa0ba": "#737d83", "#c3cde0": "#4a5358",
    "#566480": "#a6adb0", "#fff": "#1c2327",
    # ganancias, pérdidas y color principal
    "#52d6a0": "#17734f", "#ff8793": "#b23a3a", "#52d6a01f": "#17734f17", "#ff87931f": "#b23a3a17",
    "#52d6a01c": "#17734f17", "#ff87931c": "#b23a3a17", "#7aa2ff": "#0f4c46",
    # paleta de los fondos
    "#52d6c0": "#3e7c91", "#b89cff": "#6f6390", "#ffc56e": "#b08d57", "#ff8fb1": "#9c5b5b",
    "#6fd3ff": "#5b8db8", "#a8dd7a": "#7a9e7e", "#ff9d7a": "#c27c4e", "#e6d46a": "#8a8a4f",
}

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
:root { --ink:#1c2327; --muted:#626c72; --line:#e1e4e0; --accent:#0f4c46; --up:#17734f; --down:#b23a3a; --card:#ffffff; }
html, body, .stApp, button, input, h1.title, .brand { font-family:'IBM Plex Sans',sans-serif !important; }
.stApp { background:#f4f5f3; color:var(--ink); }
[data-testid="stSidebar"] { background:#ffffff; }
[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background:#f1f3f1; }
.brand { letter-spacing:.14em; font-weight:700; } .brand span { letter-spacing:0; }
h1.title { font-size:28px; font-weight:600; letter-spacing:-.01em; }
.sub { border-bottom:1px solid var(--line); padding-bottom:14px; }
.summary { background:#ffffff; color:var(--ink); border:1px solid var(--line); border-top:3px solid var(--accent); border-radius:6px; }
.summary .big { font-weight:600; } .summary small { color:var(--muted); }
.summary .up { color:var(--up); } .summary .down { color:var(--down); }
.stat, [data-testid="stVerticalBlockBorderWrapper"] { background:#ffffff; border-radius:6px; }
.card-title { font-weight:600; }
.row i { height:3px; border-radius:0; }
.stButton > button, [data-testid="stFileUploader"] button { background:#ffffff; border:1px solid #b9c2be; border-radius:4px; }
.stButton > button p, [data-testid="stFileUploader"] button { color:var(--ink); }
.stButton > button[kind="primary"] { background:var(--accent); border-color:var(--accent); }
.stButton > button[kind="primary"] p { color:#ffffff; }
[data-baseweb="select"] > div, [data-testid="stFileUploader"] section, [data-testid="stExpander"] details { background:#ffffff; }
[data-baseweb="popover"] ul, [data-baseweb="popover"] li { background:#ffffff; color:var(--ink); }
.st-key-nova_page div[role="radiogroup"] { background:transparent; border:0; border-bottom:1px solid var(--line); border-radius:0; width:100%; padding:0; }
.st-key-nova_page label { border-radius:0; border-bottom:3px solid transparent; }
.st-key-nova_page label:has(input:checked) { background:transparent; border-bottom-color:var(--accent); }
.st-key-nova_page label:has(input:checked) p { color:var(--accent); font-weight:600; }
.stApp [data-testid="stMarkdownContainer"] p[style] { color:var(--muted) !important; }
</style>"""


def recolorear(texto):
    return re.sub(r"#[0-9a-fA-F]{3,8}\b",
                  lambda m: COLORES.get(m.group(0).lower(), m.group(0)), texto)


def adaptar_html(codigo):
    codigo = recolorear(codigo)
    codigo = codigo.replace("family=Figtree", "family=IBM+Plex+Sans").replace("Figtree", "IBM Plex Sans")
    codigo = codigo.replace("700;800", "600;700")  # esta letra no tiene grosor 800
    return re.sub(r"border-radius:(12|16|20|22)px", "border-radius:6px", codigo)


def adaptar_grafico(fig):
    texto = recolorear(fig.to_json()).replace("rgba(82,214,160,.14)", "rgba(23,115,79,.10)")
    nuevo = pio.from_json(texto.replace("Figtree", "IBM Plex Sans"))
    nuevo.update_layout(hoverlabel=dict(bgcolor="#ffffff", font_color="#1c2327"))
    return nuevo


def aplicar():
    st.markdown(CSS, unsafe_allow_html=True)
    if getattr(st, "_nova_estilo", False):
        return
    html_original, grafico_original = components.html, st.plotly_chart

    def html_nuevo(codigo, *args, **kwargs):
        return html_original(adaptar_html(codigo), *args, **kwargs)

    def grafico_nuevo(fig, *args, **kwargs):
        kwargs.setdefault("theme", None)
        return grafico_original(adaptar_grafico(fig), *args, **kwargs)

    components.html, st.plotly_chart = html_nuevo, grafico_nuevo
    st._nova_estilo = True
