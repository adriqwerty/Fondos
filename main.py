import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from html import escape
import json
import streamlit.components.v1 as components
import numpy as np

# ==========================================================
# 🌌 NOVA · WEALTH INTELLIGENCE 3.0
# ==========================================================
st.set_page_config(
    page_title="NOVA · Wealth Intelligence",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap');
    :root { --ink:#f1f5fb; --muted:#a9b6ca; --line:#2c3a52; --accent:#7aa2ff; --up:#52d6a0; --down:#ff8793; --card:#172236; }
    html, body, .stApp, button, input { font-family:'Figtree', sans-serif; font-variant-numeric:tabular-nums; }
    .stApp { background:#0e1626; color:var(--ink); }
    [data-testid="stHeader"] { background:transparent; }
    .block-container, [data-testid="stMainBlockContainer"] { max-width:100% !important; padding:2.2rem 1.4rem 2rem !important; }
    [data-testid="stSidebar"] { background:#121c2e; border-right:1px solid var(--line); }
    .brand { font-size:26px; font-weight:800; letter-spacing:-.04em; color:var(--ink); }
    .brand span { display:block; font-size:13px; font-weight:500; letter-spacing:0; color:var(--muted); }
    [data-testid="stSidebar"] div[role="radiogroup"] { gap:4px; width:100%; }
    [data-testid="stSidebar"] div[role="radiogroup"] label { width:100%; padding:10px 12px; border-radius:10px; margin:0; }
    [data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display:none; }
    [data-testid="stSidebar"] div[role="radiogroup"] label:hover { background:#1b2940; }
    [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) { background:#24375c; }
    [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p { color:var(--accent); font-weight:700; }
    h1.title { font-size:32px; font-weight:800; letter-spacing:-.035em; margin:0; padding:0; color:var(--ink); }
    .sub { color:var(--muted); font-size:14px; margin:4px 0 20px; }
    .summary { background:linear-gradient(120deg,#243d73,#1a2947); border:1px solid #3a548c; color:#fff; border-radius:18px; padding:28px 32px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-end; gap:24px; margin-bottom:6px; }
    .summary .big { font-size:clamp(38px,5vw,56px); font-weight:800; letter-spacing:-.04em; line-height:1.1; }
    .summary small { display:block; color:#aeb8d0; font-size:13px; margin-bottom:4px; }
    .facts { display:flex; flex-wrap:wrap; gap:36px; }
    .facts b { display:block; font-size:21px; }
    .facts em { font-style:normal; font-size:13px; }
    .summary .up { color:#6fdcae; } .summary .down { color:#ff9ba6; }
    .up { color:var(--up); } .down { color:var(--down); }
    .stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:14px; margin:4px 0 8px; }
    .stat { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px 18px; }
    .stat small { display:block; color:var(--muted); font-size:13px; }
    .stat b { font-size:22px; letter-spacing:-.02em; }
    [data-testid="stVerticalBlockBorderWrapper"] { background:var(--card); border-radius:16px; }
    .card-title { font-size:17px; font-weight:700; margin-bottom:4px; }
    .row { padding:10px 0; border-bottom:1px solid var(--line); font-size:13px; }
    .row:last-child { border:0; }
    .row div { display:flex; justify-content:space-between; gap:12px; }
    .row i { display:block; height:5px; border-radius:5px; background:var(--accent); margin-top:7px; }
    .stApp p, .stApp label { color:var(--ink); }
    .stButton > button, [data-testid="stFileUploader"] button { background:#24375c; border:1px solid #4a639b; }
    .stButton > button p, [data-testid="stFileUploader"] button { color:#fff; }
    .stButton > button[kind="primary"] { background:#3d66d6; border-color:#5b82ee; }
    [data-baseweb="select"] > div, [data-testid="stFileUploader"] section, [data-testid="stExpander"] details { background:#1b2940; color:var(--ink); }
    [data-baseweb="select"] div, [data-baseweb="select"] svg, [data-testid="stExpander"] summary, [data-testid="stFileUploader"] small, [data-testid="stFileUploader"] span { color:var(--ink); fill:var(--ink); }
    .st-key-nova_page div[role="radiogroup"] { display:flex; flex-wrap:wrap; gap:4px; padding:5px; width:fit-content; max-width:100%; background:var(--card); border:1px solid var(--line); border-radius:14px; }
    .st-key-nova_page label { margin:0; padding:9px 20px; border-radius:10px; }
    .st-key-nova_page label > div:first-child { display:none; }
    .st-key-nova_page label:has(input:checked) { background:#3d66d6; }
    .st-key-nova_page label:has(input:checked) p { color:#fff; font-weight:700; }
    @media(max-width:900px) { .st-key-nova_page label { padding:8px 11px; } }
    @media(max-width:900px) { .block-container, [data-testid="stMainBlockContainer"] { padding:1.2rem .7rem 2rem !important; } .summary { padding:22px; } }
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
# BARRA LATERAL: MARCA, CARTERA Y NAVEGACIÓN
# ========================================================
with st.sidebar:
    st.markdown("<div class='brand'>NOVA<span>Seguimiento de inversiones</span></div>", unsafe_allow_html=True)
    usuario = st.selectbox("Cartera", list(SHEETS_MAP), key="nova_portfolio_context")
    st.divider()
    if st.button("🔄 Actualizar cotizaciones", use_container_width=True, type="primary"):
        import io, contextlib, traceback
        registro = io.StringIO()
        with st.spinner("Conectando con mercados..."):
            try:
                with contextlib.redirect_stdout(registro):
                    actualizar_valores()
            except Exception:
                registro.write(traceback.format_exc())
        st.session_state["registro"] = registro.getvalue()
        st.cache_data.clear()
        st.rerun()

    if "registro" in st.session_state:
        st.code(st.session_state["registro"] or "El script no ha escrito nada")

    with st.expander("Importar órdenes (CSV)"):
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
# UTILIDADES DE PRESENTACIÓN
# ==========================================================
UP, DOWN, ACCENT, MUTED, GRID = "#52d6a0", "#ff8793", "#7aa2ff", "#8fa0ba", "#2c3a52"
PALETTE = ["#7aa2ff", "#52d6c0", "#b89cff", "#ffc56e", "#ff8fb1", "#6fd3ff", "#a8dd7a", "#ff9d7a", "#8fa0ba", "#e6d46a"]
CONFIG = {"displayModeBar": False, "responsive": True, "scrollZoom": False}


def eur(v, sign=False, dec=2):
    if pd.isna(v):
        return "—"
    text = f"{v:+,.{dec}f}" if sign else f"{v:,.{dec}f}"
    return text.translate(str.maketrans(",.", ".,")) + " €"


def pct(v):
    return "—" if pd.isna(v) else f"{v:+.2f}%".replace(".", ",")


def tone(v):
    return "up" if v > 0 else "down" if v < 0 else ""


def color_signed(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return ""
    return f"color: {UP}" if v > 0 else f"color: {DOWN}" if v < 0 else ""


def price_line(hist, buys):
    """Histórico de VL completado con los precios de compra en las fechas sin dato."""
    bought = buys[["date", "price"]].rename(columns={"price": "vl"})
    line = pd.concat([hist[["date", "vl"]], bought]).replace([np.inf, -np.inf], np.nan).dropna()
    return line[line["vl"] > 0].drop_duplicates("date", keep="first").sort_values("date")


RING_HTML = """
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>
body{margin:0;font-family:Figtree,sans-serif;color:#f1f5fb;font-variant-numeric:tabular-nums}
.card{box-sizing:border-box;min-height:530px;padding:28px 32px;border-radius:22px;border:1px solid #2c3a52;
 background:radial-gradient(circle at 22% 50%,#26427a 0,#172236 48%,#131d30 100%)}
h2{margin:0;font-size:20px}.sub{color:#a9b6ca;font-size:13px;margin-top:4px}
.wrap{display:flex;flex-wrap:wrap;gap:36px;align-items:center;margin-top:14px}
svg{flex:1 1 260px;max-width:350px;margin:auto;overflow:visible}
circle.seg{fill:none;stroke-width:30;cursor:pointer;transition:stroke-width .2s,opacity .2s,filter .2s}
ul{flex:2 1 420px;display:grid;grid-template-columns:1fr 1fr;gap:4px 10px;list-style:none;margin:0;padding:0}
@media(max-width:560px){ul{grid-template-columns:1fr}}
li{padding:11px 14px;border-radius:12px;cursor:pointer;transition:background .2s,opacity .2s}
li div{display:flex;align-items:center;gap:10px;font-size:14px}
li span{flex:1;min-width:0;overflow-wrap:anywhere}li i{width:11px;height:11px;border-radius:4px}li b{font-size:16px}
li small{display:block;margin:3px 0 0 21px;color:#a9b6ca;font-size:12px}
.dim{opacity:.3}li.on{background:#ffffff14}circle.seg.on{stroke-width:42}
text{text-anchor:middle;fill:#f1f5fb}
</style>
<div class="card"><h2>Distribución por fondo</h2><div class="sub">Pasa el cursor o toca un fondo para ver su detalle</div>
<div class="wrap"><svg viewBox="0 0 320 320" role="img" aria-label="Distribución por fondo">
<circle cx="160" cy="160" r="150" fill="none" stroke="#ffffff12"/>
<circle cx="160" cy="160" r="96" fill="#0e1626" stroke="#ffffff14"/>
<g id="g" transform="rotate(-90 160 160)"></g>
<text id="top" x="160" y="138" font-size="13" opacity=".7"></text>
<text id="mid" x="160" y="171" font-size="28" font-weight="800"></text>
<text id="bot" x="160" y="194" font-size="13" opacity=".7"></text>
</svg><ul id="list"></ul></div></div>
<script>
const D=__DATA__, $=id=>document.getElementById(id), segs=[], items=[];
let start=0;
function show(k){
  const d=D.items[k];
  $("top").textContent=d?(d.name.length>22?d.name.slice(0,21)+"…":d.name):"Valor total";
  $("mid").textContent=d?d.pct:D.total;
  $("bot").textContent=d?d.value:D.items.length+" fondos";
  [segs,items].forEach(a=>a.forEach((e,i)=>{e.classList.toggle("on",i===k);e.classList.toggle("dim",!!d&&i!==k)}));
}
D.items.forEach((d,i)=>{
  const c=document.createElementNS("http://www.w3.org/2000/svg","circle");
  const len=Math.max(d.share-(D.items.length>1?.6:0),.2);
  Object.entries({class:"seg",cx:160,cy:160,r:125,pathLength:100,stroke:d.color,
    "stroke-dasharray":len+" "+(100-len),"stroke-dashoffset":-start}).forEach(([a,v])=>c.setAttribute(a,v));
  start+=d.share; $("g").appendChild(c); segs.push(c);
  const li=document.createElement("li");
  li.innerHTML="<div><i></i><span></span><b></b></div><small></small>";
  li.querySelector("i").style.background=d.color;
  li.querySelector("span").textContent=d.name;
  li.querySelector("b").textContent=d.pct;
  li.querySelector("small").textContent=d.value;
  $("list").appendChild(li); items.push(li);
  [c,li].forEach(e=>{e.onmouseenter=e.onclick=()=>show(i);e.onmouseleave=()=>show(-1)});
});
show(-1);
</script>
"""


def fund_ring(data):
    total = data["valor_actual"].sum()
    items = [
        {"name": str(f), "value": eur(v), "share": v / total * 100,
         "pct": f"{v / total * 100:.1f}%".replace(".", ","), "color": PALETTE[i % len(PALETTE)]}
        for i, (f, v) in enumerate(zip(data["fund"], data["valor_actual"]))
    ]
    payload = json.dumps({"total": eur(total, dec=0), "items": items}).replace("<", "\\u003c")
    height = max(550, 150 + (len(items) + 1) // 2 * 76)
    components.html(RING_HTML.replace("__DATA__", payload), height=height, scrolling=True)


TABLE_HTML = """
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>
body{margin:0;font-family:Figtree,sans-serif;color:#f1f5fb;font-variant-numeric:tabular-nums}
.card{box-sizing:border-box;padding:20px;border-radius:20px;border:1px solid #2c3a52;background:#141f33}
.bar{display:flex;flex-wrap:wrap;gap:12px;justify-content:flex-end;margin-bottom:8px}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
input{font:inherit;font-size:13px;color:#f1f5fb;background:#0e1626;border:1px solid #2c3a52;border-radius:10px;padding:9px 14px;width:220px}
.scroll{overflow-x:auto}table{width:100%;border-collapse:separate;border-spacing:0 6px;font-size:13px}
th{text-align:right;vertical-align:bottom;padding:0 8px 4px;font-weight:500}th button{display:block;margin-left:auto;font-size:12px;color:#8fa0ba;padding:1px 0}
th button.on{color:#fff;font-weight:700}th:first-child button{margin-left:0}
td{text-align:right;padding:0 8px;height:58px;background:#1a2740;white-space:nowrap}
tbody tr:hover td{background:#223354}
th:first-child,td:first-child{text-align:left;white-space:normal}
td:first-child{border-radius:12px 0 0 12px;font-weight:700;border-left:4px solid var(--c);min-width:140px}
td:last-child{border-radius:0 12px 12px 0}
.pill{display:inline-block;padding:4px 10px;border-radius:20px;font-weight:700;font-size:13px;background:#ffffff10}
.up{color:#52d6a0}.down{color:#ff8793}.pill.up{background:#52d6a01f}.pill.down{background:#ff87931f}
.track{display:inline-block;width:40px;height:6px;border-radius:6px;background:#0e1626;margin-right:8px;vertical-align:middle}
.track i{display:block;height:6px;border-radius:6px;background:var(--c)}
small{display:block;color:#8fa0ba;font-size:11px}
.card{background:linear-gradient(160deg,#18264a,#121a2c 45%);border-color:#33456e}
td{height:64px;background:#ffffff08;border-top:1px solid #ffffff0d;border-bottom:1px solid #ffffff0d;transition:background .25s,border-color .25s,transform .25s;animation:entra .5s both}
tbody tr:hover td{background:#243a6a;border-color:#5b82ee;transform:translateY(-3px)}
tbody tr:nth-child(2) td{animation-delay:.05s}tbody tr:nth-child(3) td{animation-delay:.1s}
tbody tr:nth-child(4) td{animation-delay:.15s}tbody tr:nth-child(n+5) td{animation-delay:.2s}
@keyframes entra{from{opacity:0}}
td:first-child{font-size:14px;background:linear-gradient(90deg,color-mix(in srgb,var(--c) 22%,#172236),#172236)}
.track{width:90px;height:8px;background:#ffffff12}
.track i{height:8px;background:linear-gradient(90deg,#3d66d6,#7ae0ff);box-shadow:0 0 10px #7aa2ff}
.pill{min-width:62px;text-align:center;border:1px solid #ffffff14}
.pill.up{border-color:#52d6a055}.pill.down{border-color:#ff879355}
.pill.up::before{content:"▲ ";font-size:9px}.pill.down::before{content:"▼ ";font-size:9px}
@media(max-width:700px){th:first-child,td:first-child{position:sticky;left:0;z-index:2}th:first-child{background:#141f33}}
</style>
<div class="card"><div class="bar"><input type="search" placeholder="Buscar fondo" aria-label="Buscar fondo"></div>
<div class="scroll"><table><thead><tr></tr></thead><tbody></tbody></table></div></div>
<script>
const D=__DATA__, q=s=>document.querySelector(s);
// Cada columna: dato principal y, si lo hay, dato secundario debajo
const COLS=__COLS__;
let key="__KEY__", dir=-1;
const el=(t,text,cls)=>{const e=document.createElement(t);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e};
const tone=v=>v>0?"up":v<0?"down":"";
function cell(r,col){
  const td=el("td"), k=col[0][0], [raw,text]=r[k];
  if(["d1","d7","m1"].includes(k)) td.append(el("span",text,"pill "+tone(raw)));
  else if(k==="weight"){const t=el("span",null,"track"),i=el("i");i.style.width=(raw||0)+"%";t.append(i);td.append(t,text)}
  else if(k==="date") td.append(text,el("small",r.age));
  else {td.textContent=text;if(k==="profit")td.className=tone(raw)}
  if(col[1]){const [v,t]=r[col[1][0]];td.append(el("small",t,col[1][0]==="ret"?tone(v):""))}
  return td;
}
function draw(){
  const find=q("input").value.toLowerCase(), head=q("thead tr"), body=q("tbody");
  head.replaceChildren(...COLS.map(col=>{const th=el("th");col.forEach(([k,name])=>{
    const b=el("button",name+(k===key?(dir>0?" ▲":" ▼"):""),k===key?"on":"");
    b.onclick=()=>{dir=k===key?-dir:(k==="fund"?1:-1);key=k;draw()};th.append(b)});return th}));
  const rows=D.filter(r=>r.fund[1].toLowerCase().includes(find)).sort((a,b)=>{
    const x=a[key][0], y=b[key][0];
    if(x==null) return 1; if(y==null) return -1;
    return dir*(typeof x==="string"?x.localeCompare(y):x-y)});
  body.replaceChildren(...rows.map(r=>{const tr=el("tr");tr.style.setProperty("--c",r.color);tr.append(...COLS.map(c=>cell(r,c)));return tr}));
}
// Ajusta el marco a la altura real para que no quede hueco debajo
function fit(){try{const h=q(".card").offsetHeight+2;window.frameElement.style.height=h+"px";window.frameElement.height=h}catch(e){}}
new ResizeObserver(fit).observe(q(".card"));
q("input").oninput=draw; draw();
</script>
"""


def html_table(rows, cols, key, search=True):
    data = json.dumps(rows).replace("<", "\\u003c")
    html = TABLE_HTML.replace("__COLS__", json.dumps(cols)).replace("__KEY__", key).replace("__DATA__", data)
    if not search:
        html = html.replace('<div class="bar">', '<div class="bar" style="display:none">')
    components.html(html, height=145 + len(rows) * 66, scrolling=True)


def movements_table(tx):
    def pair(v, fmt):
        return [None, "—"] if pd.isna(v) or np.isinf(v) else [float(v), fmt(v)]

    money4 = lambda v: eur(v, dec=4)
    funds = sorted(df["fund"].dropna().astype(str).unique())
    rows = []
    for _, r in tx.iterrows():
        name, date = str(r["fund"]), r["date"]
        rows.append({
            "fund": [name, name], "color": PALETTE[funds.index(name) % len(PALETTE)] if name in funds else MUTED,
            "date": [None, "—"] if pd.isna(date) else [date.timestamp(), date.strftime("%d/%m/%Y")], "age": "",
            "amount": pair(r["amount"], eur), "buy": pair(r["price"], money4), "vl": pair(r["current_price"], money4),
            "units": pair(r["units"], lambda v: f"{v:.4f}".replace(".", ",")),
            "value": pair(r["valor_actual"], eur), "profit": pair(r["beneficio"], lambda v: eur(v, True)),
            "ret": pair(r["rentabilidad"], pct),
        })
    cols = [[["fund", "Fondo"]], [["date", "Fecha"]], [["amount", "Importe"]], [["buy", "VL compra"], ["vl", "VL actual"]],
            [["units", "Participaciones"]], [["value", "Valor actual"]], [["profit", "Resultado"], ["ret", "Rentabilidad"]]]
    html_table(rows, cols, "date", search=False)


def positions_table(pos):
    def pair(v, fmt):
        return [None, "—"] if pd.isna(v) else [float(v), fmt(v)]

    vl = lambda v: eur(v, dec=3)
    rows = []
    for i, (_, r) in enumerate(pos.iterrows()):
        date = r["last_date"]
        rows.append({
            "fund": [str(r["fund"]), str(r["fund"])], "color": PALETTE[i % len(PALETTE)],
            "invested": pair(r["invertido"], eur), "value": pair(r["valor_actual"], eur),
            "profit": pair(r["beneficio"], lambda v: eur(v, True)), "ret": pair(r["rentabilidad"], pct),
            "weight": pair(r["peso"], lambda v: f"{v:.1f}%".replace(".", ",")),
            "buy": pair(r["medio"], vl), "vl": pair(r["Precio VL"], vl),
            "d1": pair(r["1 día (%)"], pct), "d7": pair(r["7 días (%)"], pct), "m1": pair(r["1 mes (%)"], pct),
            "date": [None, "—"] if pd.isna(date) else [date.timestamp(), date.strftime("%d/%m/%Y")],
            "age": "" if pd.isna(r["Días actualización"]) else f"hace {r['Días actualización']}",
        })
    cols = [[["fund", "Fondo"]], [["value", "Valor"], ["invested", "Aportado"]], [["profit", "Resultado"], ["ret", "Rentabilidad"]],
            [["weight", "Peso"]], [["vl", "VL actual"], ["buy", "VL compra"]], [["d1", "1 día"]], [["d7", "7 días"]],
            [["m1", "1 mes"]], [["date", "Último VL"]]]
    html_table(rows, cols, "value")


def calendar_table(monthly):
    months = "Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic".split()

    def cell(p, e, total=False):
        css = "total " if total else ""
        if pd.isna(p) and pd.isna(e):
            return f"<td class='{css}empty'>—</td>"
        return f"<td class='{css}{tone(e)}'><b>{pct(p)}</b><small>{eur(e, True)}</small></td>"

    rows = ""
    for year in sorted(monthly["year"].unique(), reverse=True):
        data = monthly[monthly["year"] == year].set_index("month")
        cells = "".join(
            cell(data.at[m, "pct"], data.at[m, "eur"]) if m in data.index else cell(np.nan, np.nan)
            for m in range(1, 13)
        )
        year_pct = ((1 + data["pct"] / 100).prod(min_count=1) - 1) * 100
        rows += f"<tr><th>{int(year)}</th>{cells}{cell(year_pct, data['eur'].sum(), True)}</tr>"

    head = "".join(f"<th>{m}</th>" for m in months)
    html = f"""
    <link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;700;800&display=swap" rel="stylesheet">
    <style>
    body{{margin:0;font-family:Figtree,sans-serif;color:#f1f5fb;font-variant-numeric:tabular-nums}}
    .card{{box-sizing:border-box;padding:20px;border-radius:20px;border:1px solid #2c3a52;background:#141f33}}
    h2{{margin:0 0 8px;font-size:17px}}.scroll{{overflow-x:auto}}
    table{{width:100%;border-collapse:separate;border-spacing:4px 6px}}
    th{{font-size:12px;font-weight:500;color:#8fa0ba;text-align:center}}
    tbody th{{font-size:14px;font-weight:800;color:#f1f5fb;text-align:left;padding-right:6px}}
    td{{text-align:center;height:56px;padding:0 4px;border-radius:12px;background:#1a2740;white-space:nowrap}}
    td b{{display:block;font-size:13px}}td small{{display:block;font-size:11px;opacity:.85}}
    td.up{{color:#52d6a0;background:#52d6a01c}}td.down{{color:#ff8793;background:#ff87931c}}
    td.empty{{color:#566480}}td.total{{border:1px solid #4a639b}}
    </style>
    <div class="card"><h2>Calendario de rentabilidad</h2><div class="scroll">
    <table><thead><tr><th></th>{head}<th>Año</th></tr></thead><tbody>{rows}</tbody></table></div></div>
    """
    components.html(html, height=125 + monthly["year"].nunique() * 62, scrolling=True)


def header(title, sub):
    st.markdown(f"<h1 class='title'>{title}</h1><div class='sub'>{sub}</div>", unsafe_allow_html=True)


def card_title(text):
    st.markdown(f"<div class='card-title'>{text}</div>", unsafe_allow_html=True)


def stats(items):
    cells = "".join(f"<div class='stat'><small>{a}</small><b class='{c}'>{b}</b></div>" for a, b, c in items)
    st.markdown(f"<div class='stats'>{cells}</div>", unsafe_allow_html=True)


def plot(fig, height=340, key=None):
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=12, b=8), separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Figtree", color="#c3cde0"),
        legend=dict(orientation="h", y=1.1, x=0),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    st.plotly_chart(fig, use_container_width=True, config=CONFIG, key=key)


def table(data, formats, signed=()):
    styled = data.style.format(formats, na_rep="—")
    if signed:
        styled = styled.map(color_signed, subset=list(signed))
    st.dataframe(styled, use_container_width=True, hide_index=True)


total_value = float(last["value"])
total_invested = float(last["invested"])
total_profit = float(last["profit"])
total_return = total_profit / total_invested * 100 if total_invested else 0.0
daily_eur = float(np.nan_to_num(last["1d (€)"]))
daily_pct = float(np.nan_to_num(last["1d (%)"]))
asof = pd.to_datetime(last["date"]).strftime("%d/%m/%Y") if len(portfolio) else "sin datos"


# ==========================================================
# CINTA DESLIZANTE DE VALORES LIQUIDATIVOS
# ==========================================================

ticker_data = resumen[["fund", "Precio VL"]].merge(
    metrics_fund[["fund", "%_1d"]],
    on="fund",
    how="left"
)

ticker_data["orden"] = ticker_data["fund"].map(orden_dict)
ticker_data = ticker_data.sort_values("orden", na_position="last")

ticker_items = []

for _, r in ticker_data.iterrows():
    nombre = escape(str(r["fund"]))
    vl = r["Precio VL"]
    variacion = r["%_1d"]

    precio_txt = (
        f"{vl:,.3f} €".replace(",", "X").replace(".", ",").replace("X", ".")
        if pd.notna(vl) else "Sin datos"
    )

    if pd.notna(variacion):
        color = "#52d6a0" if variacion >= 0 else "#ff8793"
        flecha = "▲" if variacion >= 0 else "▼"
        cambio_txt = f"{flecha} {variacion:+.2f}%".replace(".", ",")
    else:
        color = "#a9b6ca"
        cambio_txt = "—"

    ticker_items.append(f"""
        <div class="nova-ticker-item">
            <span class="nova-ticker-name">{nombre}</span>
            <b>{precio_txt}</b>
            <strong style="color:{color}">{cambio_txt}</strong>
        </div>
    """)

ticker_group = "".join(ticker_items)

ticker_html = f"""
<style>
* {{ box-sizing:border-box; }}
body {{
    margin:0;
    background:transparent;
    font-family:Arial,sans-serif;
}}
.nova-ticker {{
    height:42px;
    overflow:hidden;
    display:flex;
    align-items:center;
    border-top:1px solid #29374d;
    border-bottom:1px solid #29374d;
    background:#111b2b;
}}
.nova-ticker-track {{
    display:flex;
    width:max-content;
    animation:nova-scroll 55s linear infinite;
}}
.nova-ticker:hover .nova-ticker-track {{
    animation-play-state:paused;
}}
.nova-ticker-group {{
    display:flex;
    align-items:center;
    flex-shrink:0;
}}
.nova-ticker-item {{
    display:flex;
    align-items:center;
    gap:9px;
    padding:0 23px;
    white-space:nowrap;
    color:#e7edf7;
    font-size:12px;
    border-right:1px solid #29374d;
}}
.nova-ticker-name {{
    color:#a9b6ca;
    font-weight:600;
}}
.nova-ticker-item b {{
    font-weight:700;
}}
.nova-ticker-item strong {{
    font-size:11px;
}}
@keyframes nova-scroll {{
    from {{ transform:translateX(0); }}
    to {{ transform:translateX(-50%); }}
}}
@media(prefers-reduced-motion:reduce) {{
    .nova-ticker-track {{ animation:none; }}
}}
</style>

<div class="nova-ticker">
    <div class="nova-ticker-track">
        <div class="nova-ticker-group">{ticker_group}</div>
        <div class="nova-ticker-group" aria-hidden="true">{ticker_group}</div>
    </div>
</div>
"""

if ticker_items:
    components.html(ticker_html, height=44, scrolling=False)


# ==========================================================
# RESUMEN
# ==========================================================
page = st.radio("Sección", ["Resumen", "Cartera", "Análisis", "Movimientos"], horizontal=True,
                label_visibility="collapsed", key="nova_page")

if page == "Resumen":
    header(f"Hola, {usuario}", f"Situación de tu cartera a {asof}")
    spark = portfolio.tail(90)
    datos = json.dumps({
        "total": round(total_value, 2),
        "sub": f"Aportado: {eur(total_invested)} · {len(resumen)} fondos",
        "facts": [[label, round(float(v), 2), pct(p)] for label, v, p in [
            ("Resultado total", total_profit, total_return),
            ("Último día", daily_eur, daily_pct),
            ("Este mes", var_mensual_euros, var_mensual_porcentaje),
        ]],
        "fechas": spark["date"].dt.strftime("%d/%m/%Y").tolist(),
        "valores": spark["value"].round(2).tolist(),
    })
    cabecera = """
<style>
body{margin:0;font-family:sans-serif;color:#fff;font-variant-numeric:tabular-nums}
#c{position:relative;overflow:hidden;box-sizing:border-box;height:240px;display:flex;flex-direction:column;justify-content:center;border-radius:22px;border:1px solid #33456e;background:linear-gradient(135deg,#1d2f5c,#141d33 60%,#12202f)}
#c:before{content:"";position:absolute;width:420px;height:420px;left:-120px;top:-220px;border-radius:50%;background:radial-gradient(#4f7dff66,transparent 70%);animation:luz 9s ease-in-out infinite alternate}
@keyframes luz{to{transform:translate(260px,60px)}}
.top{position:relative;display:flex;justify-content:space-between;align-items:center;gap:20px;padding:0 28px}
.lab{font-size:13px;color:#a9b6ca}
#t{font-size:clamp(34px,5vw,54px);font-weight:800;letter-spacing:-.03em;margin:4px 0;white-space:nowrap}
#f{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.k{min-width:140px;padding:14px 18px;border-radius:14px;background:#ffffff0d;border:1px solid #ffffff17;transition:transform .25s,box-shadow .25s,border-color .25s}
.k:hover{transform:translateY(-5px);border-color:var(--c);box-shadow:0 10px 26px #0008}
.k b{display:block;font-size:22px;margin:6px 0;color:var(--c);white-space:nowrap}
.k span{font-size:12px;font-weight:700;padding:3px 9px;border-radius:20px;color:var(--c);background:#ffffff12;white-space:nowrap}
@media(max-width:900px){
  .top{flex-direction:column;align-items:stretch;gap:14px;padding:0 12px}
  #f{gap:6px}
  .k{min-width:0;padding:10px 6px;text-align:center}
  .k .lab{font-size:11px}
  .k b{font-size:clamp(12px,3.7vw,20px)}
  .k span{font-size:11px;padding:2px 6px}
}
</style>
<div id="c">
  <div class="top">
    <div><div class="lab">Valor de la cartera</div><div id="t"></div><div class="lab" id="s"></div></div>
    <div id="f"></div>
  </div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js"></script>
<script>
const D=__D__;
const eur=n=>n.toLocaleString("es-ES",{minimumFractionDigits:2,maximumFractionDigits:2,useGrouping:"always"})+" €";
const contar=(el,fin,signo)=>{let t0;const paso=t=>{t0=t0||t;const a=Math.min((t-t0)/1400,1),v=fin*(1-Math.pow(1-a,3));
  el.textContent=(signo&&fin>0?"+":"")+eur(v); if(a<1) requestAnimationFrame(paso)}; requestAnimationFrame(paso)};
s.textContent=D.sub; contar(t,D.total,false);
D.facts.forEach(([nombre,v,p])=>{
  const k=document.createElement("div"); k.className="k";
  k.style.setProperty("--c",v<0?"#ff8793":"#52d6a0");
  k.innerHTML=`<div class="lab">${nombre}</div><b></b><span>${v<0?"▼":"▲"} ${p}</span>`;
  f.appendChild(k); contar(k.querySelector("b"),v,true);
});
const ajustar=()=>{try{window.frameElement.style.height=c.offsetHeight+2+"px"}catch(e){}};
new ResizeObserver(ajustar).observe(c);
</script>
"""
    components.html(cabecera.replace("__D__", datos), height=260)

    main_col, side_col = st.columns([2.1, 1], gap="medium")
    with main_col, st.container(border=True, height=560):
        card_title("Evolución")
        view = st.radio("Ver", ["Valor y aportado", "Solo beneficio"], horizontal=True,
                        label_visibility="collapsed", key="nova_evolution_view")
        periods = {"90 días": 3, "6 meses": 6, "12 meses": 12, "Año actual": "ytd", "Todo": None}
        period = st.radio("Periodo", list(periods), index=0, horizontal=True, label_visibility="collapsed")
        if portfolio.empty:
            st.info("Aún no hay histórico. Importa órdenes o actualiza las cotizaciones.")
        else:
            data = portfolio
            if periods[period] == "ytd":
                data = data[data["date"].dt.year == data["date"].max().year]
            elif periods[period]:
                data = data[data["date"] >= data["date"].max() - pd.DateOffset(months=periods[period])]
            col = "profit" if view == "Solo beneficio" else "value"
            datos = json.dumps({
                "fechas": data["date"].dt.strftime("%d/%m/%Y").tolist(),
                "principal": data[col].round(2).tolist(),
                "aportado": data["invested"].round(2).tolist() if col == "value" else None,
                "color": "82,214,160" if col == "profit" else "122,162,255",
            })
            grafica = """
<div id="g" style="height:370px;font-family:sans-serif"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js"></script>
<script>
const D=__D__, c=a=>`rgba(${D.color},${a})`;
const eur=(n,d=2)=>n.toLocaleString("es-ES",{minimumFractionDigits:d,maximumFractionDigits:d,useGrouping:"always"})+" €";
const etiqueta=p=>{
  const i=p[0].dataIndex, val=D.principal[i];
  let h=`<div style="font-size:11px;color:#8fa0ba">${D.fechas[i]}</div>
         <div style="font-size:18px;font-weight:700;color:#fff">${eur(val)}</div>`;
  if(D.aportado){const r=val-D.aportado[i];
    h+=`<div style="font-size:12px;color:${r<0?"#ff8793":"#52d6a0"}">${r<0?"":"+"}${eur(r)}</div>`}
  return h};
const chart=echarts.init(g);
const series=[{type:"line",data:D.principal,smooth:.3,showSymbol:false,symbolSize:11,
  itemStyle:{color:c(1),borderColor:"#fff",borderWidth:2},
  lineStyle:{width:3,color:c(1),shadowColor:c(.7),shadowBlur:14},
  areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:c(.4)},{offset:1,color:c(0)}])}}];
if(D.aportado) series.push({type:"line",data:D.aportado,showSymbol:false,
  lineStyle:{type:"dashed",width:1.5,color:"#8fa0ba"},itemStyle:{color:"#8fa0ba"}});
chart.setOption({animationDuration:1600,animationEasing:"cubicOut",
  grid:{left:0,right:8,top:16,bottom:0,containLabel:true},
  tooltip:{trigger:"axis",formatter:etiqueta,confine:true,transitionDuration:.35,
    backgroundColor:"rgba(23,34,54,.92)",borderColor:c(.5),borderWidth:1,padding:[10,14],
    extraCssText:"border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.4)",
    axisPointer:{animationDurationUpdate:250,lineStyle:{color:c(.6)}}},
  xAxis:{type:"category",data:D.fechas,boundaryGap:false,axisLine:{show:false},axisTick:{show:false},axisLabel:{color:"#8fa0ba"}},
  yAxis:{type:"value",scale:true,splitLine:{lineStyle:{color:"#2c3a5280"}},
    axisLabel:{color:"#8fa0ba",formatter:n=>eur(n,0)}},
  series});
addEventListener("resize",()=>chart.resize());
</script>
"""
            components.html(grafica.replace("__D__", datos), height=380)
    with side_col, st.container(border=True, height=560):
        card_title("Distribución")
        mix = resumen[resumen["valor_actual"] > 0].sort_values("valor_actual", ascending=False)
        total_mix = mix["valor_actual"].sum()
        datos = json.dumps([
            {"n": str(r["fund"]), "w": r["valor_actual"] / total_mix * 100, "v": eur(r["valor_actual"]),
             "r": pct(r["rentabilidad"]), "up": bool(r["rentabilidad"] >= 0)}
            for _, r in mix.iterrows()
        ])
        lista = """
<style>
body{margin:0;font-family:sans-serif;color:#f1f5fb;font-variant-numeric:tabular-nums}
#l{height:470px;overflow-y:auto;padding-right:6px;scrollbar-width:thin;scrollbar-color:#2c3a52 transparent}
.f{display:grid;grid-template-columns:28px 1fr auto;gap:10px;align-items:center;padding:9px 10px;margin-bottom:6px;border-radius:12px;background:#ffffff08;border:1px solid transparent;transition:transform .2s,background .2s,border-color .2s;animation:entra .5s both}
.f:hover{transform:translateX(5px);background:#1f2f52;border-color:#4a639b}
@keyframes entra{from{opacity:0;transform:translateY(10px)}}
.p{width:26px;height:26px;border-radius:8px;background:#24375c;color:#a9c1ff;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}
.n{font-size:13px;font-weight:600}.v{font-size:11px;color:#8fa0ba;margin-top:2px}
.d{text-align:right;font-size:14px;font-weight:700}
.r{font-size:11px;font-weight:700;margin-top:2px}
.b{grid-column:2/4;height:5px;border-radius:5px;background:#ffffff0d;overflow:hidden}
.b i{display:block;height:100%;border-radius:5px;background:linear-gradient(90deg,#3d66d6,#7ae0ff);box-shadow:0 0 10px #7aa2ff;width:0;transition:width 1.1s cubic-bezier(.2,.8,.2,1)}
</style>
<div id="l"></div>
<script>
const D=__D__, max=Math.max(...D.map(d=>d.w),1);
D.forEach((d,i)=>{
  const f=document.createElement("div"); f.className="f"; f.style.animationDelay=i*40+"ms";
  f.innerHTML=`<div class="p">${i+1}</div><div><div class="n"></div><div class="v">${d.v}</div></div>
    <div class="d">${d.w.toFixed(1).replace(".",",")}%<div class="r" style="color:${d.up?"#52d6a0":"#ff8793"}">${d.r}</div></div>
    <div class="b"><i></i></div>`;
  f.querySelector(".n").textContent=d.n; l.appendChild(f);
  setTimeout(()=>f.querySelector("i").style.width=d.w+"%",100+i*40);
});
if(!D.length) l.textContent="Sin posiciones todavía.";
</script>
"""
        components.html(lista.replace("__D__", datos), height=475)

# ==========================================================
# CARTERA
# ==========================================================
elif page == "Cartera":
    header("Cartera", "Tus posiciones y el detalle de cada fondo")
    units = df.groupby("fund")["units"].sum()
    pos = resumen.merge(last_dates, on="fund", how="left").sort_values("valor_actual", ascending=False)
    if pos.empty:
        st.info("No hay posiciones. Importa tus órdenes desde el menú lateral.")
    else:
        pos["medio"] = pos["invertido"] / pos["fund"].map(units).replace(0, np.nan)
        pos["peso"] = pos["valor_actual"] / pos["valor_actual"].sum() * 100
        pos["fecha"] = pos["last_date"].dt.strftime("%d/%m/%Y")
        moves = ["1 día (%)", "7 días (%)", "1 mes (%)"]
        extra = final.set_index("Fondo")
        for c in moves + ["Días actualización"]:
            pos[c] = pos["fund"].map(extra[c])
        positions_table(pos)
        st.markdown(
            "<div style='height:150px;'></div>",
            unsafe_allow_html=True
        )

        with st.container(border=True):
            selected = st.selectbox("Ver detalle de un fondo", pos["fund"].tolist(), key="nova_fund")
            row = pos[pos["fund"] == selected].iloc[0]
            when = row["last_date"].strftime("%d/%m/%Y") if pd.notna(row["last_date"]) else "—"
            stats([
                ("Valor actual", eur(row["valor_actual"]), ""),
                ("Capital aportado", eur(row["invertido"]), ""),
                ("Resultado", eur(row["beneficio"], True), tone(row["beneficio"])),
                ("Rentabilidad", pct(row["rentabilidad"]), tone(row["rentabilidad"])),
                ("Precio medio de compra", eur(row["medio"], dec=3), ""),
                ("Valor liquidativo actual", eur(row["Precio VL"], dec=3), ""),
                ("Fecha del último valor", when, ""),
            ])
            hist_one = hist_df[hist_df["fund"] == selected].sort_values("date")
            buys = df[df["fund"] == selected]
            line = price_line(hist_one, buys)
            fig = go.Figure()
            fig.add_scatter(x=line["date"], y=line["vl"], name="Valor liquidativo", line=dict(color=ACCENT, width=2.4))
            fig.add_scatter(x=buys["date"], y=buys["price"], name="Tus compras", mode="markers",
                            marker=dict(size=10, color="#fff", line=dict(color="#7aa2ff", width=2)))
            fig.update_traces(hovertemplate="%{x|%d/%m/%Y}: %{y:.4f} €")
            plot(fig, 360, "fund_detail")

# ==========================================================
# ANÁLISIS
# ==========================================================
elif page == "Análisis":
    header("Análisis", "Concentración y rentabilidad a lo largo del tiempo")
    tree = resumen[resumen["valor_actual"] > 0]
    if portfolio.empty or tree.empty:
        st.info("Aún no hay datos suficientes para el análisis.")
    else:
        monthly = portfolio.groupby([portfolio["date"].dt.year.rename("year"), portfolio["date"].dt.month.rename("month")]).last().reset_index()
        monthly["eur"] = monthly["profit"].diff().fillna(monthly["profit"])
        base = monthly["value"].shift(1).fillna(monthly["invested"])
        monthly["pct"] = monthly["eur"] / base.replace(0, np.nan) * 100

        left, right = st.columns(2, gap="medium")
        with left, st.container(border=True):
            card_title("Rentabilidad por mes")
            years = sorted(monthly["year"].unique().astype(int), reverse=True)
            year = st.selectbox("Año", years, key="nova_year")
            months = "Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic".split()
            sel = monthly[monthly["year"] == year]
            porm = sel.set_index("month")
            datos = json.dumps([
                None if m not in porm.index or pd.isna(porm.at[m, "pct"]) else
                {"value": round(float(porm.at[m, "pct"]), 2), "eur": eur(porm.at[m, "eur"], True)}
                for m in range(1, 13)
            ])
            barras = r"""
<div id="g" style="height:340px;font-family:sans-serif"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js"></script>
<script>
const D=__D__, M="Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic".split(" ");
const pct=n=>(n>=0?"+":"")+n.toFixed(2).replace(".",",")+"%";
const barra=d=>{if(!d) return null; const up=d.value>=0, c=up?"82,214,160":"255,135,147";
  return {...d, itemStyle:{borderRadius:up?[8,8,0,0]:[0,0,8,8],
    color:new echarts.graphic.LinearGradient(0,up?0:1,0,up?1:0,[{offset:0,color:`rgb(${c})`},{offset:1,color:`rgba(${c},.25)`}])},
    label:{position:up?"top":"bottom"}}};
const chart=echarts.init(g);
chart.setOption({animationDuration:1200,animationEasing:"cubicOut",animationDelay:i=>i*70,
  grid:{left:0,right:0,top:28,bottom:8,containLabel:true},
  tooltip:{trigger:"item",confine:true,backgroundColor:"#172236",borderColor:"#4a639b",textStyle:{color:"#fff"},
    formatter:p=>`${M[p.dataIndex]}<br><b style="font-size:18px">${pct(p.data.value)}</b><br>${p.data.eur}`},
  xAxis:{type:"category",data:M,axisLine:{show:false},axisTick:{show:false},axisLabel:{color:"#8fa0ba"}},
  yAxis:{type:"value",splitLine:{lineStyle:{color:"#2c3a5280"}},axisLabel:{color:"#8fa0ba",formatter:"{value}%"}},
  series:[{type:"bar",barMaxWidth:34,data:D.map(barra),emphasis:{itemStyle:{shadowBlur:16,shadowColor:"#7aa2ff88"}},
    label:{show:true,color:"#c3cde0",fontSize:10,formatter:p=>pct(p.value)}}]});
addEventListener("resize",()=>chart.resize());
</script>
"""
            components.html(barras.replace("__D__", datos), height=375)
        with right, st.container(border=True):
            card_title("Peso y resultado por fondo")
            total = tree["valor_actual"].sum()

            def color(r):
                for limite, tono in [(-5, "#df5f69"), (-2, "#a8505a"), (0, "#6b4450"),
                                     (3, "#303947"), (8, "#3c6864"), (15, "#48947a")]:
                    if r < limite:
                        return tono
                return "#57c396"

            items = []
            for _, r in tree.iterrows():
                share = r["valor_actual"] / total * 100
                item = {"name": str(r["fund"]), "value": round(float(max(r["valor_actual"], total * 0.035)), 2),
                        "importe": eur(r["valor_actual"]), "peso": f"{share:.1f}%".replace(".", ","),
                        "rent": pct(r["rentabilidad"]), "itemStyle": {"color": color(r["rentabilidad"])}}
                if share < 3.5:
                    item["label"] = {"fontSize": 9, "lineHeight": 12}
                items.append(item)
            datos = json.dumps(items)

            mapa = r"""
<div style="position:relative;font-family:sans-serif">
  <div id="g" style="height:450px"></div>
  <div id="z" style="position:absolute;pointer-events:none;opacity:0;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:10px;color:#fff;border-radius:14px;border:2px solid #ffffff55;box-shadow:0 14px 36px #000c"></div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js"></script>
<script>
const chart=echarts.init(g);
chart.setOption({animationDuration:1200,
  series:[{type:"treemap",data:__D__,left:0,right:0,top:0,bottom:0,roam:false,nodeClick:false,breadcrumb:{show:false},
    levels:[{itemStyle:{borderColor:"transparent",borderWidth:0,gapWidth:4}}],
    itemStyle:{borderRadius:8},
    label:{show:true,position:"inside",color:"#fff",fontSize:12,fontWeight:600,lineHeight:18,overflow:"break",
      formatter:p=>`${p.name}\n${p.data.peso}`}}]});
const caja=(x,y,w,h)=>Object.assign(z.style,{left:x+"px",top:y+"px",width:w+"px",height:h+"px"});
const suave="all .25s cubic-bezier(.2,.9,.3,1.2)";
let actual=null;
const cerrar=()=>{actual=null;z.style.opacity=0};
chart.on("mouseover",p=>{
  if(!p.data||!p.data.importe){cerrar();return}
  if(actual===p.dataIndex) return;
  actual=p.dataIndex;
  const r=chart.getModel().getSeriesByIndex(0).getData().getItemLayout(p.dataIndex);
  z.style.transition="none"; caja(r.x,r.y,r.width,r.height); z.offsetWidth; z.style.transition=suave;
  z.style.background=p.data.itemStyle.color;
  z.innerHTML=`<div style="font-size:14px;font-weight:600">${p.name}</div><div style="font-size:24px;font-weight:700;margin:6px 0">${p.data.rent}</div><div style="font-size:15px">${p.data.importe}</div><div style="font-size:12px;opacity:.85">Peso ${p.data.peso}</div>`;
  const W=Math.min(Math.max(r.width*1.12,190),g.clientWidth), H=Math.min(Math.max(r.height*1.12,135),g.clientHeight);
  const parte=(pos,libre)=>libre>0?Math.min(Math.max(pos/libre,0),1):.5;
  caja(r.x-(W-r.width)*parte(r.x,g.clientWidth-r.width), r.y-(H-r.height)*parte(r.y,g.clientHeight-r.height), W, H);
  z.style.opacity=1;
});
chart.getZr().on("globalout",cerrar);
addEventListener("resize",()=>{cerrar();chart.resize()});
</script>
"""
            
            components.html(mapa.replace("__D__", datos), height=460)

        calendar_table(monthly)

        fund_ring(tree.sort_values("valor_actual", ascending=False))

# ==========================================================
# MOVIMIENTOS
# ==========================================================
else:
    header("Movimientos", "Historial de tus aportaciones")
    fund_filter = st.selectbox("Fondo", ["Todos"] + sorted(df["fund"].dropna().unique()), key="nova_activity_filter")
    tx = df if fund_filter == "Todos" else df[df["fund"] == fund_filter]
    tx = tx.sort_values("date", ascending=False)
    if tx.empty:
        st.info("No hay aportaciones registradas en esta cartera.")
    else:
        stats([("Operaciones", len(tx), ""), ("Capital aportado", eur(tx["amount"].sum()), ""),
               ("Aportación media", eur(tx["amount"].mean()), ""), ("Fondos distintos", tx["fund"].nunique(), "")])
        if fund_filter != "Todos":
            with st.container(border=True):
                card_title("Historial de compras")
                h = hist_df[hist_df["fund"] == fund_filter].sort_values("date")
                line = price_line(h, tx)
                fig = go.Figure()
                fig.add_scatter(x=line["date"], y=line["vl"], name="Valor liquidativo", line=dict(color=ACCENT, width=2.4))
                fig.add_scatter(x=tx["date"], y=tx["price"], name="Compras", mode="markers", marker=dict(size=10, color="#fff"))
                plot(fig, 340, "activity")
        movements_table(tx)