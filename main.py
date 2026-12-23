import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import datetime
import numpy as np

# ==========================================================
# 🌌 NOVA · WEALTH INTELLIGENCE 3.0
# ==========================================================
st.set_page_config(
    page_title="NOVA · Wealth Intelligence",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #070b10;
        --surface: #0d151d;
        --surface-2: #121c27;
        --line: #1d2c38;
        --line-soft: rgba(148, 163, 184, 0.12);
        --text: #edf5f2;
        --muted: #849997;
        --lime: #c8f169;
        --mint: #63e6be;
        --red: #ff7185;
        --cyan: #62c7e8;
    }

    html, body, [class*="css"] {
        font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
        font-variant-numeric: tabular-nums;
    }

    .stApp {
        background: radial-gradient(ellipse at 75% -15%, #18332d 0%, #0b1518 28%, var(--bg) 68%) !important;
        color: var(--text);
    }

    .main .block-container {
        max-width: 1680px;
        padding: 1.6rem 3rem 3.5rem;
    }

    [data-testid="stPlotlyChart"] { width: 100%; max-width: 100%; overflow: hidden !important; }
    [data-testid="stPlotlyChart"] iframe { display: block; max-width: 100%; }

    [data-testid="stHeader"] {
        background: rgba(7, 11, 16, 0.85);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1218 0%, #080d12 100%) !important;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child {
        padding: 1.35rem 1.05rem;
    }
    [data-testid="stSidebar"] hr {
        border-color: var(--line);
        margin: 1.2rem 0;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #b7c9c6;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] input {
        background: #101a22 !important;
        border: 1px solid #263a3e !important;
        border-radius: 10px !important;
        color: var(--text) !important;
    }
    [data-testid="stFileUploader"] {
        background: rgba(16, 26, 34, 0.75);
        border: 1px dashed #324a48;
        border-radius: 12px;
        padding: 6px;
    }
    [data-testid="stFileUploader"] section {
        background: transparent !important;
    }

    /* Botones */
    .stButton > button {
        background: #15241f;
        border: 1px solid #2e453b;
        color: #edf5f2;
        border-radius: 10px;
        font-weight: 700;
        min-height: 2.65rem;
        transition: all 0.16s ease;
    }
    .stButton > button:hover {
        border-color: var(--lime);
        color: var(--lime);
        transform: translateY(-1px);
    }
    .stButton > button[kind="primary"] {
        background: var(--lime);
        color: #0e1609;
        border: none;
    }
    .stButton > button[kind="primary"]:hover {
        color: #0e1609;
        filter: brightness(1.04);
    }

    /* Navegación superior */
    [data-testid="stRadio"] > label {
        display: none;
    }
    div[role="radiogroup"] {
        gap: 6px;
        background: #0c141b;
        border: 1px solid var(--line);
        padding: 6px;
        border-radius: 14px;
        width: max-content;
        max-width: 100%;
    }
    div[role="radiogroup"] label {
        background: transparent;
        border-radius: 9px;
        padding: 7px 15px;
        color: #8fa3a1 !important;
        transition: background 0.15s ease, color 0.15s ease;
    }
    div[role="radiogroup"] label:hover {
        background: rgba(200, 241, 105, 0.08);
        color: #e6f0ec !important;
    }
    div[role="radiogroup"] label:has(input:checked) {
        background: var(--lime);
        color: #0e1609 !important;
    }
    div[role="radiogroup"] label:has(input:checked) p {
        color: #0e1609 !important;
        font-weight: 800;
    }
    div[role="radiogroup"] label p {
        font-size: 12px;
        font-weight: 700;
        margin: 0;
    }

    /* Selects principales */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #101a22 !important;
        border: 1px solid #263a3e !important;
        border-radius: 10px !important;
    }

    /* Contenedores de gráficos y tablas */
    [data-testid="stPlotlyChart"] {
        background: linear-gradient(180deg, rgba(14, 23, 31, 0.92) 0%, rgba(10, 17, 24, 0.95) 100%);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 10px 10px 2px;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.25);
    }
    [data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.25);
    }
    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* Tipografía y tarjetas NOVA */
    .nova-eyebrow {
        font: 500 10px 'DM Mono', monospace;
        letter-spacing: 2.2px;
        color: #a6c76b;
        text-transform: uppercase;
        margin-bottom: 6px;
    }
    .nova-title {
        font-size: clamp(28px, 3vw, 42px);
        line-height: 1.08;
        font-weight: 800;
        letter-spacing: -0.04em;
        color: #f0f7f1;
        margin: 0 0 8px 0;
    }
    .nova-sub {
        font-size: 13px;
        color: #849997;
        line-height: 1.6;
        max-width: 68ch;
    }
    .nova-hero {
        background: linear-gradient(120deg, #152721 0%, #101b1e 55%, #0e161d 100%);
        border: 1px solid #2e453b;
        border-radius: 20px;
        padding: 26px 28px;
        position: relative;
        overflow: hidden;
        min-height: 215px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.3);
    }
    .nova-hero:after {
        content: '';
        position: absolute;
        width: 300px;
        height: 300px;
        border: 1px solid rgba(200, 241, 105, 0.13);
        border-radius: 50%;
        right: -75px;
        top: -145px;
        box-shadow: 0 0 0 35px rgba(200, 241, 105, 0.03), 0 0 0 75px rgba(200, 241, 105, 0.02);
        pointer-events: none;
    }
    .nova-balance-label {
        font: 500 10px 'DM Mono', monospace;
        letter-spacing: 1.7px;
        color: #9eb3a4;
        text-transform: uppercase;
    }
    .nova-balance {
        font-size: clamp(34px, 4.3vw, 56px);
        font-weight: 800;
        letter-spacing: -0.04em;
        color: #f3f9f2;
        margin: 8px 0 6px;
        line-height: 1.05;
    }
    .nova-change {
        font: 600 12.5px 'DM Mono', monospace;
    }
    .nova-panel {
        background: linear-gradient(150deg, #111c24 0%, #0c1319 100%);
        border: 1px solid var(--line);
        border-radius: 17px;
        padding: 18px 20px;
        height: 100%;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.22);
        transition: border-color 0.16s ease, transform 0.16s ease;
    }
    .nova-panel:hover {
        border-color: rgba(200, 241, 105, 0.28);
        transform: translateY(-1px);
    }
    .nova-panel-label {
        font: 500 10px 'DM Mono', monospace;
        letter-spacing: 1.4px;
        color: #829994;
        text-transform: uppercase;
    }
    .nova-panel-value {
        font-size: 23px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #edf5f2;
        margin-top: 10px;
        line-height: 1.2;
    }
    .nova-panel-value.positive { color: var(--mint); }
    .nova-panel-value.negative { color: var(--red); }
    .nova-panel-foot {
        font-size: 11.5px;
        color: #82949a;
        margin-top: 6px;
    }
    .nova-line {
        height: 1px;
        background: var(--line);
        margin: 16px 0;
    }
    .nova-section {
        font-size: 18px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #eaf4ef;
        margin: 26px 0 4px;
    }
    .nova-caption {
        font-size: 11.5px;
        color: #7f9290;
        margin-bottom: 12px;
    }
    .nova-mono {
        font-family: 'DM Mono', monospace;
    }
    @media (max-width: 900px) {
        .main .block-container { padding: 1rem 0.85rem 2rem; }
        .nova-hero { padding: 20px; min-height: auto; }
        .nova-balance { font-size: 36px; }
        div[role="radiogroup"] { width: 100%; overflow-x: auto; }
    }

    /* =====================================================
       NOVA 2.0 · Institutional wealth interface
       ===================================================== */
    :root {
        --bg: #080d16;
        --surface: #101827;
        --surface-2: #151f30;
        --line: #253247;
        --line-soft: rgba(148, 163, 184, 0.10);
        --text: #edf2f8;
        --muted: #91a0b5;
        --lime: #8bd3c7;
        --mint: #55c6a9;
        --red: #ef858b;
        --cyan: #77bde0;
    }
    .stApp {
        background:
          radial-gradient(ellipse at 82% -18%, rgba(42,91,103,.24), transparent 38%),
          linear-gradient(180deg, #0b1220 0%, #080d16 52%, #080d16 100%) !important;
    }
    .main .block-container { max-width: 1580px; padding: 1.35rem 2.7rem 3rem; }
    [data-testid="stHeader"] { background: rgba(8,13,22,.92); }
    [data-testid="stSidebar"] {
        background: #0b1320 !important;
        border-right: 1px solid #202d40;
    }
    [data-testid="stSidebar"] > div:first-child { padding: 1.4rem 1.1rem; }
    [data-testid="stSidebar"] hr { border-color: #253247; }
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] input {
        background: #111c2c !important; border: 1px solid #2b3a50 !important;
        border-radius: 9px !important;
    }
    .nova-eyebrow { color: #8bd3c7; letter-spacing: 2.6px; margin-bottom: 12px; }
    .nova-title {
        color: #f2f5fa; font-weight: 700; letter-spacing: -.045em;
        font-size: clamp(29px, 3vw, 40px); margin-bottom: 7px;
    }
    .nova-sub { color: #91a0b5; font-size: 13px; max-width: 76ch; }
    .nova-hero {
        background: linear-gradient(125deg, #172b3b 0%, #142333 52%, #111c2b 100%);
        border: 1px solid #31465b; border-radius: 16px; padding: 27px 30px;
        min-height: 218px; box-shadow: 0 18px 45px rgba(0,0,0,.22);
    }
    .nova-hero:after {
        border-color: rgba(139,211,199,.10);
        box-shadow: 0 0 0 38px rgba(139,211,199,.025), 0 0 0 78px rgba(139,211,199,.018);
    }
    .nova-balance-label { color: #a9bacb; letter-spacing: 1.9px; }
    .nova-balance { color: #f4f7fb; font-weight: 700; letter-spacing: -.05em; }
    .nova-change { font-size: 12px; }
    .nova-panel {
        background: linear-gradient(145deg, #121d2c 0%, #101827 100%);
        border: 1px solid #26354a; border-radius: 14px; padding: 18px 20px;
        box-shadow: 0 10px 28px rgba(0,0,0,.14);
    }
    .nova-panel:hover { border-color: #3b5965; transform: translateY(-1px); }
    .nova-panel-label { color: #91a0b5; font-size: 9px; letter-spacing: 1.5px; }
    .nova-panel-value { color: #edf2f8; font-size: 22px; font-weight: 700; }
    .nova-panel-value.positive { color: #55c6a9; }
    .nova-panel-value.negative { color: #ef858b; }
    .nova-panel-foot, .nova-caption { color: #8190a5; }
    .nova-section {
        color: #e8eef6; font-size: 17px; font-weight: 700;
        letter-spacing: -.025em; margin: 30px 0 5px;
    }
    .nova-line { background: #26354a; }
    /* Premium compact navigation */
    [data-testid="stRadio"] > label { display:none; }
    div[role="radiogroup"] {
        background: #101a29; border: 1px solid #26364b; border-radius: 11px;
        padding: 5px; gap: 4px; width: max-content; max-width: 100%;
    }
    div[role="radiogroup"] label { padding: 8px 17px; border-radius: 7px; color: #9aa9bc !important; }
    div[role="radiogroup"] label:has(input:checked) { background: #29424b; color: #eaf5f3 !important; }
    div[role="radiogroup"] label:has(input:checked) p { color: #eaf5f3 !important; font-weight: 700; }
    .stButton > button {
        background: #172637; border: 1px solid #30445a; color: #eaf0f7;
        border-radius: 9px; font-weight: 650;
    }
    .stButton > button:hover { border-color: #8bd3c7; color: #a9e3d9; }
    .stButton > button[kind="primary"] { background: #8bd3c7; color: #0b1820; }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #111c2c !important; border: 1px solid #2b3a50 !important; border-radius: 9px !important;
    }
    [data-testid="stPlotlyChart"] {
        background: linear-gradient(180deg, rgba(17,27,42,.96), rgba(13,21,34,.98));
        border: 1px solid #26364b; border-radius: 15px; padding: 8px 8px 0;
        box-shadow: 0 12px 30px rgba(0,0,0,.16);
    }
    [data-testid="stDataFrame"] {
        border: 1px solid #26364b; border-radius: 12px; overflow: hidden;
        box-shadow: 0 10px 25px rgba(0,0,0,.12);
    }
    [data-testid="stAlert"] { border-radius: 10px; }
    [data-testid="stFileUploader"] { background: #111c2c; border-color: #34485e; border-radius: 11px; }
    @media (max-width: 900px) {
        .main .block-container { padding: 1rem .85rem 2rem; }
        .nova-hero { padding: 20px; min-height: auto; }
        .nova-balance { font-size: 34px; }
        div[role="radiogroup"] { width: 100%; overflow-x: auto; }
        div[role="radiogroup"] label { padding: 7px 10px; }
    }

    /* NOVA 2.1 · estructura de plataforma */
    .main .block-container { max-width: 1540px; padding: 1.4rem 2.6rem 3rem; }
    .nova-topline { display:flex; justify-content:space-between; align-items:center; padding:2px 0 22px; border-bottom:1px solid #253247; margin-bottom:26px; }
    .nova-topline .nova-eyebrow { margin:0; color:#9bb4c5; font-size:10px; letter-spacing:2.5px; }
    .nova-live { color:#71869b; font:10px 'DM Mono',monospace; letter-spacing:1.2px; }
    .nova-live i { display:inline-block; width:6px; height:6px; border-radius:50%; background:#55c6a9; margin-right:7px; box-shadow:0 0 10px #55c6a9; }
    .sidebar-kicker { color:#71869b; font:10px 'DM Mono',monospace; letter-spacing:1.8px; margin:18px 0 7px; }
    [data-testid='stSidebar'] [data-testid='stRadio'] > div { gap:5px; }
    [data-testid='stSidebar'] div[role='radiogroup'] { display:flex; flex-direction:column; width:100%; background:transparent; border:0; padding:0; gap:4px; }
    [data-testid='stSidebar'] div[role='radiogroup'] label { width:100%; padding:11px 13px; border-radius:9px; border:1px solid transparent; color:#93a4b9 !important; }
    [data-testid='stSidebar'] div[role='radiogroup'] label:has(input:checked) { background:#192b3a; border-color:#314b5d; color:#e8f1f8 !important; }
    [data-testid='stSidebar'] div[role='radiogroup'] label:has(input:checked) p { color:#e8f1f8 !important; font-weight:700; }
    [data-testid='stSidebar'] div[role='radiogroup'] label p { font-size:13px; }
    .nova-title { font-size:clamp(27px,2.7vw,37px); letter-spacing:-.045em; }
    .nova-kpi { min-height:112px; padding:15px 16px; }
    .nova-kpi .nova-panel-value { font-size:clamp(17px,1.5vw,22px); margin:7px 0 3px; }
    .nova-section { border-top:1px solid #253247; padding-top:21px; margin-top:32px; }
    [data-testid='stPlotlyChart'] { background:#0e1827; border:1px solid #26364b; border-radius:12px; box-shadow:none; padding:5px 5px 0; }
    [data-testid='stDataFrame'] { border:1px solid #26364b; border-radius:11px; box-shadow:none; }
    @media(max-width:900px) { .main .block-container { padding:1rem .9rem 2rem; } .nova-topline { margin-bottom:18px; } }

    /* NOVA 3.0 · product-grade visual system */
    :root { --bg:#080d15; --surface:#101a28; --surface2:#142235; --line:#26384d; --muted:#91a2b7; --text:#edf3f9; --accent:#9ad9c9; --accent2:#d7e9a1; }
    .stApp { background:radial-gradient(ellipse at 68% -18%,rgba(52,104,111,.25),transparent 42%),#080d15!important; }
    .main .block-container { max-width:1600px;padding:1.2rem 3.1rem 3.5rem; }
    .nova-brandbar { display:flex;align-items:center;gap:12px;min-height:58px; }
    .nova-brandmark { width:42px;height:42px;display:flex;align-items:center;justify-content:center;border-radius:13px;background:linear-gradient(145deg,#b7e5d6,#77bba9);color:#071611;font-size:21px;font-weight:900;box-shadow:0 7px 22px rgba(111,190,166,.18); }
    .nova-brandname { color:#f1f6fb;font-size:19px;font-weight:850;letter-spacing:2.4px;line-height:1.1; }
    .nova-branddesc { color:#8194aa;font:9px 'DM Mono',monospace;letter-spacing:1.5px;margin-top:4px; }
    .nova-brand-divider { height:32px;width:1px;background:#2a3a4d;margin:0 8px 0 15px; }
    .nova-brand-tag { color:#8ea2b6;font:10px 'DM Mono',monospace;letter-spacing:1.4px; }
    [data-testid='stSelectbox'] [data-baseweb='select'] > div { min-height:42px;background:#111d2c!important;border:1px solid #2b4057!important;border-radius:10px!important; }
    .nova-topline { border-top:1px solid #1e2c3e;padding-top:13px;margin:9px 0 17px; }
    .nova-topline .nova-eyebrow { color:#8299ad;letter-spacing:2px; }
    .nova-live { color:#8299ad; }
    [data-testid='stSidebar'] [data-testid='stRadio'] { display:none!important; }
    [data-testid='stRadio'] > label { display:none!important; }
    div[role='radiogroup'] { display:flex!important;flex-direction:row!important;width:max-content!important;max-width:100%;gap:5px!important;background:#101a28!important;border:1px solid #26384d!important;border-radius:12px!important;padding:5px!important; }
    div[role='radiogroup'] label { padding:9px 18px!important;border-radius:8px!important;border:1px solid transparent!important;color:#91a2b7!important; }
    div[role='radiogroup'] label:has(input:checked) { background:#213b42!important;border-color:#365b60!important;color:#eaf6f2!important; }
    div[role='radiogroup'] label:has(input:checked) p { color:#eaf6f2!important;font-weight:800!important; }
    div[role='radiogroup'] label p { font-size:12px!important;letter-spacing:.15px; }
    [data-testid='stSidebar'] { background:#0b1320!important;border-right:1px solid #1e2d40!important; }
    [data-testid='stSidebar'] > div:first-child { padding:1.35rem 1rem; }
    .sidebar-heading { color:#dce7f1;font:700 11px 'DM Mono',monospace;letter-spacing:1.5px;margin:3px 0 7px; }
    .sidebar-description { color:#8294a9;font-size:11px;line-height:1.55;margin-bottom:12px; }
    .nova-title { color:#f2f6fb;font-size:clamp(30px,3vw,42px);font-weight:780;letter-spacing:-.052em; }
    .nova-sub { color:#91a2b7;font-size:13px; }
    .nova-hero { background:linear-gradient(118deg,#193443 0%,#152838 55%,#111d2c 100%);border:1px solid #345365;border-radius:18px;padding:30px 32px;min-height:226px;box-shadow:0 20px 55px rgba(0,0,0,.24); }
    .nova-balance { font-size:clamp(38px,4.2vw,58px);letter-spacing:-.06em; }
    .nova-panel { background:linear-gradient(145deg,#121f30,#101a28);border:1px solid #26384d;border-radius:14px;box-shadow:0 10px 28px rgba(0,0,0,.12);padding:19px 20px; }
    .nova-panel:hover { border-color:#3a5968;transform:translateY(-1px); }
    .nova-panel-label { color:#8fa3b8;font:10px 'DM Mono',monospace;letter-spacing:1.25px; }
    .nova-panel-value { color:#f0f5fa;font-size:23px;font-weight:750;letter-spacing:-.035em; }
    .nova-panel-foot,.nova-caption { color:#8498ad;font-size:11px; }
    .nova-section { color:#e8eff6;font-size:18px;font-weight:750;letter-spacing:-.025em;border-top:1px solid #26364a;padding-top:22px;margin-top:34px; }
    [data-testid='stPlotlyChart'] { background:linear-gradient(180deg,#101b2a,#0e1724)!important;border:1px solid #26384d!important;border-radius:15px!important;padding:8px 8px 0!important;box-shadow:0 12px 30px rgba(0,0,0,.14)!important; }
    [data-testid='stDataFrame'] { border:1px solid #2a3c52!important;border-radius:13px!important;overflow:hidden; }
    [data-testid='stFileUploader'] { background:#111d2c;border:1px dashed #3b5369;border-radius:12px; }
    .stButton > button { border-radius:10px;font-weight:700;min-height:2.55rem; }
    @media(max-width:900px) { .main .block-container { padding:1rem .85rem 2rem; } .nova-brand-tag,.nova-brand-divider { display:none; } div[role='radiogroup'] { width:100%!important;overflow-x:auto; } div[role='radiogroup'] label { padding:8px 10px!important; } }

    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================================
# CONEXIÓN A GOOGLE SHEETS
# ==========================================================
SPREADSHEET_ID = "1QA6bpWTw_uILBwO3-z7GXfA3QOGor_EoX4m-ljdsTe4"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

from actualizar_valores import actualizar_valores


@st.cache_resource
def connect_gsheets():
    creds = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=SCOPES)
    return gspread.authorize(creds)


client = connect_gsheets()

SHEETS_MAP = {
    "Adrian": {"aportaciones": "Aportaciones_A"},
    "Oscar": {"aportaciones": "Aportaciones_B"},
    "Arancha": {"aportaciones": "Aportaciones_C"},
}


@st.cache_data(ttl=300)
def load_fondos_dict():
    try:
        sh = client.open_by_key(SPREADSHEET_ID)
        ws = sh.worksheet("Fondos")
        df_f = pd.DataFrame(ws.get_all_records())
        return dict(zip(df_f["isin"].astype(str).str.strip(), df_f["fondo"].astype(str).str.strip()))
    except Exception:
        return {}


isin_to_fund_global = load_fondos_dict()


# ========================================================
# NOVA · APP SHELL / PORTFOLIO CONTEXT
# ========================================================
head_brand, head_context = st.columns([2.4, 1], vertical_alignment="center")
with head_brand:
    st.markdown(
        """<div class="nova-brandbar"><div class="nova-brandmark">N</div><div><div class="nova-brandname">NOVA</div><div class="nova-branddesc">PRIVATE WEALTH PLATFORM</div></div><div class="nova-brand-divider"></div><div class="nova-brand-tag">INVESTMENT OVERVIEW</div></div>""",
        unsafe_allow_html=True,
    )
with head_context:
    usuario = st.selectbox("Cartera", ["Adrian", "Oscar", "Arancha"], label_visibility="collapsed", key="nova_portfolio_context")

# ========================================================
# SIDEBAR · DATA OPERATIONS
# ========================================================
with st.sidebar:
    st.markdown("<div class='sidebar-heading'>CENTRO DE OPERACIONES</div>")
    st.markdown("<div class='sidebar-description'>Importación y actualización de datos de cartera.</div>", unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(
        "<h2 style='font-size: 14px; font-weight: 700; color: #f8fafc; margin-bottom: 6px;'>📥 Importar Órdenes CSV</h2>",
        unsafe_allow_html=True,
    )

    archivo_csv = st.file_uploader("Subir CSV", type=["csv"], label_visibility="collapsed", key="uploader_csv")

    if archivo_csv is not None:
        try:
            nuevo_df = pd.read_csv(archivo_csv, sep=";", dtype=str)
            columnas_banco = ["Fecha de la orden", "ISIN", "Importe estimado", "Nº de participaciones"]

            if not all(col in nuevo_df.columns for col in columnas_banco):
                st.error("❌ El formato del CSV no coincide con las columnas esperadas del banco.")
            else:
                nuevo_df["Importe estimado"] = (
                    nuevo_df["Importe estimado"]
                    .str.replace(" EUR", "", case=False)
                    .str.replace(" ", "")
                    .str.strip()
                    .str.replace(",", ".")
                    .astype(float)
                )
                nuevo_df["Nº de participaciones"] = (
                    nuevo_df["Nº de participaciones"]
                    .str.replace(" ", "")
                    .str.strip()
                    .str.replace(",", ".")
                    .astype(float)
                )
                nuevo_df["price"] = nuevo_df["Importe estimado"] / nuevo_df["Nº de participaciones"]

                sh_check = client.open_by_key(SPREADSHEET_ID)
                ws_check = sh_check.worksheet(SHEETS_MAP[usuario]["aportaciones"])
                datos_actuales = pd.DataFrame(ws_check.get_all_records())

                registros_existentes = set()
                if not datos_actuales.empty and "isin" in datos_actuales.columns:
                    for _, r in datos_actuales.iterrows():
                        fecha_raw = str(r.get("date", "")).strip()
                        try:
                            fecha_norm = pd.to_datetime(fecha_raw, dayfirst=True).strftime("%Y-%m-%d")
                        except Exception:
                            fecha_norm = fecha_raw
                        isin_norm = str(r.get("isin", "")).strip()
                        try:
                            amount_raw = str(r.get("amount", "0")).replace(",", ".")
                            importe_norm = round(float(amount_raw), 2)
                        except Exception:
                            importe_norm = 0.0
                        registros_existentes.add((fecha_norm, isin_norm, importe_norm))

                filas_para_subir = []
                resumen_vista = []

                for _, fila in nuevo_df.iterrows():
                    f_orden = str(fila["Fecha de la orden"]).strip()
                    try:
                        f_orden_norm = pd.to_datetime(f_orden, dayfirst=True).strftime("%Y-%m-%d")
                    except Exception:
                        f_orden_norm = f_orden
                    isin_clean = str(fila["ISIN"]).strip()
                    importe_val = round(float(fila["Importe estimado"]), 2)
                    precio_val = round(float(fila["price"]), 4)
                    nombre_fondo = isin_to_fund_global.get(isin_clean, "Desconocido")

                    llave_fila = (f_orden_norm, isin_clean, importe_val)
                    es_duplicado = llave_fila in registros_existentes
                    duplicado = "⚠️ Ya existe" if es_duplicado else "✅ Nueva"

                    if not es_duplicado:
                        filas_para_subir.append(
                            [f_orden, float(importe_val), float(precio_val), nombre_fondo, isin_clean]
                        )
                    resumen_vista.append({"Fondo": nombre_fondo, "Importe": f"{importe_val:,.2f} €", "Estado": duplicado})

                st.markdown(
                    "<p style='font-size: 12.5px; font-weight: 600; color: #cbd5e1; margin-top: 10px;'>📋 Resumen de carga detectado:</p>",
                    unsafe_allow_html=True,
                )
                st.dataframe(pd.DataFrame(resumen_vista), use_container_width=True, hide_index=True)

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("👍 Validar y Subir", use_container_width=True, type="primary"):
                        if len(filas_para_subir) == 0:
                            st.warning("⚠️ No hay filas nuevas que subir. Todas ya existen.")
                        else:
                            with st.spinner(f"Subiendo {len(filas_para_subir)} registros nuevos..."):
                                ws_check.append_rows(filas_para_subir, value_input_option="USER_ENTERED")
                                st.success(f"¡{len(filas_para_subir)} filas subidas con éxito!")
                                st.cache_data.clear()
                                st.rerun()
                with c2:
                    if st.button("❌ Cancelar", use_container_width=True):
                        st.cache_data.clear()
                        st.rerun()

        except Exception as e:
            st.error(f"Error al analizar el archivo temporal: {str(e)}")

    st.markdown("<hr>", unsafe_allow_html=True)
    if st.button("🔄 Actualizar Cotizaciones", use_container_width=True):
        with st.spinner("Conectando con mercados..."):
            actualizar_valores()
        st.success("Datos actualizados")
        st.cache_data.clear()
        st.rerun()


cfg = SHEETS_MAP[usuario]


# ==========================================
# LECTURA DE DATOS SEGUROS
# ==========================================
@st.cache_data(ttl=300)
def load_aportaciones(sheet_name):
    sh = client.open_by_key(SPREADSHEET_ID)
    ws = sh.worksheet(sheet_name)
    data = ws.get_all_values()
    df_data = pd.DataFrame(data[1:], columns=data[0])
    if not df_data.empty:
        if "amount" in df_data.columns:
            df_data["amount"] = pd.to_numeric(df_data["amount"].astype(str).str.replace(",", "."), errors="coerce")
        if "price" in df_data.columns:
            df_data["price"] = pd.to_numeric(
                df_data["price"].astype(str).str.replace(",", ".").str.strip(), errors="coerce"
            )
    return df_data


@st.cache_data(ttl=300)
def load_fondos():
    sh = client.open_by_key(SPREADSHEET_ID)
    ws = sh.worksheet("Fondos")
    return pd.DataFrame(ws.get_all_records())


fondos = load_fondos()
isin_to_fund = dict(zip(fondos["isin"], fondos["fondo"]))
fondos = fondos.sort_values("orden")
orden_dict = dict(zip(fondos["fondo"], fondos["orden"]))


@st.cache_data(ttl=300)
def load_prices():
    sh = client.open_by_key(SPREADSHEET_ID)
    ws = sh.worksheet("HistoricoVL")
    data = ws.get_all_values()
    df_p = pd.DataFrame(data[1:], columns=data[0])

    df_p["vl"] = pd.to_numeric(df_p["vl"].astype(str).str.replace(",", ".").str.strip(), errors="coerce")
    df_p["date"] = pd.to_datetime(df_p["date"], dayfirst=True, errors="coerce")
    df_p = df_p.dropna(subset=["date", "vl", "isin"])
    df_p = df_p.sort_values(["isin", "date"])
    latest = df_p.groupby("isin").tail(1)
    return dict(zip(latest["isin"], latest["vl"])), df_p


# ==========================================
# PROCESAMIENTO Y LÓGICA GENERAL
# ==========================================
df = load_aportaciones(cfg["aportaciones"])
price_map, hist_df = load_prices()

hist_df["fund"] = hist_df["isin"].map(isin_to_fund)
hist_df = hist_df.dropna(subset=["fund"])

df["amount"] = pd.to_numeric(df["amount"].astype(str).str.replace(",", "."), errors="coerce")
df["price"] = pd.to_numeric(df["price"].astype(str).str.replace(",", "."), errors="coerce")
df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")

df["current_price"] = df["isin"].astype(str).str.strip().map(price_map)
df["valor_actual"] = (df["amount"] / df["price"]) * df["current_price"]
df["beneficio"] = df["valor_actual"] - df["amount"]
df["rentabilidad"] = np.where(df["amount"] != 0, (df["beneficio"] / df["amount"]) * 100, 0.0)
df["units"] = df["amount"] / df["price"]

resumen = (
    df.groupby("fund")
    .agg(invertido=("amount", "sum"), valor_actual=("valor_actual", "sum"), beneficio=("beneficio", "sum"))
    .reset_index()
)
resumen["rentabilidad"] = np.where(resumen["invertido"] != 0, resumen["beneficio"] / resumen["invertido"] * 100, 0.0)

resumen["isin_temp"] = resumen["fund"].map({v: k for k, v in isin_to_fund.items()})
resumen["Precio VL"] = resumen["isin_temp"].map(price_map)
resumen = resumen.drop(columns=["isin_temp"])

last_dates = (
    hist_df.loc[hist_df.groupby("fund")["date"].idxmax()][["fund", "date"]]
    .rename(columns={"date": "last_date"})
)

# La antigüedad se calcula en días naturales. Se toleran varios días de desfase
# para fines de semana y publicación diferida de algunos fondos.
def update_age_days(value, today=None):
    """Días desde el último VL, descontando el día de publicación más reciente."""
    if pd.isna(value):
        return np.nan
    date_value = pd.to_datetime(value, dayfirst=True).normalize()
    today = pd.Timestamp.today().normalize() if today is None else pd.Timestamp(today).normalize()
    return max(0, int((today - date_value).days) - 1)


def calc_changes(group):
    group = group.sort_values("date")
    latest = group.iloc[-1]
    last_vl = latest["vl"]
    last_date = latest["date"]
    prev_day = group.iloc[-2]["vl"] if len(group) > 1 else None
    week_date = last_date - pd.Timedelta(days=7)
    week_data = group[group["date"] <= week_date]
    week_vl = week_data.iloc[-1]["vl"] if not week_data.empty else None
    month_date = last_date - pd.Timedelta(days=30)
    month_data = group[group["date"] <= month_date]
    month_vl = month_data.iloc[-1]["vl"] if not month_data.empty else None
    return pd.Series({"last_vl": last_vl, "prev_day_vl": prev_day, "week_vl": week_vl, "month_vl": month_vl})


metrics = hist_df.groupby(["fund", "isin"], group_keys=False).apply(calc_changes).reset_index()
metrics["%_1d"] = (metrics["last_vl"] - metrics["prev_day_vl"]) / metrics["prev_day_vl"] * 100
metrics["%_7d"] = (metrics["last_vl"] - metrics["week_vl"]) / metrics["week_vl"] * 100
metrics["%_30d"] = (metrics["last_vl"] - metrics["month_vl"]) / metrics["month_vl"] * 100

metrics_fund = metrics.groupby("fund").agg({"%_1d": "mean", "%_7d": "mean", "%_30d": "mean"}).reset_index()

df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
daily_cash = df.groupby(["date", "fund"], as_index=False)["amount"].sum().rename(columns={"amount": "invested"})
daily_units = df.groupby(["date", "fund"], as_index=False)["units"].sum()

all_dates = pd.date_range(df["date"].min(), pd.Timestamp.today().normalize(), freq="D")
funds = df["fund"].dropna().unique()
grid = pd.MultiIndex.from_product([all_dates, funds], names=["date", "fund"]).to_frame(index=False)

evolution = grid.merge(daily_cash, on=["date", "fund"], how="left")
evolution = evolution.merge(daily_units, on=["date", "fund"], how="left")
hist_df_lookup = hist_df[["date", "fund", "vl"]].drop_duplicates(subset=["date", "fund"])

grid["date"] = pd.to_datetime(grid["date"])
evolution["date"] = pd.to_datetime(evolution["date"])
hist_df_lookup["date"] = pd.to_datetime(hist_df_lookup["date"])

evolution = evolution.merge(hist_df_lookup, on=["date", "fund"], how="left")
evolution = evolution.sort_values(["fund", "date"])
evolution["vl"] = evolution.groupby("fund")["vl"].ffill()

dense = grid.merge(evolution, on=["date", "fund"], how="left")
dense["invested"] = dense["invested"].fillna(0)
dense["units"] = dense["units"].fillna(0)
dense["cum_invested"] = dense.groupby("fund")["invested"].cumsum()
dense["cum_units"] = dense.groupby("fund")["units"].cumsum()
dense["market_value"] = dense["cum_units"] * dense["vl"]

final = resumen.merge(metrics_fund, on="fund", how="left").merge(last_dates, on="fund", how="left")
final["order"] = final["fund"].map(orden_dict)
final = final.sort_values("order", na_position="last").drop(columns=["order"])
final = final.rename(
    columns={
        "fund": "Fondo",
        "invertido": "Invertido",
        "valor_actual": "Valor actual",
        "beneficio": "Ganancia",
        "rentabilidad": "Rentabilidad (%)",
        "%_1d": "1 día (%)",
        "%_7d": "7 días (%)",
        "%_30d": "1 mes (%)",
        "last_date": "Última actualización",
    }
)

if not final.empty:
    final["Fecha VL"] = pd.to_datetime(final["Última actualización"], dayfirst=True, errors="coerce").dt.strftime("%d/%m/%Y")
    final["Fecha VL"] = final["Fecha VL"].fillna("Sin datos")
    final["Días actualización"] = final["Última actualización"].apply(update_age_days).apply(
        lambda x: f"{int(x)} días" if pd.notna(x) else "—"
    )

dense["date"] = pd.to_datetime(dense["date"])
portfolio = (
    dense.groupby("date", as_index=False)
    .agg(invested=("cum_invested", "sum"), value=("market_value", "sum"))
    .sort_values("date")
    .reset_index(drop=True)
)
portfolio = portfolio.dropna(subset=["value"])
portfolio = portfolio.iloc[:-1].copy()
portfolio = portfolio[portfolio["value"] > 0]
portfolio["profit"] = portfolio["value"] - portfolio["invested"]
portfolio["1d (€)"] = portfolio["profit"].diff(1)
portfolio["1d (%)"] = (portfolio["1d (€)"] / portfolio["value"].shift(1)) * 100

last = (
    portfolio.iloc[-1]
    if not portfolio.empty
    else {"value": 0.0, "invested": 0.0, "profit": 0.0, "1d (%)": 0.0, "1d (€)": 0.0, "date": pd.Timestamp.today()}
)

# Variación mensual (MTD)
var_mensual_porcentaje = 0.0
var_mensual_euros = 0.0
if not portfolio.empty:
    portfolio["date_dt"] = pd.to_datetime(portfolio["date"])
    cierres_m = (
        portfolio.sort_values("date_dt")
        .groupby([portfolio["date_dt"].dt.year, portfolio["date_dt"].dt.month])
        .last()
        .reset_index(drop=True)
    )
    if not cierres_m.empty:
        cierre_actual = cierres_m.iloc[-1]
        if len(cierres_m) >= 2:
            cierre_anterior = cierres_m.iloc[-2]
            var_mensual_euros = cierre_actual["profit"] - cierre_anterior["profit"]
            var_mensual_porcentaje = (
                (var_mensual_euros / cierre_anterior["value"]) * 100 if cierre_anterior["value"] else 0.0
            )
        else:
            var_mensual_euros = cierre_actual["profit"]
            var_mensual_porcentaje = (
                (var_mensual_euros / cierre_actual["invested"]) * 100 if cierre_actual["invested"] else 0.0
            )


# ==========================================================
# NAVEGACIÓN PRINCIPAL NOVA · TOP BAR
# ==========================================================
st.markdown(
    "<div class='nova-topline'><span class='nova-eyebrow'>YOUR WEALTH, IN ONE PLACE</span><span class='nova-live'><i></i> DATA MONITORING ACTIVE</span></div>",
    unsafe_allow_html=True,
)
page = st.radio(
    "Navegación",
    ["Overview", "Portfolio", "Intelligence", "Activity"],
    format_func=lambda x: {"Overview": "◈   Resumen", "Portfolio": "▦   Cartera", "Intelligence": "⌁   Inteligencia", "Activity": "⇄   Actividad"}[x],
    label_visibility="collapsed",
    horizontal=True,
    key="nova_navigation",
)
st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

total_value = float(last["value"]) if len(portfolio) else 0.0
total_invested = float(last["invested"]) if len(portfolio) else 0.0
total_profit = float(last["profit"]) if len(portfolio) else 0.0
total_return = (total_profit / total_invested * 100) if total_invested else 0.0
prev_value = float(portfolio["value"].iloc[-2]) if len(portfolio) > 1 else total_value
daily_eur = float(last["1d (€)"]) if len(portfolio) and pd.notna(last["1d (€)"]) else 0.0
daily_pct = float(last["1d (%)"]) if len(portfolio) and pd.notna(last["1d (%)"]) else 0.0
positive = total_profit >= 0
value_fmt = f"{total_value:,.2f} €"
profit_fmt = f"{total_profit:+,.2f} €"
return_fmt = f"{total_return:+.2f}%"
asof = pd.to_datetime(last["date"]).strftime("%d %b %Y") if len(portfolio) else "Sin datos"


def color_signed(value):
    try:
        value = float(value)
        if value > 0:
            return "color: #63e6be; font-weight: 700"
        if value < 0:
            return "color: #ff7185; font-weight: 700"
        return "color: #aabbb2"
    except (TypeError, ValueError):
        return ""



# ==========================================================
# OVERVIEW
# ==========================================================
if page == "Overview":
    st.markdown(
        "<div class='nova-title'>Resumen patrimonial</div>"
        "<div class='nova-sub'>Visión consolidada de tu patrimonio, rendimiento y distribución de activos.</div>",
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    left, right = st.columns([1.7, 1], gap="medium")
    with left:
        st.markdown(
            f"""
            <div class='nova-hero'>
                <div>
                    <div class='nova-balance-label'>VALOR TOTAL DE CARTERA · {usuario.upper()}</div>
                    <div class='nova-balance'>{value_fmt}</div>
                    <div class='nova-change' style='color:{"#63e6be" if positive else "#ff7185"}'>
                        {"▲" if positive else "▼"} &nbsp; {profit_fmt} &nbsp; ({return_fmt})
                        <span style='color:#829994;font-weight:400'>desde el capital aportado</span>
                    </div>
                </div>
                <div style='color:#91a69b;font:10px "DM Mono",monospace;z-index:1'>ACTUALIZADO · {asof.upper()}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        mtd_cls = "positive" if var_mensual_euros > 0 else "negative" if var_mensual_euros < 0 else ""
        st.markdown(
            f"""
            <div class='nova-panel' style='min-height:215px;display:flex;flex-direction:column;justify-content:space-between;'>
                <div>
                    <div class='nova-panel-label'>Movimiento diario estimado</div>
                    <div class='nova-panel-value' style='color:{"#63e6be" if daily_eur>0 else "#ff7185" if daily_eur<0 else "#aabbb2"}'>
                        {"▲" if daily_eur>0 else "▼" if daily_eur<0 else "—"} {daily_eur:+,.2f} €
                    </div>
                    <div class='nova-panel-foot'>
                        <span style='color:{"#63e6be" if daily_pct>0 else "#ff7185" if daily_pct<0 else "#aabbb2"};font-weight:600'>{daily_pct:+.2f}%</span> respecto al último registro
                    </div>
                </div>
                <div>
                    <div class='nova-line'></div>
                    <div style='display:flex;justify-content:space-between;align-items:baseline;'>
                        <div>
                            <div class='nova-panel-label'>Capital aportado</div>
                            <div style='font-size:18px;font-weight:800;color:#edf5f2;margin-top:4px'>{total_invested:,.2f} €</div>
                        </div>
                        <div style='text-align:right;'>
                            <div class='nova-panel-label'>Variación mes</div>
                            <div class='nova-panel-value {mtd_cls}' style='font-size:16px;margin-top:4px'>{var_mensual_euros:+,.2f} € ({var_mensual_porcentaje:+.2f}%)</div>
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


    # Indicadores clave en una banda compacta, separados del gráfico principal.
    k1, k2, k3, k4 = st.columns(4, gap="small")
    kpis = [
        ("PATRIMONIO", value_fmt, "Valor de mercado"),
        ("CAPITAL APORTADO", f"{total_invested:,.2f} €", "Inversión acumulada"),
        ("RESULTADO", profit_fmt, f"{return_fmt} de rentabilidad"),
        ("POSICIONES", str(len(resumen)), "Fondos en cartera"),
    ]
    for col, (lab, val, foot) in zip([k1, k2, k3, k4], kpis):
        with col:
            st.markdown(
                f"<div class='nova-panel nova-kpi'><div class='nova-panel-label'>{lab}</div><div class='nova-panel-value'>{val}</div><div class='nova-panel-foot'>{foot}</div></div>",
                unsafe_allow_html=True,
            )

    st.markdown(
        "<div class='nova-section'>Evolución del patrimonio</div>"
        "<div class='nova-caption'>Valor de mercado frente a las aportaciones acumuladas</div>",
        unsafe_allow_html=True,
    )
    if not portfolio.empty:
        period = st.selectbox(
            "Ventana temporal",
            ["Todo el histórico", "12 meses", "6 meses", "90 días", "Año actual"],
            index=0,
            label_visibility="collapsed",
            key="nova_period",
        )
        chart_data = portfolio.copy()
        end_date = chart_data["date"].max()
        if period == "12 meses":
            chart_data = chart_data[chart_data["date"] >= end_date - pd.DateOffset(months=12)]
        elif period == "6 meses":
            chart_data = chart_data[chart_data["date"] >= end_date - pd.DateOffset(months=6)]
        elif period == "90 días":
            chart_data = chart_data[chart_data["date"] >= end_date - pd.Timedelta(days=90)]
        elif period == "Año actual":
            chart_data = chart_data[chart_data["date"].dt.year == end_date.year]

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=chart_data["date"],
                y=chart_data["value"],
                name="Patrimonio",
                mode="lines",
                line=dict(color=("#63e6be" if total_profit >= 0 else "#ff7185"), width=3),
                hovertemplate="%{x|%d %b %Y}<br><b>%{y:,.2f} €</b><extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=chart_data["date"],
                y=chart_data["invested"],
                name="Aportaciones",
                mode="lines",
                line=dict(color="#71868b", width=1.6, dash="dot"),
                hovertemplate="%{x|%d %b %Y}<br>%{y:,.2f} €<extra></extra>",
            )
        )
        y_min = float(chart_data[["value", "invested"]].min().min())
        y_max = float(chart_data[["value", "invested"]].max().max())
        y_pad = (y_max - y_min) * 0.10 if y_max != y_min else max(abs(y_max) * 0.05, 1.0)
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            autosize=True,
            height=390,
            margin=dict(l=12, r=20, t=25, b=12),
            hovermode="x unified",
            font=dict(family="Manrope", color="#91a0b5"),
            legend=dict(orientation="h", y=1.10, x=0),
            xaxis=dict(showgrid=False, fixedrange=True),
            yaxis=dict(
                showgrid=True, gridcolor="#26364b", tickprefix="€ ", tickformat=",.0f",
                range=[y_min - y_pad, y_max + y_pad], autorange=False, fixedrange=True,
            ),
        )
        st.plotly_chart(
            fig, use_container_width=True,
            config={"displayModeBar": False, "responsive": True, "scrollZoom": False},
            key="nova_portfolio_evolution_v2",
        )
    else:
        st.info("Todavía no hay histórico suficiente para mostrar la evolución.")

    st.markdown(
        "<div class='nova-section'>Mapa de posiciones</div>"
        "<div class='nova-caption'>Las posiciones que más contribuyen al valor total de la cartera</div>",
        unsafe_allow_html=True,
    )
    mix = resumen[resumen["valor_actual"].fillna(0) > 0].sort_values("valor_actual", ascending=False)
    if not mix.empty:
        col_a, col_b = st.columns([1.05, 1.4], gap="large")
        with col_a:
            fig_d = go.Figure(
                go.Pie(
                    labels=mix["fund"],
                    values=mix["valor_actual"],
                    hole=0.78,
                    sort=False,
                    textinfo="none",
                    marker=dict(
                        colors=["#c8f169", "#63e6be", "#62c7e8", "#b59cff", "#f3b86b", "#ee8ca6", "#7f9da8"],
                        line=dict(color="#0d151b", width=3),
                    ),
                    hovertemplate="<b>%{label}</b><br>%{value:,.2f} €<br>%{percent}<extra></extra>",
                )
            )
            fig_d.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=310,
                margin=dict(l=5, r=5, t=5, b=5),
                showlegend=True,
                legend=dict(font=dict(size=10, color="#aabbb2")),
                annotations=[
                    dict(text=f"{total_value:,.0f} €", x=0.5, y=0.5, font=dict(size=17, color="#edf5f2"), showarrow=False)
                ],
            )
            st.plotly_chart(fig_d, use_container_width=True, config={"displayModeBar": False})
        with col_b:
            for _, r in mix.head(7).iterrows():
                weight = (r["valor_actual"] / total_value * 100) if total_value else 0
                st.markdown(
                    f"""
                    <div style='padding:10px 0;border-bottom:1px solid #1d2b30'>
                        <div style='display:flex;justify-content:space-between;gap:12px'>
                            <span style='font-size:12px;font-weight:700;color:#e6f0e9'>{r['fund']}</span>
                            <span class='nova-mono' style='font-size:11px;color:#dce9df'>{r['valor_actual']:,.2f} €</span>
                        </div>
                        <div style='height:4px;background:#25343a;border-radius:8px;margin:8px 0'>
                            <div style='height:100%;width:{min(weight,100):.2f}%;background:#c8f169;border-radius:8px'></div>
                        </div>
                        <div style='font:10px "DM Mono",monospace;color:#829994'>{weight:.1f}% DEL PATRIMONIO</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# ==========================================================
# PORTFOLIO
# ==========================================================
elif page == "Portfolio":
    st.markdown(
        "<div class='nova-title'>Portfolio</div>"
        "<div class='nova-sub'>Cada posición, sus resultados, su peso y la fecha real del último valor liquidativo recibido.</div>",
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)

    # Precio medio ponderado de compra = capital aportado / participaciones acumuladas.
    purchase_summary = df.groupby("fund").agg(
        total_units=("units", "sum"),
        total_invested=("amount", "sum"),
    ).reset_index()
    positions = (
        resumen.merge(last_dates, on="fund", how="left")
        .merge(purchase_summary, on="fund", how="left")
        .sort_values("valor_actual", ascending=False)
    )
    if not positions.empty:
        positions["Fecha VL"] = pd.to_datetime(positions["last_date"], dayfirst=True, errors="coerce").dt.strftime("%d/%m/%Y")
        positions["Fecha VL"] = positions["Fecha VL"].fillna("Sin datos")
        positions["VL compra medio"] = np.where(
            positions["total_units"].fillna(0) > 0,
            positions["total_invested"] / positions["total_units"],
            np.nan,
        )
        positions["VL actual"] = positions["Precio VL"]
        total_pos = positions["valor_actual"].sum()
        positions["Peso"] = (positions["valor_actual"] / total_pos * 100) if total_pos else 0.0
        show = positions[["fund", "VL compra medio", "VL actual", "valor_actual", "invertido", "beneficio", "rentabilidad", "Peso", "Fecha VL"]].rename(
            columns={
                "fund": "Fondo",
                "VL compra medio": "VL medio compra (€)",
                "VL actual": "VL actual (€)",
                "valor_actual": "Valor actual (€)",
                "invertido": "Aportado (€)",
                "beneficio": "Resultado (€)",
                "rentabilidad": "Rentabilidad (%)",
                "Peso": "Peso (%)",
                "Fecha VL": "Fecha último VL",
            }
        )
        styled_show = show.style.map(color_signed, subset=["Resultado (€)", "Rentabilidad (%)"])
        st.dataframe(
            styled_show,
            use_container_width=True,
            hide_index=True,
            column_config={
                "VL medio compra (€)": st.column_config.NumberColumn(width="small", format="%.3f €"),
                "VL actual (€)": st.column_config.NumberColumn(width="small", format="%.3f €"),
                "Valor actual (€)": st.column_config.NumberColumn(format="%.2f €"),
                "Aportado (€)": st.column_config.NumberColumn(format="%.2f €"),
                "Resultado (€)": st.column_config.NumberColumn(format="%.2f €"),
                "Rentabilidad (%)": st.column_config.NumberColumn(format="%.2f %%"),
                "Peso (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f %%"),
            },
        )
        st.markdown(
            "<div class='nova-section'>Explorar una posición</div>"
            "<div class='nova-caption'>Análisis individual del fondo seleccionado</div>",
            unsafe_allow_html=True,
        )
        selected = st.selectbox("Seleccionar fondo", positions["fund"].tolist(), label_visibility="collapsed", key="nova_fund")
        row = positions[positions["fund"] == selected].iloc[0]
        a, b, c, d = st.columns(4)
        vals = [
            ("VALOR ACTUAL", row["valor_actual"], "€", ""),
            ("CAPITAL APORTADO", row["invertido"], "€", ""),
            ("RESULTADO", row["beneficio"], "€", "positive" if row["beneficio"] > 0 else "negative" if row["beneficio"] < 0 else ""),
            ("RENTABILIDAD", row["rentabilidad"], "%", "positive" if row["rentabilidad"] > 0 else "negative" if row["rentabilidad"] < 0 else ""),
        ]
        for col, (lab, v, suf, cls) in zip([a, b, c, d], vals):
            with col:
                st.markdown(
                    f"<div class='nova-panel'><div class='nova-panel-label'>{lab}</div><div class='nova-panel-value {cls}'>{v:,.2f} {suf}</div></div>",
                    unsafe_allow_html=True,
                )

        selected_date = row.get("last_date", pd.NaT)
        selected_date_text = pd.to_datetime(selected_date, dayfirst=True).strftime("%d/%m/%Y") if pd.notna(selected_date) else "Sin histórico"
        selected_current_vl = row.get("Precio VL", np.nan)
        selected_purchase_vl = row.get("VL compra medio", np.nan)
        selected_purchase_text = f"{selected_purchase_vl:,.3f} €" if pd.notna(selected_purchase_vl) else "Sin datos"
        selected_current_text = f"{selected_current_vl:,.3f} €" if pd.notna(selected_current_vl) else "Sin datos"
        st.markdown(
            f"<div class='nova-panel' style='margin-top:12px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px'>"
            f"<div><div class='nova-panel-label'>VL MEDIO DE COMPRA</div><div style='font-size:19px;font-weight:800;color:#edf5f2;margin-top:7px'>{selected_purchase_text}</div></div>"
            f"<div><div class='nova-panel-label'>VL ACTUAL</div><div style='font-size:19px;font-weight:800;color:#edf5f2;margin-top:7px'>{selected_current_text}</div></div>"
            f"<div><div class='nova-panel-label'>FECHA DEL ÚLTIMO VL</div><div style='font-size:19px;font-weight:800;color:#edf5f2;margin-top:7px'>{selected_date_text}</div></div></div>",
            unsafe_allow_html=True,
        )

        hist_one = hist_df[hist_df["fund"] == selected].sort_values("date")
        if not hist_one.empty:
            y_min = float(hist_one["vl"].min())
            y_max = float(hist_one["vl"].max())
            pad = (y_max - y_min) * 0.08 if y_max != y_min else y_min * 0.05

            f = go.Figure(
                go.Scatter(
                    x=hist_one["date"],
                    y=hist_one["vl"],
                    mode="lines",
                    line=dict(color="#c8f169", width=2.7),
                    fill="tozeroy",
                    fillcolor="rgba(200,241,105,.07)",
                    hovertemplate="%{x|%d/%m/%Y}<br>%{y:.4f} €<extra></extra>",
                )
            )
            f.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=330,
                margin=dict(l=10, r=10, t=15, b=10),
                font=dict(color="#91a5a0"),
                xaxis=dict(showgrid=False),
                yaxis=dict(
                    gridcolor="#203038",
                    range=[y_min - pad, y_max + pad],
                    autorange=False,
                    fixedrange=False,
                ),
            )
            st.plotly_chart(f, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("No hay posiciones para mostrar.")


# ==========================================================
# INTELLIGENCE
# ==========================================================
elif page == "Intelligence":
    st.markdown(
        "<div class='nova-title'>Intelligence</div>"
        "<div class='nova-sub'>Lee el comportamiento de tu cartera desde diferentes ángulos.</div>",
        unsafe_allow_html=True,
    )
    if not resumen.empty:
        st.markdown(
            "<div class='nova-section'>Concentración y exposición</div>"
            "<div class='nova-caption'>Distribución relativa por posición. El área representa el peso de cada fondo.</div>",
            unsafe_allow_html=True,
        )
        tree = resumen[resumen["valor_actual"] > 0].copy()
        if not tree.empty:
            fig_tree = px.treemap(
                tree,
                path=["fund"],
                values="valor_actual",
                color="rentabilidad",
                color_continuous_scale=["#ff7185", "#182a2c", "#c8f169"],
                color_continuous_midpoint=0,
            )
            fig_tree.update_traces(
                textfont=dict(size=14),
                hovertemplate="<b>%{label}</b><br>Valor: %{value:,.2f} €<br>Peso: %{percentRoot:.1%}<extra></extra>",
            )
            fig_tree.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=370,
                autosize=True,
                margin=dict(l=8, r=28, t=12, b=12),
                font=dict(family="Manrope", color="#edf5f2"),
                coloraxis_colorbar=dict(title="Rentabilidad", ticksuffix="%"),
            )
            # Treemap: fija también la altura del componente Streamlit (no solo
            # la del layout Plotly) y evita que la rueda del ratón haga zoom.
            st.plotly_chart(
                fig_tree,
                use_container_width=True,
                height=370,
                config={
                    "displayModeBar": False,
                    "responsive": True,
                    "scrollZoom": False,
                    "doubleClick": False,
                },
                key="nova_concentration_treemap",
            )

    if not portfolio.empty:
        st.markdown(
            "<div class='nova-section'>Rendimiento mensual</div>"
            "<div class='nova-caption'>Resultado mensual estimado en euros y porcentaje sobre el valor previo.</div>",
            unsafe_allow_html=True,
        )
        hist_month = portfolio.copy()
        hist_month["year"] = hist_month["date"].dt.year
        hist_month["month"] = hist_month["date"].dt.month
        monthly = hist_month.groupby(["year", "month"], as_index=False).last().sort_values(["year", "month"])
        monthly["previous"] = monthly["value"].shift(1)
        monthly["monthly_pct"] = (monthly["profit"].diff() / monthly["previous"]) * 100
        monthly["monthly_eur"] = monthly["profit"].diff()
        if len(monthly):
            monthly.loc[monthly.index[0], "monthly_pct"] = (
                (monthly.iloc[0]["profit"] / monthly.iloc[0]["invested"] * 100) if monthly.iloc[0]["invested"] else 0
            )
            monthly.loc[monthly.index[0], "monthly_eur"] = monthly.iloc[0]["profit"]
            figm = go.Figure(
                go.Bar(
                    x=monthly["date"],
                    y=monthly["monthly_pct"],
                    marker_color=["#c8f169" if x >= 0 else "#ff7185" for x in monthly["monthly_pct"]],
                    customdata=monthly["monthly_eur"],
                    hovertemplate="%{x|%b %Y}<br><b>%{y:+.2f}%</b><br>%{customdata:+,.2f} €<extra></extra>",
                )
            )
            figm.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=330,
                margin=dict(l=10, r=10, t=15, b=10),
                font=dict(color="#91a5a0"),
                xaxis=dict(showgrid=False),
                yaxis=dict(gridcolor="#203038", ticksuffix="%"),
                shapes=[dict(type="line", x0=0, x1=1, xref="paper", y0=0, y1=0, line=dict(color="#71868b", width=1, dash="dot"))],
            )
            st.plotly_chart(figm, use_container_width=True, config={"displayModeBar": False})

            st.markdown(
                "<div class='nova-section'>Calendario de rentabilidad mensual (%)</div>"
                "<div class='nova-caption'>Matriz histórica por año y mes con el resultado acumulado anual.</div>",
                unsafe_allow_html=True,
            )

            meses_es = {
                1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic",
            }
            cal_df = monthly.copy()
            pivot_cal = cal_df.pivot(index="year", columns="month", values="monthly_pct")
            pivot_cal = pivot_cal.reindex(columns=list(range(1, 13)))
            pivot_cal = pivot_cal.rename(columns=meses_es)

            pivot_cal["Total Año"] = pivot_cal.apply(
                lambda r: ((np.prod([1 + (v / 100.0) for v in r.dropna()]) - 1) * 100)
                if not r.dropna().empty
                else np.nan,
                axis=1,
            )
            pivot_cal = pivot_cal.sort_index(ascending=False)
            pivot_cal.index.name = "Año"
            pivot_cal = pivot_cal.reset_index()

            cols_pct_cal = list(meses_es.values()) + ["Total Año"]
            cal_style = (
                pivot_cal.style
                .map(color_signed, subset=cols_pct_cal)
                .format({c: lambda x: f"{x:+.2f}%" if pd.notnull(x) else "—" for c in cols_pct_cal})
            )
            st.dataframe(cal_style, use_container_width=True, hide_index=True)

    st.markdown(
        "<div class='nova-section'>Pulso de las posiciones</div>"
        "<div class='nova-caption'>Variación del último valor liquidativo disponible frente a referencias anteriores.</div>",
        unsafe_allow_html=True,
    )
    pulse = final[["Fondo", "Fecha VL", "Días actualización", "1 día (%)", "7 días (%)", "1 mes (%)", "Rentabilidad (%)"]].copy()
    pulse = pulse.rename(columns={"Fecha VL": "Última actualización"})
    pct_cols = ["1 día (%)", "7 días (%)", "1 mes (%)", "Rentabilidad (%)"]
    pulse_style = pulse.style.map(color_signed, subset=pct_cols)
    st.dataframe(
        pulse_style,
        use_container_width=True,
        hide_index=True,
        column_config={c: st.column_config.NumberColumn(format="%.2f %%") for c in pct_cols},
    )


# ==========================================================
# ACTIVITY
# ==========================================================
else:
    st.markdown(
        "<div class='nova-title'>Activity</div>"
        "<div class='nova-sub'>El recorrido de tus aportaciones y el efecto que han tenido en cada posición.</div>",
        unsafe_allow_html=True,
    )
    fund_filter = st.selectbox(
        "Filtrar movimientos",
        ["Todos"] + sorted(df["fund"].dropna().unique().tolist()),
        label_visibility="collapsed",
        key="nova_activity_filter",
    )
    tx = df.copy() if fund_filter == "Todos" else df[df["fund"] == fund_filter].copy()
    tx = tx.sort_values("date", ascending=False)

    if not tx.empty:
        total_tx = float(tx["amount"].sum())
        n_tx = len(tx)
        ca, cb, cc = st.columns(3)
        for col, (lab, val, unit) in zip(
            [ca, cb, cc],
            [("MOVIMIENTOS", f"{n_tx}", ""), ("CAPITAL APORTADO", f"{total_tx:,.2f}", " €"), ("FONDOS DISTINTOS", f"{tx['fund'].nunique()}", "")],
        ):
            with col:
                st.markdown(
                    f"<div class='nova-panel'><div class='nova-panel-label'>{lab}</div><div class='nova-panel-value'>{val}{unit}</div></div>",
                    unsafe_allow_html=True,
                )

        st.markdown(
            "<div class='nova-section'>Historial de compras</div>"
            "<div class='nova-caption'>Cada punto representa una aportación sobre la evolución del valor liquidativo.</div>",
            unsafe_allow_html=True,
        )
        if fund_filter != "Todos":
            hist_one = hist_df[hist_df["fund"] == fund_filter].sort_values("date")
            if not hist_one.empty:
                figtx = go.Figure()
                figtx.add_trace(
                    go.Scatter(
                        x=hist_one["date"],
                        y=hist_one["vl"],
                        mode="lines",
                        name="Valor liquidativo",
                        line=dict(color="#c8f169", width=2.5),
                    )
                )
                figtx.add_trace(
                    go.Scatter(
                        x=tx["date"],
                        y=tx["price"],
                        mode="markers",
                        name="Compras",
                        marker=dict(size=10, color="#62c7e8", line=dict(color="#eaf5f2", width=1)),
                        customdata=tx[["amount", "units"]],
                        hovertemplate="%{x|%d/%m/%Y}<br>Compra: %{y:.4f} €<br>Importe: %{customdata[0]:,.2f} €<br>Participaciones: %{customdata[1]:.4f}<extra></extra>",
                    )
                )
                figtx.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=390,
                    margin=dict(l=10, r=10, t=15, b=10),
                    hovermode="closest",
                    font=dict(color="#91a5a0"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(gridcolor="#203038"),
                )
                st.plotly_chart(figtx, use_container_width=True, config={"displayModeBar": False})

        table = tx[
            ["date", "fund", "amount", "price", "current_price", "units", "valor_actual", "beneficio", "rentabilidad"]
        ].rename(
            columns={
                "date": "Fecha",
                "fund": "Fondo",
                "amount": "Importe (€)",
                "price": "VL compra (€)",
                "current_price": "VL actual (€)",
                "units": "Participaciones",
                "valor_actual": "Valor actual (€)",
                "beneficio": "Resultado (€)",
                "rentabilidad": "Rentabilidad (%)",
            }
        )
        table_style = table.style.map(color_signed, subset=["Resultado (€)", "Rentabilidad (%)"])
        st.dataframe(
            table_style,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Fecha": st.column_config.DateColumn(format="DD/MM/YYYY"),
                "Importe (€)": st.column_config.NumberColumn(format="%.2f €"),
                "VL compra (€)": st.column_config.NumberColumn(format="%.4f €"),
                "VL actual (€)": st.column_config.NumberColumn(format="%.4f €"),
                "Participaciones": st.column_config.NumberColumn(format="%.4f"),
                "Valor actual (€)": st.column_config.NumberColumn(format="%.2f €"),
                "Resultado (€)": st.column_config.NumberColumn(format="%.2f €"),
                "Rentabilidad (%)": st.column_config.NumberColumn(format="%.2f %%"),
            },
        )
    else:
        st.info("No hay aportaciones registradas para esta cartera.")

st.markdown(
    "<div style='margin-top:42px;padding-top:15px;border-top:1px solid #1d2b30;display:flex;justify-content:space-between;gap:10px;color:#647a75;font:10px \"DM Mono\",monospace;letter-spacing:1px'>"
    "<span>NOVA · WEALTH INTELLIGENCE</span><span>PRIVATE PORTFOLIO VIEW</span></div>",
    unsafe_allow_html=True,
)
