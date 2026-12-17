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
st.set_page_config(page_title="Inversiones", layout="wide", initial_sidebar_state="expanded")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"], .main .block-container {
        font-family: 'Inter', sans-serif;
        color: #f8fafc !important;
        font-variant-numeric: tabular-nums;
    }

    .stApp, div[data-testid="stSidebar"] {
        background-color: #0f172a !important;
    }

    div[data-testid="stSidebar"] {
        border-right: 1px solid #1e293b;
    }
    div[data-testid="stSidebar"] p,
    div[data-testid="stSidebar"] h2,
    div[data-testid="stSidebar"] label {
        color: #f8fafc !important;
    }

    .main .block-container {
        padding-top: 1.5rem;
    }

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

    /* Pestañas con presencia (como tu diseño original) */
    button[data-baseweb="tab"] p {
        color: #94a3b8 !important;
        font-size: 18px !important;
        font-weight: 500 !important;
        padding: 4px 8px !important;
    }
    button[aria-selected="true"] p {
        color: #3b82f6 !important;
        font-size: 18px !important;
        font-weight: 700 !important;
    }
    div[data-things="tab-border"] {
        background-color: #334155 !important;
    }

    /* Tarjetas KPI */
    .kpi-card {
        background-color: #1e293b;
        padding: 18px 20px;
        border-radius: 12px;
        border: 1px solid #334155;
        height: 112px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.15);
    }
    .kpi-label {
        margin: 0;
        font-size: 11px;
        color: #94a3b8;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .kpi-main {
        margin: 0;
        font-size: 22px;
        font-weight: 700;
        line-height: 1.2;
    }
    .kpi-sub {
        margin: 0;
        font-size: 12px;
        color: #94a3b8;
        font-weight: 500;
    }

    /* Tabla financiera fiel a tu estilo original */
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
        white-space: nowrap;
    }
    table.financial-table td {
        padding: 12px 16px;
        border-bottom: 0px solid #334155;
        font-weight: 500;
        vertical-align: middle;
        white-space: nowrap;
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
    """,
    unsafe_allow_html=True,
)


def generate_sparkline_svg(values):
    if not isinstance(values, list) or len(values) < 2:
        return ""
    try:
        values = [float(v) for v in values]
    except Exception:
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

    return f"""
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


def render_financial_table(df_styled, cols_color_render=None):
    df_clean = df_styled.dropna(how="all").reset_index(drop=True)
    html_table = ['<div class="financial-table-container"><table class="financial-table"><thead><tr>']
    for col in df_clean.columns:
        html_table.append(f"<th>{col}</th>")
    html_table.append("</tr></thead><tbody>")

    for _, row in df_clean.iterrows():
        if row.astype(str).str.strip().eq("").all():
            continue
        html_table.append("<tr>")
        for col in df_clean.columns:
            val = row[col]
            if isinstance(val, list):
                sparkline_content = generate_sparkline_svg(val)
                html_table.append(f"<td>{sparkline_content}</td>")
                continue

            val_str = str(val).strip()
            if val_str in ("nan", "None", "-"):
                val_str = "-"

            cell_class = ""
            if cols_color_render and col in cols_color_render and val_str != "-":
                if "-" in val_str:
                    cell_class = ' class="neg-val"'
                elif val_str not in ("0.00 %", "0.00 €", "+0.00 %", "+0.00 €") and any(
                    char.isdigit() for char in val_str
                ):
                    cell_class = ' class="pos-val"'
            html_table.append(f"<td{cell_class}>{val_str}</td>")
        html_table.append("</tr>")

    html_table.append("</tbody></table></div>")
    st.write("".join(html_table), unsafe_allow_html=True)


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
# SIDEBAR CON PROCESAMIENTO SEGURO DEL CSV
# ========================================================
with st.sidebar:
    st.markdown(
        "<h2 style='font-size: 16px; font-weight: 600; color: #f8fafc; margin-bottom: 10px; margin-top: 10px;'>👤 Cartera Activa</h2>",
        unsafe_allow_html=True,
    )
    usuario = st.selectbox("Elige cartera", ["Adrian", "Oscar", "Arancha"], label_visibility="collapsed")

    st.markdown("<hr style='border-color: #1e293b;'>", unsafe_allow_html=True)
    st.markdown(
        "<h2 style='font-size: 15px; font-weight: 600; color: #f8fafc; margin-bottom: 5px;'>📥 Importar Órdenes CSV</h2>",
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
                    resumen_vista.append({"Fondo": nombre_fondo, "Importe": f"{importe_val:.2f} €", "Estado": duplicado})

                df_resumen = pd.DataFrame(resumen_vista)
                st.markdown(
                    "<p style='font-size: 13px; font-weight: 600; color: #cbd5e1; margin-top: 10px;'>📋 Resumen de carga detectado:</p>",
                    unsafe_allow_html=True,
                )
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
    df_p = pd.DataFrame(data[1:], columns=data[0])

    df_p["vl"] = df_p["vl"].astype(str).str.replace(",", ".").str.strip()
    df_p["vl"] = pd.to_numeric(df_p["vl"], errors="coerce")

    df_p["date"] = pd.to_datetime(df_p["date"], errors="coerce")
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
        start_date = month_data.iloc[-1]["date"] if not month_data.empty else f_hist.iloc[0]["date"]
        sparklines_dict[f] = f_hist[f_hist["date"] >= start_date]["vl"].tolist()
    else:
        sparklines_dict[f] = []

final["Tendencia (1m)"] = final["fund"].map(sparklines_dict)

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
    else {"value": 0, "invested": 0, "profit": 0, "1d (%)": 0, "1d (€)": 0, "date": pd.Timestamp.today()}
)

# ==========================================================
# CÁLCULO DE VARIACIÓN MENSUAL (MTD)
# ==========================================================
var_mensual_porcentaje = 0.0
var_mensual_euros = 0.0
valores_mes = []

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
            var_mensual_porcentaje = (var_mensual_euros / cierre_anterior["value"]) * 100 if cierre_anterior["value"] else 0.0
            portfolio_mes = portfolio[portfolio["date_dt"] >= cierre_anterior["date_dt"]].sort_values("date_dt")
        else:
            var_mensual_euros = cierre_actual["profit"]
            var_mensual_porcentaje = (var_mensual_euros / cierre_actual["invested"]) * 100 if cierre_actual["invested"] else 0.0
            portfolio_mes = portfolio[
                (portfolio["date_dt"].dt.year == cierre_actual["date_dt"].year)
                & (portfolio["date_dt"].dt.month == cierre_actual["date_dt"].month)
            ].sort_values("date_dt")

        if not portfolio_mes.empty:
            valores_mes = portfolio_mes["value"].tolist()

# ==========================================
# VISTA GENERAL Y PANELES (KPIs)
# ==========================================
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <p class="kpi-label">💰 Estado del Capital</p>
            <p class="kpi-main" style="color: #60a5fa;">{last["value"]:,.2f} €</p>
            <p class="kpi-sub">Invertido: <span style="color: #f8fafc; font-weight: 600;">{last["invested"]:,.2f} €</span></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with kpi2:
    rentabilidad_total = (last["profit"] / last["invested"]) * 100 if last["invested"] else 0
    color_ganancia = "#10b981" if last["profit"] >= 0 else "#f43f5e"
    flecha_gan = "▲" if last["profit"] >= 0 else "▼"
    st.markdown(
        f"""
        <div class="kpi-card">
            <p class="kpi-label">🍀 Ganancia acumulada</p>
            <p class="kpi-main" style="color: {color_ganancia};">{last["profit"]:,.2f} €</p>
            <p class="kpi-sub">{flecha_gan} <span style="color: {color_ganancia}; font-weight: 600;">{rentabilidad_total:.2f}%</span> rentabilidad</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with kpi3:
    var_porcentaje = 0.0 if pd.isna(last["1d (%)"]) else float(last["1d (%)"])
    var_euros = 0.0 if pd.isna(last["1d (€)"]) else float(last["1d (€)"])
    color_var = "#10b981" if var_porcentaje >= 0 else "#f43f5e"
    flecha_var = "▲" if var_porcentaje >= 0 else "▼"
    signo = "+" if var_porcentaje >= 0 else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <p class="kpi-label">⚡ Variación Diaria</p>
            <p class="kpi-main" style="color: {color_var};">{signo}{var_euros:,.2f} €</p>
            <p class="kpi-sub">{flecha_var} <span style="color: {color_var}; font-weight: 600;">{signo}{var_porcentaje:.2f}%</span> última sesión</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with kpi4:
    color_var_mes = "#10b981" if var_mensual_porcentaje >= 0 else "#f43f5e"
    signo_mes = "+" if var_mensual_porcentaje >= 0 else ""

    sparkline_mes_html = ""
    if len(valores_mes) >= 2:
        referencia = valores_mes[0]
        min_v, max_v = min(valores_mes), max(valores_mes)
        rng = max_v - min_v if max_v != min_v else 1

        pct_referencia = 100 - (((referencia - min_v) / rng) * 100)
        pct_referencia = max(5, min(95, pct_referencia))

        width, height = 150, 35
        padding = 2
        points = []
        for i, v in enumerate(valores_mes):
            x = padding + (i / (len(valores_mes) - 1)) * (width - 2 * padding)
            y = (height - padding) - ((v - min_v) / rng) * (height - 2 * padding)
            points.append(f"{x},{y}")
        polyline_str = " ".join(points)
        ultimo_x, ultimo_y = points[-1].split(",")

        sparkline_mes_html = f"""
        <div class="sparkline-container" style="width: 100%;">
            <svg width="100%" height="{height}" viewBox="0 0 {width} {height}" preserveAspectRatio="none" style="display: block;">
                <defs>
                    <linearGradient id="bicolorGradientKPI" x1="0%" y1="0%" x2="0%" y2="100%">
                        <stop offset="0%" stop-color="#10b981" />
                        <stop offset="{pct_referencia}%" stop-color="#10b981" />
                        <stop offset="{pct_referencia}%" stop-color="#f43f5e" />
                        <stop offset="100%" stop-color="#f43f5e" />
                    </linearGradient>
                </defs>
                <line x1="{padding}" y1="{(height-padding)-((referencia-min_v)/rng)*(height-2*padding)}" x2="{width-padding}" y2="{(height-padding)-((referencia-min_v)/rng)*(height-2*padding)}" stroke="rgba(148, 163, 184, 0.15)" stroke-width="1" stroke-dasharray="2,2" />
                <polyline fill="none" stroke="url(#bicolorGradientKPI)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" points="{polyline_str}"/>
                <circle cx="{ultimo_x}" cy="{ultimo_y}" r="3" fill="{color_var_mes}"/>
            </svg>
        </div>
        """.replace("\n", "").strip()

    elif len(valores_mes) == 1:
        sparkline_mes_html = """
        <div class="sparkline-container" style="width: 100%; display: flex; align-items: center; justify-content: center;">
            <svg width="100%" height="35">
                <circle cx="75" cy="17.5" r="4" fill="#94a3b8" />
            </svg>
        </div>
        """

    kpi4_html = (
        f'<div class="kpi-card">'
        f'<p class="kpi-label">⚡ Variación Mes</p>'
        f'<div style="display: flex; justify-content: space-between; align-items: center; margin-top: 2px;">'
        f'<div>'
        f'<p class="kpi-main" style="color: {color_var_mes}; font-size: 20px;">{signo_mes}{var_mensual_euros:,.2f} €</p>'
        f'<p class="kpi-sub">({signo_mes}{var_mensual_porcentaje:.2f}%)</p>'
        f'</div>'
        f'<div style="width: 150px; margin-left: 10px; flex-shrink: 0;">{sparkline_mes_html}</div>'
        f'</div>'
        f'</div>'
    )
    st.markdown(kpi4_html, unsafe_allow_html=True)

st.markdown("<div style='margin-top: 25px;'></div>", unsafe_allow_html=True)

tab_resumen, tab_graficos, tab_evolucion, tab_distribucion, tab_detalles = st.tabs(
    [
        "📋 Resumen de Fondos",
        "📈 Gráficos de Evolución",
        "📊 Historial de Evolución",
        "⚖️ Distribución",
        "🔍 Detalle de Aportaciones",
    ]
)

# TAB 1: RESUMEN DE FONDOS
with tab_resumen:
    final_html = final.copy()
    for col in ["Invertido", "Valor actual", "Ganancia", "Precio VL"]:
        final_html[col] = final_html[col].map(lambda x: f"{x:,.2f} €" if pd.notnull(x) else "-")
    for col in ["Rentabilidad (%)", "1 día (%)", "7 días (%)", "1 mes (%)"]:
        final_html[col] = final_html[col].map(lambda x: f"{x:.2f} %" if pd.notnull(x) else "-")

    final_html["Última actualización"] = final_html["Última actualización"].apply(
        lambda x: x.strftime("%d/%m/%Y") if pd.notnull(x) else ""
    )

    columnas_ordenadas = [
        "Fondo",
        "Invertido",
        "Valor actual",
        "Ganancia",
        "Rentabilidad (%)",
        "1 día (%)",
        "7 días (%)",
        "1 mes (%)",
        "Tendencia (1m)",
        "Precio VL",
        "Última actualización",
    ]
    columnas_existentes = [c for c in columnas_ordenadas if c in final_html.columns]

    render_financial_table(
        final_html[columnas_existentes],
        cols_color_render=["Ganancia", "Rentabilidad (%)", "1 día (%)", "7 días (%)", "1 mes (%)"],
    )

# TAB 2: GRÁFICOS DE EVOLUCIÓN
with tab_graficos:
    if not portfolio.empty:
        fig_evo = go.Figure()
        fig_evo.add_trace(
            go.Scatter(
                x=portfolio["date"],
                y=portfolio["value"],
                name="Valor actual (€)",
                mode="lines",
                line=dict(color="#60a5fa", width=2.5),
            )
        )
        fig_evo.add_trace(
            go.Scatter(
                x=portfolio["date"],
                y=portfolio["invested"],
                name="Capital invertido (€)",
                mode="lines",
                line=dict(color="#94a3b8", width=2, dash="dot"),
            )
        )
        fig_evo.update_layout(
            height=400,
            paper_bgcolor="#1e293b",
            plot_bgcolor="#0f172a",
            font=dict(family="Inter, sans-serif", color="#f8fafc"),
            margin=dict(l=20, r=20, t=24, b=20),
            hovermode="x unified",
        )
        st.plotly_chart(fig_evo, use_container_width=True)

# TAB 3: HISTORIAL DE EVOLUCIÓN
with tab_evolucion:
    if not portfolio.empty:
        hist_view = portfolio[["date", "invested", "value", "profit", "1d (€)", "1d (%)"]].sort_values("date", ascending=False).copy()
        hist_view["Fecha"] = pd.to_datetime(hist_view["date"]).dt.strftime("%d/%m/%Y")
        hist_view["Invertido"] = hist_view["invested"].map("{:,.2f} €".format)
        hist_view["Valor"] = hist_view["value"].map("{:,.2f} €".format)
        hist_view["Ganancia"] = hist_view["profit"].map("{:,.2f} €".format)
        hist_view["1d (€)"] = hist_view["1d (€)"].map(lambda x: f"{x:,.2f} €" if pd.notnull(x) else "-")
        hist_view["1d (%)"] = hist_view["1d (%)"].map(lambda x: f"{x:.2f} %" if pd.notnull(x) else "-")

        render_financial_table(
            hist_view[["Fecha", "Invertido", "Valor", "Ganancia", "1d (€)", "1d (%)"]],
            cols_color_render=["Ganancia", "1d (€)", "1d (%)"],
        )

# TAB 4: DISTRIBUCIÓN
with tab_distribucion:
    dist_df = final[["Fondo", "Valor actual"]].copy()
    dist_df["Valor num"] = pd.to_numeric(
        dist_df["Valor actual"].astype(str).str.replace(" €", "", regex=False).str.replace(",", "", regex=False),
        errors="coerce",
    ).fillna(0.0)
    dist_df = dist_df[dist_df["Valor num"] > 0]

    if not dist_df.empty:
        fig_donut = go.Figure(
            data=[
                go.Pie(
                    labels=dist_df["Fondo"],
                    values=dist_df["Valor num"],
                    hole=0.55,
                    textinfo="label+percent",
                )
            ]
        )
        fig_donut.update_layout(
            height=400,
            paper_bgcolor="#1e293b",
            plot_bgcolor="#0f172a",
            font=dict(family="Inter, sans-serif", color="#f8fafc"),
            margin=dict(l=20, r=20, t=24, b=20),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

# TAB 5: DETALLE DE APORTACIONES
with tab_detalles:
    det_df = df.copy()
    if not det_df.empty:
        det_df = det_df.sort_values("date", ascending=False)
        det_df["Fecha"] = pd.to_datetime(det_df["date"]).dt.strftime("%d/%m/%Y")
        det_df["Fondo"] = det_df["fund"].fillna("Desconocido")
        det_df["Importe"] = det_df["amount"].map(lambda x: f"{x:,.2f} €" if pd.notnull(x) else "-")
        det_df["VL Compra"] = det_df["price"].map(lambda x: f"{x:,.4f} €" if pd.notnull(x) else "-")
        det_df["Participaciones"] = det_df["units"].map(lambda x: f"{x:,.4f}" if pd.notnull(x) else "-")
        det_df["Valor Actual"] = det_df["valor_actual"].map(lambda x: f"{x:,.2f} €" if pd.notnull(x) else "-")
        det_df["Ganancia"] = det_df["beneficio"].map(lambda x: f"{x:,.2f} €" if pd.notnull(x) else "-")
        det_df["Rentabilidad"] = det_df["rentabilidad"].map(lambda x: f"{x:.2f} %" if pd.notnull(x) else "-")

        render_financial_table(
            det_df[["Fecha", "Fondo", "Importe", "VL Compra", "Participaciones", "Valor Actual", "Ganancia", "Rentabilidad"]],
            cols_color_render=["Ganancia", "Rentabilidad"],
        )