import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from html import escape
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
    @import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap');
    :root { --ink:#f1f5fb; --muted:#a9b6ca; --line:#2c3a52; --accent:#7aa2ff; --up:#52d6a0; --down:#ff8793; --card:#172236; }
    html, body, .stApp, button, input { font-family:'Figtree', sans-serif; font-variant-numeric:tabular-nums; }
    .stApp { background:#0e1626; color:var(--ink); }
    [data-testid="stHeader"] { background:transparent; }
    .block-container { max-width:1360px; padding:2.2rem 2.4rem 3rem; }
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
    @media(max-width:900px) { .block-container { padding:1.2rem .9rem 2rem; } .summary { padding:22px; } }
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
    page = st.radio("Sección", ["Resumen", "Cartera", "Análisis", "Movimientos"], key="nova_page")
    st.divider()
    if st.button("🔄 Actualizar cotizaciones", use_container_width=True, type="primary"):
        with st.spinner("Conectando con mercados..."):
            actualizar_valores()
        st.success("Datos actualizados")
        st.cache_data.clear()
        st.rerun()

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
# RESUMEN
# ==========================================================
if page == "Resumen":
    header(f"Hola, {usuario}", f"Situación de tu cartera a {asof}")
    facts = "".join(
        f"<div><small>{label}</small><b class='{tone(v)}'>{eur(v, True)}</b><em class='{tone(v)}'>{pct(p)}</em></div>"
        for label, v, p in [
            ("Resultado total", total_profit, total_return),
            ("Último día", daily_eur, daily_pct),
            ("Este mes", var_mensual_euros, var_mensual_porcentaje),
        ]
    )
    st.markdown(
        f"<div class='summary'><div><small>Valor de la cartera</small><div class='big'>{eur(total_value)}</div>"
        f"<small>Aportado: {eur(total_invested)}</small></div><div class='facts'>{facts}</div></div>",
        unsafe_allow_html=True,
    )

    stats([("Patrimonio", eur(total_value), ""), ("Capital aportado", eur(total_invested), ""),
           ("Rentabilidad", pct(total_return), tone(total_return)), ("Posiciones", len(resumen), "")])

    main_col, side_col = st.columns([2.1, 1], gap="medium")
    with main_col, st.container(border=True):
        card_title("Evolución")
        periods = {"90 días": 3, "6 meses": 6, "12 meses": 12, "Año actual": "ytd", "Todo": None}
        period = st.radio("Periodo", list(periods), index=4, horizontal=True, label_visibility="collapsed")
        if portfolio.empty:
            st.info("Aún no hay histórico. Importa órdenes o actualiza las cotizaciones.")
        else:
            data = portfolio
            if periods[period] == "ytd":
                data = data[data["date"].dt.year == data["date"].max().year]
            elif periods[period]:
                data = data[data["date"] >= data["date"].max() - pd.DateOffset(months=periods[period])]
            fig = go.Figure()
            fig.add_scatter(x=data["date"], y=data["value"], name="Valor", line=dict(color=ACCENT, width=2.8))
            fig.add_scatter(x=data["date"], y=data["invested"], name="Aportado", line=dict(color=MUTED, width=1.5, dash="dot"))
            fig.update_traces(hovertemplate="%{y:,.2f} €")
            fig.update_layout(hovermode="x unified")
            plot(fig, 360, "evolution")
    with side_col, st.container(border=True):
        card_title("Distribución")
        mix = resumen[resumen["valor_actual"] > 0].sort_values("valor_actual", ascending=False)
        rows = ""
        for _, r in mix.iterrows():
            w = r["valor_actual"] / mix["valor_actual"].sum() * 100
            rows += (f"<div class='row'><div><span>{escape(str(r['fund']))}</span><b>{w:.1f}%</b></div>"
                     f"<div><span>{eur(r['valor_actual'])}</span></div>"
                     f"<i style='width:{w:.1f}%'></i></div>")
        with st.container(height=405, border=False):
            st.markdown(rows or "Sin posiciones todavía.", unsafe_allow_html=True)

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
        show = pos[["fund", "medio", "Precio VL", "valor_actual", "invertido", "beneficio", "rentabilidad", "peso", "fecha", "Días actualización", *moves]]
        show.columns = ["Fondo", "VL medio compra", "VL actual", "Valor", "Aportado", "Resultado", "Rentabilidad", "Peso", "Fecha último VL", "Días sin actualizar", *moves]
        table(show, {"VL medio compra": lambda v: eur(v, dec=3), "VL actual": lambda v: eur(v, dec=3), "Valor": eur, "Aportado": eur, "Resultado": lambda v: eur(v, True), "Rentabilidad": pct,
                     "Peso": "{:.1f}%", **{c: pct for c in moves}}, ["Resultado", "Rentabilidad", *moves])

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

        with st.container(border=True):
            card_title("Distribución por fondo")
            ring = tree.sort_values("valor_actual", ascending=False)
            total = ring["valor_actual"].sum()
            colors = [PALETTE[i % len(PALETTE)] for i in range(len(ring))]
            chart_col, legend_col = st.columns([1, 1.15], gap="large", vertical_alignment="center")
            with chart_col:
                fig = go.Figure(go.Pie(
                    labels=ring["fund"], values=ring["valor_actual"], hole=0.74, sort=False,
                    direction="clockwise", textinfo="none",
                    marker=dict(colors=colors, line=dict(color="#172236", width=4)),
                    hovertemplate="<b>%{label}</b><br>%{value:,.2f} €<br>%{percent}<extra></extra>",
                ))
                fig.add_annotation(text=f"<b>{eur(total, dec=0)}</b>", x=0.5, y=0.53, showarrow=False,
                                   font=dict(size=26, color="#f1f5fb"))
                fig.add_annotation(text=f"{len(ring)} fondos", x=0.5, y=0.42, showarrow=False, font=dict(size=13))
                fig.update_layout(showlegend=False)
                plot(fig, 390, "ring")
            with legend_col:
                rows = "".join(
                    f"<div class='row'><div><span><span style='color:{c}'>●</span>&nbsp; {escape(str(f))}</span>"
                    f"<span>{eur(v)} &nbsp; <b>{v / total * 100:.1f}%</b></span></div></div>"
                    for f, v, c in zip(ring["fund"], ring["valor_actual"], colors)
                )
                st.markdown(rows, unsafe_allow_html=True)

        left, right = st.columns(2, gap="medium")
        with left, st.container(border=True):
            card_title("Rentabilidad por mes")
            fig = go.Figure(go.Bar(
                x=monthly["date"], y=monthly["pct"], customdata=monthly["eur"],
                marker_color=[UP if v >= 0 else DOWN for v in monthly["pct"]],
                hovertemplate="%{x|%m/%Y}: %{y:+.2f}% (%{customdata:+,.2f} €)<extra></extra>",
            ))
            fig.update_yaxes(ticksuffix="%")
            plot(fig, 340, "monthly")
        with right, st.container(border=True):
            card_title("Peso y resultado por fondo")
            fig = px.treemap(tree, path=["fund"], values="valor_actual", color="rentabilidad",
                             color_continuous_scale=["#a8404d", "#34425c", "#23825f"], color_continuous_midpoint=0)
            fig.update_traces(hovertemplate="<b>%{label}</b><br>%{value:,.2f} €<extra></extra>")
            fig.update_layout(coloraxis_showscale=False)
            plot(fig, 340, "treemap")

        with st.container(border=True):
            card_title("Calendario de rentabilidad")
            names = "Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic".split()
            cal = monthly.pivot(index="year", columns="month", values="pct").reindex(columns=range(1, 13))
            cal.columns = names
            cal["Año"] = ((1 + cal[names] / 100).prod(axis=1, min_count=1) - 1) * 100
            cal = cal.sort_index(ascending=False).rename_axis("Ejercicio").reset_index()
            cols = names + ["Año"]
            table(cal, {c: pct for c in cols}, cols)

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
        show = tx[["date", "fund", "amount", "price", "current_price", "units", "valor_actual", "beneficio", "rentabilidad"]]
        show.columns = ["Fecha", "Fondo", "Importe", "Precio de compra", "VL actual", "Participaciones", "Valor actual", "Resultado", "Rentabilidad"]
        table(show, {
            "Fecha": lambda d: d.strftime("%d/%m/%Y") if pd.notna(d) else "—",
            "Importe": eur, "Precio de compra": lambda v: eur(v, dec=4), "Participaciones": "{:.4f}", "VL actual": lambda v: eur(v, dec=4),
            "Valor actual": eur, "Resultado": lambda v: eur(v, True), "Rentabilidad": pct,
        }, ["Resultado", "Rentabilidad"])