import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import streamlit as st
import plotly.graph_objects as go
import datetime
import numpy as np

# ==========================================================
# 🌌 INTERFAZ COMPLETA EN MODO OSCURO (CSS PREMIUM)
# ==========================================================
st.set_page_config(page_title="NOVA · Wealth Intelligence", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght=400;500;600;700&display=swap');
    
    html, body, [class*="css"], .main .block-container {
        font-family: 'Inter', sans-serif;
        color: #f8fafc !important;
    }
    
    .stApp, div[data-testid="stSidebar"] {
        background-color: #0f172a !important;
    }
    
    div[data-testid="stSidebar"] {
        border-right: 1px solid #1e293b;
    }
    div[data-testid="stSidebar"] p, div[data-testid="stSidebar"] h2, div[data-testid="stSidebar"] label {
        color: #f8fafc !important;
    }
    
    .main .block-container { padding-top: 1.5rem; }
    
    div[data-baseweb="select"] {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="select"] * {
        color: #f8fafc !important; 
        background-color: transparent !important;
    }
    ul[data-baseweb="menu"] {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    ul[data-baseweb="menu"] li {
        color: #f8fafc !important;
        background-color: #1e293b !important;
    }
    ul[data-baseweb="menu"] li:hover {
        background-color: #334155 !important; 
    }
    
    div[data-testid="stSidebar"] button {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
        color: #f8fafc !important;
    }
    div[data-testid="stSidebar"] button:hover {
        border-color: #3b82f6 !important;
        color: #3b82f6 !important;
    }
    
    div[data-testid="stFileUploader"] {
        background-color: #1e293b !important;
        border: 1px dashed #334155 !important;
        border-radius: 8px !important;
        padding: 10px !important;
    }
    div[data-testid="stFileUploader"] section {
        background-color: transparent !important;
    }
    div[data-testid="stFileUploader"] label {
        display: none !important; 
    }
    
    button[data-baseweb="tab"] p {
        color: #94a3b8 !important;
        font-size: 20px !important; 
        font-weight: 500 !important;
        padding: 4px 8px !important;
    }
    button[aria-selected="true"] p {
        color: #3b82f6 !important; 
        font-size: 20px !important; 
        font-weight: 700 !important; 
    }
    div[data-things="tab-border"] {
        background-color: #334155 !important;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("""
    <style>
    .financial-table-container {
        width: 100%;
        overflow-x: auto;
        border: 1px solid #334155;
        border-radius: 12px;
        background-color: #1e293b;
        margin-bottom: 25px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    table.financial-table {
        width: 100%;
        border-collapse: collapse;
        color: #f8fafc;
        font-size: 14px;
        text-align: center;
    }
    table.financial-table thead tr {
        background-color: #0f172a !important;
        border-bottom: 2px solid #334155;
    }
    table.financial-table th {
        padding: 14px 16px;
        font-weight: 700;
        text-transform: uppercase;
        font-size: 12px;
        letter-spacing: 0.5px;
        color: #cbd5e1 !important;
    }
    table.financial-table td {
        padding: 12px 16px;
        border-bottom: 0px solid #334155;
        font-weight: 500;
        vertical-align: middle;
    }
    table.financial-table tbody tr:last-child td {
        border-bottom: none;
    }
    table.financial-table tbody tr:nth-of-type(even) {
        background-color: #1a2333;
    }
    table.financial-table tbody tr:hover {
        background-color: #243146;
        transition: background-color 0.15s ease;
    }
    .pos-val { color: #10b981 !important; font-weight: 700; }
    .neg-val { color: #f43f5e !important; font-weight: 700; }
    .sparkline-container { display: flex; justify-content: center; align-items: center; }
    </style>
""", unsafe_allow_html=True)


# ==========================================================
# DESIGN SYSTEM — INVERSIONES / DARK WEALTH
# ==========================================================
st.markdown("""
<style>
:root {
  --app-bg: #080d18; --panel: #101a2b; --panel-2: #142137;
  --line: rgba(148,163,184,.13); --muted: #91a1b8;
  --text: #edf3fc; --blue: #5794ff; --green: #20c997; --red: #fb7185;
}
.stApp { background: radial-gradient(ellipse at 50% -18%, #172b4b 0%, #0b1423 38%, var(--app-bg) 76%) !important; color: var(--text); }
.main .block-container { max-width: 1600px; padding: 2.2rem 2.6rem 3rem; }
[data-testid="stHeader"] { background: rgba(8,13,24,.82); }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#0d1728 0%,#09111e 100%) !important; border-right: 1px solid var(--line); }
[data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #cbd6e6; }
[data-testid="stSidebar"] hr { border-color: var(--line); margin: 1.35rem 0; }
[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
[data-testid="stSidebar"] [data-testid="stFileUploader"] label { color: var(--muted) !important; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stTextInput"] input,
[data-testid="stDateInput"] input { background: #111e31 !important; border-color: #263750 !important; border-radius: 10px !important; }
.stButton > button { border-radius: 10px; min-height: 2.65rem; font-weight: 650; border: 1px solid #2b3c56; background: #14243a; color: #eaf2ff; transition: all .18s ease; }
.stButton > button:hover { border-color: var(--blue); color: white; box-shadow: 0 0 0 3px rgba(87,148,255,.10); }
.stButton > button[kind="primary"] { background: linear-gradient(135deg,#3478ed,#2563eb); border: 0; }
[data-testid="stFileUploader"] { background: rgba(20,33,55,.65); border: 1px dashed #344967; border-radius: 12px; }
[data-testid="stFileUploader"] section { background: transparent !important; }
/* KPI cards: retain existing HTML and elevate the visual treatment */
.stMarkdown div[style*="background-color: #1e293b"] { background: linear-gradient(145deg,#14233a 0%,#101a2b 100%) !important; border: 1px solid rgba(123,158,207,.20) !important; border-radius: 16px !important; box-shadow: 0 12px 30px rgba(0,0,0,.16), inset 0 1px 0 rgba(255,255,255,.025); }
/* Tabs as understated navigation */
[data-testid="stTabs"] { margin-top: 1.25rem; }
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 7px; border-bottom: 1px solid var(--line); padding-bottom: 9px; }
[data-testid="stTabs"] button[data-baseweb="tab"] { background: #101a2b; border: 1px solid transparent; border-radius: 10px; padding: 9px 14px; min-height: 42px; }
[data-testid="stTabs"] button[data-baseweb="tab"] p { color: #9aabc2 !important; font-size: 13px !important; font-weight: 600 !important; padding: 0 !important; }
[data-testid="stTabs"] button[aria-selected="true"] { background: rgba(59,130,246,.13) !important; border-color: rgba(87,148,255,.32) !important; }
[data-testid="stTabs"] button[aria-selected="true"] p { color: #8db8ff !important; font-size: 13px !important; font-weight: 700 !important; }
[data-testid="stTabs"] [data-testid="stTabHighlight"] { display: none; }
/* Content surfaces */
.financial-table-container { background: rgba(16,26,43,.88) !important; border: 1px solid var(--line) !important; border-radius: 15px !important; box-shadow: 0 14px 34px rgba(0,0,0,.12); }
table.financial-table { font-size: 12.5px !important; }
table.financial-table thead tr { background: #111e31 !important; }
table.financial-table th { color: #91a5c1 !important; font-size: 10px !important; letter-spacing: .8px !important; padding: 15px 13px !important; }
table.financial-table td { padding: 14px 13px !important; border-bottom: 1px solid rgba(148,163,184,.07) !important; }
table.financial-table tbody tr:nth-of-type(even) { background: rgba(255,255,255,.018) !important; }
table.financial-table tbody tr:hover { background: rgba(59,130,246,.075) !important; }
.pos-val { color: #34d399 !important; } .neg-val { color: #fb7185 !important; }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stPlotlyChart"] { background: rgba(16,26,43,.58); border: 1px solid var(--line); border-radius: 16px; padding: 8px 8px 0; }
[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] { scroll-margin-top: 20px; }
@media (max-width: 900px) { .main .block-container { padding: 1.2rem 1rem 2rem; } [data-testid="stTabs"] [data-baseweb="tab-list"] { overflow-x: auto; } }
</style>
""", unsafe_allow_html=True)

# ==========================================================
# INVERSIONES — COMPONENTES VISUALES V2
# ==========================================================
st.markdown("""
<style>
:root{--bg:#080d18;--surface:#101a2b;--surface2:#142238;--stroke:#23334b;--muted:#91a1b8;--white:#edf4ff;--blue:#5794ff;--green:#20c997;--red:#fb7185}
.stApp{background:radial-gradient(ellipse at 48% -15%,#1b3152 0%,#0b1423 38%,#080d18 78%)!important;color:var(--white)}
.main .block-container{max-width:1680px;padding:1.55rem 2.4rem 3.5rem}
[data-testid="stHeader"]{background:rgba(8,13,24,.82)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0d1728,#09111e)!important;border-right:1px solid rgba(148,163,184,.13)}
[data-testid="stSidebar"]>div:first-child{padding-top:1.35rem}
[data-testid="stSidebar"] hr{border-color:rgba(148,163,184,.13);margin:1.25rem 0}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#cbd6e6}
[data-testid="stSidebar"] label{color:#91a1b8!important}
.stButton>button{border:1px solid #2b3c56;border-radius:11px;background:#14243a;color:#eaf2ff;font-weight:650;min-height:2.7rem;transition:.18s}
.stButton>button:hover{border-color:#5794ff;color:#fff;box-shadow:0 0 0 3px #5794ff18}
.stButton>button[kind="primary"]{background:linear-gradient(135deg,#3478ed,#2458ce);border:0}
[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stTextInput"] input,[data-testid="stDateInput"] input{background:#111e31!important;border-color:#263750!important;border-radius:10px!important}
[data-testid="stFileUploader"]{background:#14213788;border:1px dashed #344967;border-radius:13px}
[data-testid="stFileUploader"] section{background:transparent!important}
/* Navegación */
[data-testid="stTabs"]{margin-top:1.5rem}
[data-testid="stTabs"] [data-baseweb="tab-list"]{gap:8px;border-bottom:1px solid #263750;padding:0 0 11px;overflow-x:auto}
[data-testid="stTabs"] button[data-baseweb="tab"]{background:#101a2b;border:1px solid #263750;border-radius:10px;padding:10px 16px;min-height:43px}
[data-testid="stTabs"] button[data-baseweb="tab"] p{color:#9aabc2!important;font-size:12px!important;font-weight:650!important;padding:0!important;white-space:nowrap}
[data-testid="stTabs"] button[aria-selected="true"]{background:#1b3558!important;border-color:#477ecb!important}
[data-testid="stTabs"] button[aria-selected="true"] p{color:#a9cbff!important;font-size:12px!important;font-weight:750!important}
[data-testid="stTabs"] [data-testid="stTabHighlight"]{display:none}
/* Superficies y tablas */
.financial-table-container{background:linear-gradient(145deg,#111e31,#0e1828)!important;border:1px solid #263750!important;border-radius:15px!important;box-shadow:0 16px 38px #0003;overflow:hidden}
table.financial-table{font-size:12.5px!important;border-collapse:separate!important;border-spacing:0!important}
table.financial-table thead tr{background:#16253b!important}
table.financial-table th{color:#9eb2cf!important;font-size:10px!important;letter-spacing:.8px!important;padding:16px 13px!important;white-space:nowrap}
table.financial-table td{padding:14px 13px!important;border-bottom:1px solid #ffffff0b!important;white-space:nowrap}
table.financial-table tbody tr:nth-child(even){background:#ffffff08!important}
table.financial-table tbody tr:hover{background:#5794ff12!important}
.pos-val{color:#34d399!important;font-weight:750}.neg-val{color:#fb7185!important;font-weight:750}
[data-testid="stDataFrame"],[data-testid="stPlotlyChart"]{border:1px solid #263750;border-radius:15px;overflow:hidden;background:#101a2b80}
[data-testid="stPlotlyChart"]{padding:8px 8px 0}
[data-testid="stAlert"]{border-radius:12px}
/* KPIs legacy + nuevos */
.kpi-card{background:linear-gradient(145deg,#172943,#101a2b);border:1px solid #2a405e;border-radius:16px;padding:19px 20px;min-height:126px;box-shadow:0 12px 30px #0003;position:relative;overflow:hidden}
.kpi-card:after{content:"";position:absolute;width:110px;height:110px;border-radius:50%;right:-42px;top:-50px;background:#5794ff12}
.kpi-label{font-size:10px;letter-spacing:1.15px;text-transform:uppercase;color:#91a6c4;font-weight:750}
.kpi-value{font-size:25px;line-height:1.25;font-weight:780;letter-spacing:-.7px;color:#f1f6ff;margin-top:10px}
.kpi-foot{font-size:11px;color:#91a1b8;margin-top:6px}
.section-head{display:flex;justify-content:space-between;align-items:end;gap:12px;margin:26px 0 13px}
.section-title{font-size:17px;font-weight:750;color:#eaf2ff;letter-spacing:-.35px}
.section-sub{font-size:11px;color:#8296b4;margin-top:4px}
.panel-label{font-size:10px;letter-spacing:1px;color:#8fa5c4;text-transform:uppercase;font-weight:750}
@media(max-width:900px){.main .block-container{padding:1rem .85rem 2rem}.kpi-value{font-size:21px}[data-testid="stTabs"] [data-baseweb="tab-list"]{gap:5px}}
</style>
""", unsafe_allow_html=True)

def section_heading(title, subtitle=""):
    st.markdown(f'<div class="section-head"><div><div class="section-title">{title}</div><div class="section-sub">{subtitle}</div></div></div>', unsafe_allow_html=True)

def generate_sparkline_svg(values):
    if not isinstance(values, list) or len(values) < 2:
        return ""
    try:
        values = [float(v) for v in values]
    except:
        return ""
    
    min_v, max_v = min(values), max(values)
    rng = max_v - min_v if max_v != min_v else 1
    
    referencia = values[0]
    pct_referencia = 100 - (((referencia - min_v) / rng) * 100)
    pct_referencia = max(5, min(95, pct_referencia))
    
    width, height = 120, 30
    padding = 2
    
    points = []
    for i, v in enumerate(values):
        x = padding + (i / (len(values) - 1)) * (width - 2 * padding)
        y = (height - padding) - ((v - min_v) / rng) * (height - 2 * padding)
        points.append(f"{x},{y}")
    
    polyline_str = " ".join(points)
    color_final = "#10b981" if values[-1] >= values[0] else "#f43f5e"
    gradient_id = f"grad_{abs(hash(polyline_str))}"
    
    svg = f"""
    <div class="sparkline-container">
        <svg width="{width}" height="{height}">
            <defs>
                <linearGradient id="{gradient_id}" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#10b981" />
                    <stop offset="{pct_referencia}%" stop-color="#10b981" />
                    <stop offset="{pct_referencia}%" stop-color="#f43f5e" />
                    <stop offset="100%" stop-color="#f43f5e" />
                </linearGradient>
            </defs>
            <line x1="{padding}" y1="{(height-padding)-((referencia-min_v)/rng)*(height-2*padding)}" x2="{width-padding}" y2="{(height-padding)-((referencia-min_v)/rng)*(height-2*padding)}" stroke="rgba(148, 163, 184, 0.15)" stroke-width="1" stroke-dasharray="2,2" />
            <polyline fill="none" stroke="url(#{gradient_id})" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" points="{polyline_str}"/>
            <circle cx="{points[-1].split(',')[0]}" cy="{points[-1].split(',')[1]}" r="2.5" fill="{color_final}"/>
        </svg>
    </div>
    """
    return svg

def render_financial_table(df_styled, cols_color_render=None):
    df_clean = df_styled.dropna(how='all').reset_index(drop=True)
    html_table = f'<div class="financial-table-container"><table class="financial-table"><thead><tr>'
    for col in df_clean.columns:
        html_table += f'<th>{col}</th>'
    html_table += '</tr></thead><tbody>'
    
    for _, row in df_clean.iterrows():
        if row.astype(str).str.strip().eq("").all():
            continue
        html_table += '<tr>'
        for col in df_clean.columns:
            val = row[col]
            if isinstance(val, list):
                sparkline_content = generate_sparkline_svg(val)
                html_table += f'<td>{sparkline_content}</td>'
                continue
                
            val_str = str(val).strip()
            if val_str == "nan" or val_str == "None" or val_str == "-":
                val_str = "-"
            cell_class = ""
            if cols_color_render and col in cols_color_render and val_str != "-":
                if "-" in val_str:
                    cell_class = ' class="neg-val"'
                elif val_str != "0.00 %" and val_str != "0.00 €" and any(char.isdigit() for char in val_str):
                    cell_class = ' class="pos-val"'
            html_table += f'<td{cell_class}>{val_str}</td>'
        html_table += '</tr>'
    html_table += '</tbody></table></div>'
    st.write(html_table, unsafe_allow_html=True)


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
    "Arancha": {"aportaciones": "Aportaciones_C"}
}

@st.cache_data(ttl=300)
def load_fondos_dict():
    try:
        sh = client.open_by_key(SPREADSHEET_ID)
        ws = sh.worksheet("Fondos")
        df_f = pd.DataFrame(ws.get_all_records())
        return dict(zip(df_f["isin"].astype(str).str.strip(), df_f["fondo"].astype(str).str.strip()))
    except:
        return {}

isin_to_fund_global = load_fondos_dict()

# ========================================================
# SIDEBAR CON PROCESAMIENTO SEGURO DEL CSV
# ========================================================
with st.sidebar:
    st.markdown("""<div style="display:flex;align-items:center;gap:11px;padding:4px 0 18px 0;">
      <div style="width:38px;height:38px;border-radius:12px;background:#c8f169;display:flex;align-items:center;justify-content:center;color:#0b1308;font-size:19px;font-weight:900;">N</div>
      <div><div style="font-size:15px;font-weight:800;color:#edf5f2;letter-spacing:1.5px;">NOVA</div><div style="font-size:10px;color:#829994;letter-spacing:1.2px;">WEALTH INTELLIGENCE</div></div>
    </div>""", unsafe_allow_html=True)
    st.markdown("<h2 style='font-size: 16px; font-weight: 600; color: #f8fafc; margin-bottom: 10px; margin-top: 10px;'>👤 Cartera Activa</h2>", unsafe_allow_html=True)
    usuario = st.selectbox("Elige cartera", ["Adrian", "Oscar", "Arancha"], label_visibility="collapsed")
    
    st.markdown("<hr style='border-color: #1e293b;'>", unsafe_allow_html=True)
    st.markdown("<h2 style='font-size: 15px; font-weight: 600; color: #f8fafc; margin-bottom: 5px;'>📥 Importar Órdenes CSV</h2>", unsafe_allow_html=True)
    
    archivo_csv = st.file_uploader("Subir CSV", type=["csv"], label_visibility="collapsed", key="uploader_csv")
    
    if archivo_csv is not None:
        try:
            nuevo_df = pd.read_csv(archivo_csv, sep=';', dtype=str)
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
                            fecha_norm = pd.to_datetime(fecha_raw, dayfirst=True).strftime('%Y-%m-%d')
                        except:
                            fecha_norm = fecha_raw
                        isin_norm = str(r.get("isin", "")).strip()
                        try:
                            amount_raw = str(r.get("amount", "0")).replace(",", ".")
                            importe_norm = round(float(amount_raw), 2)
                        except:
                            importe_norm = 0.0
                        registros_existentes.add((fecha_norm, isin_norm, importe_norm))
                
                filas_para_subir = []
                resumen_vista = []
                
                for _, fila in nuevo_df.iterrows():
                    f_orden = str(fila["Fecha de la orden"]).strip()
                    try:
                        f_orden_norm = pd.to_datetime(f_orden, dayfirst=True).strftime('%Y-%m-%d')
                    except:
                        f_orden_norm = f_orden
                    isin_clean = str(fila["ISIN"]).strip()
                    importe_val = round(float(fila["Importe estimado"]), 2)
                    precio_val = round(float(fila["price"]), 4)
                    nombre_fondo = isin_to_fund_global.get(isin_clean, "Desconocido")
                    
                    llave_fila = (f_orden_norm, isin_clean, importe_val)
                    es_duplicado = llave_fila in registros_existentes
                    duplicado = "⚠️ Ya existe" if es_duplicado else "✅ Nueva"
                    
                    if not es_duplicado:
                        filas_para_subir.append([
                            f_orden, 
                            float(importe_val), 
                            float(precio_val), 
                            nombre_fondo, 
                            isin_clean
                        ])
                    resumen_vista.append({"Fondo": nombre_fondo, "Importe": f"{importe_val:.2f} €", "Estado": duplicado})
                
                df_resumen = pd.DataFrame(resumen_vista)
                st.markdown("<p style='font-size: 13px; font-weight: 600; color: #cbd5e1; margin-top: 10px;'>📋 Resumen de carga detectado:</p>", unsafe_allow_html=True)
                st.dataframe(df_resumen, use_container_width=True, hide_index=True)
                
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("👍 Validar y Subir", use_container_width=True, type="primary"):
                        if len(filas_para_subir) == 0:
                            st.sidebar.warning("⚠️ No hay filas nuevas que subir. Todas ya existen.")
                        else:
                            with st.spinner(f"Subiendo {len(filas_para_subir)} registros nuevos..."):
                                ws_check.append_rows(filas_para_subir, value_input_option="USER_ENTERED")
                                st.sidebar.success(f"¡{len(filas_para_subir)} filas subidas con éxito!")
                                st.cache_data.clear()
                                st.rerun()
                with c2:
                    if st.button("❌ Cancelar", use_container_width=True):
                        st.cache_data.clear()
                        st.rerun()
                        
        except Exception as e:
            st.sidebar.error(f"Error al analizar el archivo temporal: {str(e)}")

    st.markdown("<hr style='border-color: #1e293b;'>", unsafe_allow_html=True)
    if st.button("🔄 Actualizar Cotizaciones", use_container_width=True):
        with st.spinner("Conectando con mercados..."):
            actualizar_valores()
        st.sidebar.success("Datos actualizados")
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
            df_data["price"] = df_data["price"].astype(str).str.replace(",", ".").str.strip()
            df_data["price"] = pd.to_numeric(df_data["price"], errors="coerce")
    return df_data

@st.cache_data(ttl=300)
def load_fondos():
    sh = client.open_by_key(SPREADSHEET_ID)
    ws = sh.worksheet("Fondos")
    return pd.DataFrame(ws.get_all_records())

fondos = load_fondos()
isin_to_fund = dict(zip(fondos["isin"], fondos["fondo"]))
fondos = fondos.sort_values("orden")
orden_fondos = fondos["fondo"].tolist()
orden_dict = dict(zip(fondos["fondo"], fondos["orden"]))

@st.cache_data(ttl=300)
def load_prices():
    sh = client.open_by_key(SPREADSHEET_ID)
    ws = sh.worksheet("HistoricoVL")
    data = ws.get_all_values()
    df = pd.DataFrame(data[1:], columns=data[0])
    
    df["vl"] = df["vl"].astype(str).str.replace(",", ".").str.strip()
    df["vl"] = pd.to_numeric(df["vl"], errors="coerce")
    
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "vl", "isin"])
    df = df.sort_values(["isin", "date"])
    latest = df.groupby("isin").tail(1)
    return dict(zip(latest["isin"], latest["vl"])), df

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
df["rentabilidad"] = (df["beneficio"] / df["amount"]) * 100
df["units"] = df["amount"] / df["price"]

resumen = (
    df.groupby("fund")
      .agg(invertido=("amount", "sum"), valor_actual=("valor_actual", "sum"), beneficio=("beneficio", "sum"))
      .reset_index()
)
resumen["rentabilidad"] = resumen["beneficio"] / resumen["invertido"] * 100

resumen["isin_temp"] = resumen["fund"].map({v: k for k, v in isin_to_fund.items()})
resumen["Precio VL"] = resumen["isin_temp"].map(price_map)
resumen = resumen.drop(columns=["isin_temp"])

last_dates = (
    hist_df.loc[hist_df.groupby("fund")["date"].idxmax()][["fund", "date"]]
    .rename(columns={"date": "last_date"})
)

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

metrics = hist_df.groupby(["fund", "isin"]).apply(calc_changes).reset_index()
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
hist_df["fund"] = hist_df["isin"].map(isin_to_fund)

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

sparklines_dict = {}
for f in funds:
    f_hist = hist_df_lookup[hist_df_lookup["fund"] == f].sort_values("date").reset_index(drop=True)
    if not f_hist.empty:
        last_date = f_hist["date"].iloc[-1]
        month_date = last_date - pd.Timedelta(days=30)
        month_data = f_hist[f_hist["date"] <= month_date]
        if not month_data.empty:
            start_date = month_data.iloc[-1]["date"]
        else:
            start_date = f_hist.iloc[0]["date"]
        sparklines_dict[f] = f_hist[f_hist["date"] >= start_date]["vl"].tolist()
    else:
        sparklines_dict[f] = []

final["Tendencia (1m)"] = final["fund"].map(sparklines_dict)

final = final.rename(columns={
    "fund": "Fondo", "invertido": "Invertido", "valor_actual": "Valor actual", "beneficio": "Ganancia",
    "rentabilidad": "Rentabilidad (%)", "%_1d": "1 día (%)", "%_7d": "7 días (%)", "%_30d": "1 mes (%)",
    "last_date": "Última actualización"
})

dense["date"] = pd.to_datetime(dense["date"])
portfolio = dense.groupby("date", as_index=False).agg(invested=("cum_invested", "sum"), value=("market_value", "sum")).sort_values("date").reset_index(drop=True)
portfolio = portfolio.dropna(subset=["value"])
portfolio = portfolio.iloc[:-1].copy()
portfolio = portfolio[portfolio["value"] > 0]
portfolio["profit"] = portfolio["value"] - portfolio["invested"]

portfolio["1d (€)"] = portfolio["profit"].diff(1)
portfolio["1d (%)"] = (portfolio["1d (€)"] / portfolio["value"].shift(1)) * 100


last = portfolio.iloc[-1] if not portfolio.empty else {"value": 0, "invested": 0, "profit": 0, "1d (%)": 0, "1d (€)": 0, "date": pd.Timestamp.today()}

datos_circular = final.copy()
datos_circular["Valor actual"] = pd.to_numeric(
    datos_circular["Valor actual"].astype(str).str.replace(" €", "").str.replace(",", ""), 
    errors="coerce"
)

# ==========================================================
# CÁLCULO DE VARIACIÓN MENSUAL (MTD) - ¡SPARKLINE ALINEADO!
# ==========================================================
var_mensual_porcentaje = 0.0
var_mensual_euros = 0.0
valores_mes = []

if not portfolio.empty:
    portfolio["date_dt"] = pd.to_datetime(portfolio["date"])
    
    # 1. Agrupar por año y mes para obtener los cierres mensuales
    cierres_m = portfolio.sort_values("date_dt").groupby([portfolio["date_dt"].dt.year, portfolio["date_dt"].dt.month]).last().reset_index(drop=True)
    
    if not cierres_m.empty:
        cierre_actual = cierres_m.iloc[-1]
        
        if len(cierres_m) >= 2:
            # Caso normal: Comparación contra el último día del MES ANTERIOR
            cierre_anterior = cierres_m.iloc[-2]
            
            var_mensual_euros = cierre_actual["profit"] - cierre_anterior["profit"]
            var_mensual_porcentaje = (var_mensual_euros / cierre_anterior["value"]) * 100 if cierre_anterior["value"] else 0.0
            
            # CORRECCIÓN SPARKLINE: Filtramos desde la fecha exacta del cierre anterior inclusive
            portfolio_mes = portfolio[portfolio["date_dt"] >= cierre_anterior["date_dt"]].sort_values("date_dt")
        else:
            # Si es el primer mes histórico de la cuenta
            var_mensual_euros = cierre_actual["profit"]
            var_mensual_porcentaje = (var_mensual_euros / cierre_actual["invested"]) * 100 if cierre_actual["invested"] else 0.0
            
            portfolio_mes = portfolio[
                (portfolio["date_dt"].dt.year == cierre_actual["date_dt"].year) & 
                (portfolio["date_dt"].dt.month == cierre_actual["date_dt"].month)
            ].sort_values("date_dt")
        
        if not portfolio_mes.empty:
            valores_mes = portfolio_mes["value"].tolist()



# ==========================================================
# INVERSIONES — NOVA / WEALTH INTELLIGENCE
# Nueva experiencia de navegación y visualización
# ==========================================================
import plotly.express as px

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{
 --bg:#070b10;--surface:#0d141d;--surface2:#111c27;--line:#1d2b37;
 --text:#edf5f2;--muted:#82949a;--lime:#c8f169;--mint:#63e6be;
 --red:#ff7185;--green:#63e6be;--cyan:#62c7e8;
}
html,body,[class*="css"]{font-family:'Manrope',sans-serif}
.stApp{background:radial-gradient(ellipse at 75% -15%,#18332d 0%,#0b1518 24%,#070b10 65%)!important;color:var(--text)}
.main .block-container{max-width:1700px;padding:1.6rem 3.2rem 4rem}
[data-testid="stHeader"]{background:rgba(7,11,16,.88)}
[data-testid="stSidebar"]{background:#090f14!important;border-right:1px solid #1c2a30}
[data-testid="stSidebar"]>div:first-child{padding:1.4rem 1rem}
[data-testid="stSidebar"] hr{border-color:#1d2b37}
[data-testid="stSidebar"] label{color:#8da09e!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div,
[data-testid="stSidebar"] input{background:#101a20!important;border:1px solid #263a3c!important;border-radius:10px!important}
[data-testid="stFileUploader"]{background:#101a20;border:1px dashed #344a45;border-radius:12px}
[data-testid="stFileUploader"] section{background:transparent!important}
.stButton>button{background:#17251f;border:1px solid #34483c;color:#eaf5e9;border-radius:10px;font-weight:700;min-height:2.65rem}
.stButton>button:hover{border-color:var(--lime);color:var(--lime)}
.stButton>button[kind="primary"]{background:var(--lime);color:#10170b;border:0}
[data-testid="stRadio"]>label{display:none}
div[role="radiogroup"]{gap:7px;background:#0c1419;border:1px solid #1c2b30;padding:6px;border-radius:14px;width:max-content;max-width:100%}
div[role="radiogroup"] label{background:transparent;border-radius:9px;padding:7px 15px;color:#91a5a3!important}
div[role="radiogroup"] label:has(input:checked){background:#c8f169;color:#10170b!important}
div[role="radiogroup"] label:has(input:checked) p{color:#10170b!important;font-weight:800}
div[role="radiogroup"] label p{font-size:12px;font-weight:700}
[data-testid="stPlotlyChart"]{background:#0d151b;border:1px solid #1b2b30;border-radius:18px;padding:9px}
[data-testid="stDataFrame"]{border:1px solid #203137;border-radius:14px;overflow:hidden}
[data-testid="stAlert"]{border-radius:12px}
[data-testid="stSelectbox"] [data-baseweb="select"]>div{background:#101a20!important;border:1px solid #263a3c!important;border-radius:10px!important}
hr{border-color:#1c2b30!important}
.nova-eyebrow{font:500 10px 'DM Mono',monospace;letter-spacing:2.3px;color:#a6c76b;text-transform:uppercase}
.nova-title{font-size:clamp(28px,3vw,43px);line-height:1.08;font-weight:800;letter-spacing:-1.9px;color:#f0f7f1;margin:8px 0}
.nova-sub{font-size:13px;color:#819493;line-height:1.6}
.nova-hero{background:linear-gradient(115deg,#14251f 0%,#101b1d 53%,#101820 100%);border:1px solid #30463a;border-radius:22px;padding:28px 30px;position:relative;overflow:hidden;min-height:210px}
.nova-hero:after{content:'';position:absolute;width:310px;height:310px;border:1px solid #c8f16920;border-radius:50%;right:-75px;top:-145px;box-shadow:0 0 0 35px #c8f16908,0 0 0 75px #c8f16905}
.nova-balance-label{font:500 10px 'DM Mono',monospace;letter-spacing:1.7px;color:#9eb3a4}
.nova-balance{font-size:clamp(36px,4.6vw,61px);font-weight:800;letter-spacing:-2.7px;color:#f3f9f2;margin:9px 0 6px}
.nova-change{font:600 13px 'DM Mono',monospace;color:#c8f169}
.nova-positive{color:#63e6be!important}
.nova-negative{color:#ff7185!important}
.nova-neutral{color:#aabbb2!important}
.nova-pill{display:inline-flex;align-items:center;gap:6px;padding:5px 9px;border-radius:7px;font:600 10px 'DM Mono',monospace;white-space:nowrap}
.nova-pill.up{background:#63e6be18;color:#63e6be;border:1px solid #63e6be30}
.nova-pill.down{background:#ff718518;color:#ff7185;border:1px solid #ff718530}
.nova-pill.flat{background:#aabbb212;color:#aabbb2;border:1px solid #aabbb225}
.nova-panel-value.positive{color:#63e6be}
.nova-panel-value.negative{color:#ff7185}
[data-testid="stDataFrame"] [data-testid="glideDataEditor"]{background:#0d151b}

.nova-panel{background:linear-gradient(145deg,#101a20,#0c141a);border:1px solid #1d3035;border-radius:17px;padding:19px 20px;height:100%}
.nova-panel-label{font:500 10px 'DM Mono',monospace;letter-spacing:1.4px;color:#829994;text-transform:uppercase}
.nova-panel-value{font-size:23px;font-weight:800;letter-spacing:-.7px;color:#edf5f2;margin-top:12px}
.nova-panel-foot{font-size:11px;color:#82949a;margin-top:5px}
.nova-section{font-size:18px;font-weight:800;letter-spacing:-.5px;color:#eaf4ef;margin:28px 0 5px}
.nova-caption{font-size:11px;color:#7f9290;margin-bottom:13px}
.nova-mono{font-family:'DM Mono',monospace}
.nova-tag{display:inline-block;padding:6px 9px;border-radius:7px;background:#c8f16915;color:#c8f169;font:500 10px 'DM Mono',monospace;letter-spacing:.7px}
.nova-line{height:1px;background:#1d2b30;margin:19px 0}
@media(max-width:900px){.main .block-container{padding:1rem .8rem 2rem}.nova-hero{padding:22px}.nova-balance{font-size:38px}div[role="radiogroup"]{width:100%;overflow-x:auto}}
</style>
""", unsafe_allow_html=True)

# Encabezado y navegación principal
st.markdown("<div class='nova-eyebrow'>NOVA <span style='color:#526b5b'>/</span> PRIVATE WEALTH PLATFORM</div>", unsafe_allow_html=True)
nav = st.radio("Sección", ["◈  Overview", "▦  Portfolio", "⌁  Intelligence", "⇄  Activity"], horizontal=True, label_visibility="collapsed", key="nova_navigation")
page = nav.split("  ",1)[1]

# Datos base normalizados para los paneles
total_value = float(last["value"]) if len(portfolio) else 0.0
total_invested = float(last["invested"]) if len(portfolio) else 0.0
total_profit = float(last["profit"]) if len(portfolio) else 0.0
total_return = (total_profit / total_invested * 100) if total_invested else 0.0
prev_value = float(portfolio["value"].iloc[-2]) if len(portfolio) > 1 else total_value
daily_eur = total_value - prev_value
daily_pct = (daily_eur / prev_value * 100) if prev_value else 0.0
positive = total_profit >= 0
accent = "#c8f169" if positive else "#ff7185"
value_fmt = f"{total_value:,.2f} €"
profit_fmt = f"{total_profit:+,.2f} €"
return_fmt = f"{total_return:+.2f}%"
asof = pd.to_datetime(last["date"]).strftime("%d %b %Y") if len(portfolio) else "Sin datos"

def color_signed(value):
    """Color semántico para resultados y rentabilidades: verde positivo, rojo negativo."""
    try:
        value = float(value)
        return "color: #63e6be; font-weight: 700" if value > 0 else ("color: #ff7185; font-weight: 700" if value < 0 else "color: #aabbb2")
    except (TypeError, ValueError):
        return ""

# OVERVIEW
if page == "Overview":
    st.markdown("<div class='nova-title'>Tu patrimonio,<br>en perspectiva.</div><div class='nova-sub'>Una lectura clara de lo que tienes, cómo evoluciona y qué está impulsando tus resultados.</div>", unsafe_allow_html=True)
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.7,1], gap="medium")
    with left:
        st.markdown(f"""
        <div class='nova-hero'>
          <div class='nova-balance-label'>VALOR TOTAL DE CARTERA · {usuario.upper()}</div>
          <div class='nova-balance'>{value_fmt}</div>
          <div class='nova-change' style='color:{'#63e6be' if positive else '#ff7185'}'>{'▲' if positive else '▼'} &nbsp; {profit_fmt} &nbsp; ({return_fmt}) <span style='color:#829994;font-weight:400'>desde el capital aportado</span></div>
          <div style='position:absolute;bottom:22px;right:28px;color:#91a69b;font:10px DM Mono;z-index:1'>ACTUALIZADO · {asof.upper()}</div>
        </div>""", unsafe_allow_html=True)
    with right:
        st.markdown(f"""
        <div class='nova-panel' style='min-height:210px'>
          <div class='nova-panel-label'>Movimiento diario estimado</div>
          <div class='nova-panel-value' style='color:{'#63e6be' if daily_eur>0 else '#ff7185' if daily_eur<0 else '#aabbb2'}'>{'▲' if daily_eur>0 else '▼' if daily_eur<0 else '—'} {daily_eur:+,.2f} €</div>
          <div class='nova-panel-foot'><span style='color:{'#63e6be' if daily_pct>0 else '#ff7185' if daily_pct<0 else '#aabbb2'}'>{daily_pct:+.2f}%</span> respecto al último registro disponible</div>
          <div class='nova-line'></div>
          <div class='nova-panel-label'>Capital aportado</div>
          <div style='font-size:20px;font-weight:800;color:#edf5f2;margin-top:7px'>{total_invested:,.2f} €</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div class='nova-section'>Trayectoria del patrimonio</div><div class='nova-caption'>Valor de mercado frente a las aportaciones acumuladas</div>", unsafe_allow_html=True)
    if not portfolio.empty:
        period = st.selectbox("Ventana temporal", ["Todo el histórico","12 meses","6 meses","90 días","Año actual"], index=0, label_visibility="collapsed", key="nova_period")
        chart_data = portfolio.copy()
        end_date = chart_data["date"].max()
        if period == "12 meses": chart_data = chart_data[chart_data["date"] >= end_date - pd.DateOffset(months=12)]
        elif period == "6 meses": chart_data = chart_data[chart_data["date"] >= end_date - pd.DateOffset(months=6)]
        elif period == "90 días": chart_data = chart_data[chart_data["date"] >= end_date - pd.Timedelta(days=90)]
        elif period == "Año actual": chart_data = chart_data[chart_data["date"].dt.year == end_date.year]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=chart_data["date"],y=chart_data["value"],name="Patrimonio",mode="lines",line=dict(color=("#63e6be" if total_profit>=0 else "#ff7185"),width=3),fill="tozeroy",fillcolor=("rgba(99,230,190,.09)" if total_profit>=0 else "rgba(255,113,133,.09)"),hovertemplate="%{x|%d %b %Y}<br><b>%{y:,.2f} €</b><extra></extra>"))
        fig.add_trace(go.Scatter(x=chart_data["date"],y=chart_data["invested"],name="Aportaciones",mode="lines",line=dict(color="#71868b",width=1.5,dash="dot"),hovertemplate="%{x|%d %b %Y}<br>%{y:,.2f} €<extra></extra>"))
        fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=390,margin=dict(l=12,r=20,t=18,b=12),hovermode="x unified",font=dict(family="Manrope",color="#91a5a0"),legend=dict(orientation="h",y=1.12,x=0),xaxis=dict(showgrid=False),yaxis=dict(showgrid=True,gridcolor="#203038",tickprefix="€ ",tickformat=",.0f"))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    else:
        st.info("Todavía no hay histórico suficiente para mostrar la evolución.")

    c1,c2,c3 = st.columns(3)
    for col,(label,val,foot,cls) in zip([c1,c2,c3],[
        ("RENTABILIDAD TOTAL",return_fmt,"Sobre el capital aportado","positive" if total_return>0 else "negative" if total_return<0 else ""),
        ("RESULTADO ACUMULADO",profit_fmt,"Beneficio o pérdida latente","positive" if total_profit>0 else "negative" if total_profit<0 else ""),
        ("FONDOS EN CARTERA",str(len(resumen)),"Posiciones con movimientos registrados","")]):
        with col:
            st.markdown(f"<div class='nova-panel'><div class='nova-panel-label'>{label}</div><div class='nova-panel-value {cls}'>{val}</div><div class='nova-panel-foot'>{foot}</div></div>",unsafe_allow_html=True)

    st.markdown("<div class='nova-section'>Mapa de posiciones</div><div class='nova-caption'>Las posiciones que más contribuyen al valor total de la cartera</div>",unsafe_allow_html=True)
    mix = resumen.copy()
    mix = mix[mix["valor_actual"].fillna(0)>0].sort_values("valor_actual",ascending=False)
    if not mix.empty:
        col_a,col_b = st.columns([1.05,1.4],gap="large")
        with col_a:
            fig_d = go.Figure(go.Pie(labels=mix["fund"],values=mix["valor_actual"],hole=.78,sort=False,textinfo="none",marker=dict(colors=["#c8f169","#63e6be","#62c7e8","#b59cff","#f3b86b","#ee8ca6","#7f9da8"],line=dict(color="#0d151b",width=3)),hovertemplate="<b>%{label}</b><br>%{value:,.2f} €<br>%{percent}<extra></extra>"))
            fig_d.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=310,margin=dict(l=5,r=5,t=5,b=5),showlegend=True,legend=dict(font=dict(size=10,color="#aabbb2")),annotations=[dict(text=f"{total_value:,.0f} €",x=.5,y=.5,font=dict(size=17,color="#edf5f2"),showarrow=False)])
            st.plotly_chart(fig_d,use_container_width=True,config={"displayModeBar":False})
        with col_b:
            for _,r in mix.head(7).iterrows():
                weight = (r["valor_actual"]/total_value*100) if total_value else 0
                st.markdown(f"""<div style='padding:10px 0;border-bottom:1px solid #1d2b30'>
                <div style='display:flex;justify-content:space-between;gap:12px'><span style='font-size:12px;font-weight:700;color:#e6f0e9'>{r['fund']}</span><span class='nova-mono' style='font-size:11px;color:#dce9df'>{r['valor_actual']:,.2f} €</span></div>
                <div style='height:4px;background:#25343a;border-radius:8px;margin:8px 0'><div style='height:100%;width:{min(weight,100):.2f}%;background:#c8f169;border-radius:8px'></div></div>
                <div style='font:10px DM Mono;color:#829994'>{weight:.1f}% DEL PATRIMONIO</div></div>""",unsafe_allow_html=True)

# PORTFOLIO
elif page == "Portfolio":
    st.markdown("<div class='nova-title'>Portfolio</div><div class='nova-sub'>Cada posición, sus resultados y su peso real dentro de tu patrimonio.</div>",unsafe_allow_html=True)
    st.markdown("<div style='height:15px'></div>",unsafe_allow_html=True)
    positions = resumen.copy().sort_values("valor_actual",ascending=False)
    if not positions.empty:
        positions["Peso"] = positions["valor_actual"]/positions["valor_actual"].sum()*100
        positions["Rentabilidad"] = positions["rentabilidad"]
        positions["Resultado"] = positions["beneficio"]
        show = positions[["fund","valor_actual","invertido","beneficio","rentabilidad","Peso"]].rename(columns={"fund":"Fondo","valor_actual":"Valor actual (€)","invertido":"Aportado (€)","beneficio":"Resultado (€)","rentabilidad":"Rentabilidad (%)","Peso":"Peso (%)"})
        styled_show=show.style.map(color_signed,subset=["Resultado (€)","Rentabilidad (%)"])
        st.dataframe(styled_show,use_container_width=True,hide_index=True,column_config={
            "Valor actual (€)":st.column_config.NumberColumn(format="%.2f €"),
            "Aportado (€)":st.column_config.NumberColumn(format="%.2f €"),
            "Resultado (€)":st.column_config.NumberColumn(format="%.2f €"),
            "Rentabilidad (%)":st.column_config.NumberColumn(format="%.2f %%"),
            "Peso (%)":st.column_config.ProgressColumn(min_value=0,max_value=100,format="%.1f %%")
        })
        st.markdown("<div class='nova-section'>Explorar una posición</div><div class='nova-caption'>Análisis individual del fondo seleccionado</div>",unsafe_allow_html=True)
        selected = st.selectbox("Seleccionar fondo",positions["fund"].tolist(),label_visibility="collapsed",key="nova_fund")
        row = positions[positions["fund"]==selected].iloc[0]
        a,b,c,d = st.columns(4)
        vals=[("VALOR ACTUAL",row["valor_actual"],"€",""),("CAPITAL APORTADO",row["invertido"],"€",""),("RESULTADO",row["beneficio"],"€","positive" if row["beneficio"]>0 else "negative" if row["beneficio"]<0 else ""),("RENTABILIDAD",row["rentabilidad"],"%","positive" if row["rentabilidad"]>0 else "negative" if row["rentabilidad"]<0 else "")]
        for col,(lab,v,suf,cls) in zip([a,b,c,d],vals):
            with col: st.markdown(f"<div class='nova-panel'><div class='nova-panel-label'>{lab}</div><div class='nova-panel-value {cls}'>{v:,.2f} {suf}</div></div>",unsafe_allow_html=True)
        hist_one=hist_df[hist_df["fund"]==selected].sort_values("date")
        if not hist_one.empty:
            f=go.Figure(go.Scatter(x=hist_one["date"],y=hist_one["vl"],mode="lines",line=dict(color="#c8f169",width=2.7),fill="tozeroy",fillcolor="rgba(200,241,105,.07)",hovertemplate="%{x|%d/%m/%Y}<br>%{y:.4f} €<extra></extra>"))
            f.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=330,margin=dict(l=10,r=10,t=15,b=10),font=dict(color="#91a5a0"),xaxis=dict(showgrid=False),yaxis=dict(gridcolor="#203038"))
            st.plotly_chart(f,use_container_width=True,config={"displayModeBar":False})
    else: st.info("No hay posiciones para mostrar.")

# INTELLIGENCE
elif page == "Intelligence":
    st.markdown("<div class='nova-title'>Intelligence</div><div class='nova-sub'>Lee el comportamiento de tu cartera desde diferentes ángulos.</div>",unsafe_allow_html=True)
    if not resumen.empty:
        st.markdown("<div class='nova-section'>Concentración y exposición</div><div class='nova-caption'>Distribución relativa por posición. El área representa el peso de cada fondo.</div>",unsafe_allow_html=True)
        tree=resumen[resumen["valor_actual"]>0].copy()
        if not tree.empty:
            fig_tree=px.treemap(tree,path=["fund"],values="valor_actual",color="rentabilidad",color_continuous_scale=["#ff7185","#182a2c","#c8f169"],color_continuous_midpoint=0)
            fig_tree.update_traces(textfont=dict(size=14),hovertemplate="<b>%{label}</b><br>Valor: %{value:,.2f} €<br>Peso: %{percentRoot:.1%}<extra></extra>")
            fig_tree.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=440,margin=dict(l=5,r=5,t=5,b=5),font=dict(family="Manrope",color="#edf5f2"),coloraxis_colorbar=dict(title="Rentabilidad",ticksuffix="%"))
            st.plotly_chart(fig_tree,use_container_width=True,config={"displayModeBar":False})
    if not portfolio.empty:
        st.markdown("<div class='nova-section'>Rendimiento mensual</div><div class='nova-caption'>Resultado mensual estimado en euros y porcentaje sobre el valor previo.</div>",unsafe_allow_html=True)
        hist_month=portfolio.copy()
        hist_month["year"]=hist_month["date"].dt.year
        hist_month["month"]=hist_month["date"].dt.month
        monthly=hist_month.groupby(["year","month"],as_index=False).last().sort_values(["year","month"])
        monthly["previous"]=monthly["value"].shift(1)
        monthly["monthly_pct"]=(monthly["profit"].diff()/monthly["previous"])*100
        monthly["monthly_eur"]=monthly["profit"].diff()
        if len(monthly):
            monthly.loc[monthly.index[0],"monthly_pct"]=(monthly.iloc[0]["profit"]/monthly.iloc[0]["invested"]*100) if monthly.iloc[0]["invested"] else 0
            monthly.loc[monthly.index[0],"monthly_eur"]=monthly.iloc[0]["profit"]
            monthly["month_name"]=monthly["date"].dt.strftime("%b")
            figm=go.Figure(go.Bar(x=monthly["date"],y=monthly["monthly_pct"],marker_color=["#c8f169" if x>=0 else "#ff7185" for x in monthly["monthly_pct"]],customdata=monthly["monthly_eur"],hovertemplate="%{x|%b %Y}<br><b>%{y:+.2f}%</b><br>%{customdata:+,.2f} €<extra></extra>"))
            figm.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=330,margin=dict(l=10,r=10,t=15,b=10),font=dict(color="#91a5a0"),xaxis=dict(showgrid=False),yaxis=dict(gridcolor="#203038",ticksuffix="%"),shapes=[dict(type="line",x0=0,x1=1,xref="paper",y0=0,y1=0,line=dict(color="#71868b",width=1,dash="dot"))])
            st.plotly_chart(figm,use_container_width=True,config={"displayModeBar":False})
    # Métricas por fondo
    st.markdown("<div class='nova-section'>Pulso de las posiciones</div><div class='nova-caption'>Variación del último valor liquidativo disponible frente a referencias anteriores.</div>",unsafe_allow_html=True)
    pulse=final[["Fondo","1 día (%)","7 días (%)","1 mes (%)","Rentabilidad (%)"]].copy()
    pct_cols=["1 día (%)","7 días (%)","1 mes (%)","Rentabilidad (%)"]
    pulse_style=pulse.style.map(color_signed,subset=pct_cols)
    st.dataframe(pulse_style,use_container_width=True,hide_index=True,column_config={c:st.column_config.NumberColumn(format="%.2f %%") for c in pct_cols})

# ACTIVITY
else:
    st.markdown("<div class='nova-title'>Activity</div><div class='nova-sub'>El recorrido de tus aportaciones y el efecto que han tenido en cada posición.</div>",unsafe_allow_html=True)
    fund_filter=st.selectbox("Filtrar movimientos",["Todos"]+sorted(df["fund"].dropna().unique().tolist()),label_visibility="collapsed",key="nova_activity_filter")
    tx=df.copy() if fund_filter=="Todos" else df[df["fund"]==fund_filter].copy()
    tx=tx.sort_values("date",ascending=False)
    if not tx.empty:
        total_tx=float(tx["amount"].sum())
        n_tx=len(tx)
        ca,cb,cc=st.columns(3)
        for col,(lab,val,unit) in zip([ca,cb,cc],[("MOVIMIENTOS",n_tx,""),("CAPITAL APORTADO",total_tx," €"),("FONDOS DISTINTOS",tx["fund"].nunique(),"")]):
            with col: st.markdown(f"<div class='nova-panel'><div class='nova-panel-label'>{lab}</div><div class='nova-panel-value'>{val:,.2f}{unit}</div></div>",unsafe_allow_html=True)
        st.markdown("<div class='nova-section'>Historial de compras</div><div class='nova-caption'>Cada punto representa una aportación. El tamaño refleja su importe.</div>",unsafe_allow_html=True)
        if fund_filter!="Todos":
            hist_one=hist_df[hist_df["fund"]==fund_filter].sort_values("date")
            if not hist_one.empty:
                figtx=go.Figure()
                figtx.add_trace(go.Scatter(x=hist_one["date"],y=hist_one["vl"],mode="lines",name="Valor liquidativo",line=dict(color="#c8f169",width=2.5)))
                figtx.add_trace(go.Scatter(x=tx["date"],y=tx["price"],mode="markers",name="Compras",marker=dict(size=10,color="#62c7e8",line=dict(color="#eaf5f2",width=1)),customdata=tx[["amount","units"]],hovertemplate="%{x|%d/%m/%Y}<br>Compra: %{y:.4f} €<br>Importe: %{customdata[0]:,.2f} €<br>Participaciones: %{customdata[1]:.4f}<extra></extra>"))
                figtx.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=390,margin=dict(l=10,r=10,t=15,b=10),hovermode="closest",font=dict(color="#91a5a0"),xaxis=dict(showgrid=False),yaxis=dict(gridcolor="#203038"))
                st.plotly_chart(figtx,use_container_width=True,config={"displayModeBar":False})
        table=tx[["date","fund","amount","price","units","valor_actual","beneficio","rentabilidad"]].rename(columns={"date":"Fecha","fund":"Fondo","amount":"Importe (€)","price":"VL compra (€)","units":"Participaciones","valor_actual":"Valor actual (€)","beneficio":"Resultado (€)","rentabilidad":"Rentabilidad (%)"})
        table_style=table.style.map(color_signed,subset=["Resultado (€)","Rentabilidad (%)"])
        st.dataframe(table_style,use_container_width=True,hide_index=True,column_config={
            "Fecha":st.column_config.DateColumn(format="DD/MM/YYYY"),
            "Importe (€)":st.column_config.NumberColumn(format="%.2f €"),
            "VL compra (€)":st.column_config.NumberColumn(format="%.4f €"),
            "Participaciones":st.column_config.NumberColumn(format="%.4f"),
            "Valor actual (€)":st.column_config.NumberColumn(format="%.2f €"),
            "Resultado (€)":st.column_config.NumberColumn(format="%.2f €"),
            "Rentabilidad (%)":st.column_config.NumberColumn(format="%.2f %%")
        })
    else:
        st.info("No hay aportaciones registradas para esta cartera.")

st.markdown("<div style='margin-top:42px;padding-top:15px;border-top:1px solid #1d2b30;display:flex;justify-content:space-between;gap:10px;color:#647a75;font:10px DM Mono;letter-spacing:1px'><span>NOVA · WEALTH INTELLIGENCE</span><span>PRIVATE PORTFOLIO VIEW</span></div>",unsafe_allow_html=True)
