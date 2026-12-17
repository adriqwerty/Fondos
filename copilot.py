"""Panel de carteras de fondos. Ejecutar con: streamlit run main_profesional.py

Requiere las hojas Fondos, HistoricoVL y Aportaciones_A/B/C, además del
secreto gcp_service_account. La actualización externa es opcional.
"""
from __future__ import annotations

from html import escape
from io import BytesIO

import gspread
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from google.oauth2.service_account import Credentials

try:
    from actualizar_valores import actualizar_valores
except ImportError:
    actualizar_valores = None


st.set_page_config(
    page_title="Atlas | Gestión patrimonial",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

SHEET_ID = "1QA6bpWTw_uILBwO3-z7GXfA3QOGor_EoX4m-ljdsTe4"
SHEETS = {"Adrian": "Aportaciones_A", "Oscar": "Aportaciones_B", "Arancha": "Aportaciones_C"}
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
COLORS = ["#6B9CFF", "#50CBA9", "#A38BFA", "#F6BC71", "#F07D93", "#5AC4E0", "#8DC97C"]
PLOT_BG = "rgba(0,0,0,0)"

CSS = """
<style>
:root {color-scheme: dark;}
.stApp {background: #0B1020; color: #E7EDFA;}
[data-testid="stSidebar"] {background:#10182A; border-right:1px solid #26324A;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1560px; padding-top:1.6rem; padding-bottom:3.5rem;}
h1,h2,h3 {letter-spacing:-.035em;}
[data-testid="stMetric"] {background:#151F33;border:1px solid #29374F;border-radius:16px;padding:17px 19px;min-height:128px;}
[data-testid="stMetricLabel"] {color:#9BACCA;}
[data-testid="stMetricValue"] {font-weight:700;letter-spacing:-.045em;}
[data-testid="stMetricDelta"] {font-size:.88rem;}
[data-testid="stTabs"] button {font-weight:600;}
[data-testid="stTabs"] button[aria-selected="true"] {color:#90B6FF;}
[data-testid="stDataFrame"] {border:1px solid #29374F;border-radius:12px;overflow:hidden;}
.stButton button[kind="primary"] {background:#3F74F5;border:1px solid #3F74F5;color:white;border-radius:10px;font-weight:650;}
.stButton button {border-radius:10px;}
.hero {border:1px solid #2A3955; background:linear-gradient(115deg,#192743,#111B30 70%);border-radius:18px;padding:23px 27px;margin-bottom:23px;}
.eyebrow {color:#95B7FF;font-size:.73rem;letter-spacing:.15em;text-transform:uppercase;font-weight:800;margin:0 0 8px;}
.hero h1 {font-size:clamp(1.55rem,2.8vw,2.25rem);margin:0;color:#F0F5FF;line-height:1.18;}
.hero p:last-child {color:#AABBD8;margin:9px 0 0;font-size:.92rem;}
.section-note {color:#96A8C5;font-size:.85rem;margin:2px 0 14px;}
.sidebar-title {color:#DCE7FA;font-size:.73rem;font-weight:800;letter-spacing:.15em;text-transform:uppercase;margin:1.2rem 0 .6rem;}
@media(max-width:650px){.block-container{padding-left:.9rem;padding-right:.9rem}.hero{padding:18px}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def euros(value: float, decimals: int = 2) -> str:
    if pd.isna(value) or not np.isfinite(value):
        return "—"
    return f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def pct(value: float) -> str:
    return "—" if pd.isna(value) or not np.isfinite(value) else f"{value:+.2f} %".replace(".", ",")


def safe_div(numer: float, denom: float) -> float:
    return float(numer / denom) if pd.notna(denom) and denom != 0 else np.nan


def parse_number(series: pd.Series) -> pd.Series:
    """Admite decimales españoles, miles y sufijos EUR."""
    s = series.astype("string").str.replace(r"(?i)\s*(?:EUR|€)\s*", "", regex=True).str.strip()
    # Si hay ambos separadores, se asume ',' decimal y '.' de miles.
    both = s.str.contains(",", regex=False, na=False) & s.str.contains(".", regex=False, na=False)
    s.loc[both] = s.loc[both].str.replace(".", "", regex=False)
    s = s.str.replace(" ", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")


def parse_dates(series: pd.Series) -> pd.Series:
    values = series.astype("string").str.strip()
    european = pd.to_datetime(values, format="%d/%m/%Y", errors="coerce")
    iso = pd.to_datetime(values, format="%Y-%m-%d", errors="coerce")
    return european.fillna(iso).dt.normalize()


@st.cache_resource(show_spinner=False)
def sheets_client():
    if "gcp_service_account" not in st.secrets:
        raise RuntimeError("Falta el secreto 'gcp_service_account' en Streamlit.")
    credentials = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=SCOPES
    )
    return gspread.authorize(credentials)


@st.cache_data(ttl=300, show_spinner=False)
def read_sheet(name: str) -> pd.DataFrame:
    values = sheets_client().open_by_key(SHEET_ID).worksheet(name).get_all_values()
    if not values:
        return pd.DataFrame()
    return pd.DataFrame(values[1:], columns=[c.strip() for c in values[0]])


def require_columns(frame: pd.DataFrame, cols: list[str], sheet: str) -> None:
    missing = sorted(set(cols) - set(frame.columns))
    if missing:
        raise ValueError(f"La hoja '{sheet}' no contiene estas columnas: {', '.join(missing)}")


def sanitize_catalog(raw: pd.DataFrame) -> pd.DataFrame:
    require_columns(raw, ["isin", "fondo"], "Fondos")
    out = raw.copy()
    out["isin"] = out["isin"].astype(str).str.strip().str.upper()
    out["fondo"] = out["fondo"].astype(str).str.strip()
    out = out[(out["isin"] != "") & (out["fondo"] != "")].drop_duplicates("isin", keep="last")
    out["orden"] = pd.to_numeric(out["orden"], errors="coerce") if "orden" in out else 9999
    return out.sort_values(["orden", "fondo"], na_position="last")


def sanitize_transactions(raw: pd.DataFrame, catalog: pd.DataFrame) -> pd.DataFrame:
    require_columns(raw, ["date", "amount", "price", "isin"], "Aportaciones")
    out = raw.copy()
    out["date"] = parse_dates(out["date"])
    out["amount"] = parse_number(out["amount"])
    out["price"] = parse_number(out["price"])
    out["isin"] = out["isin"].astype(str).str.strip().str.upper()
    out["fund"] = out["isin"].map(catalog.set_index("isin")["fondo"])
    if "fund" in raw:
        out["fund"] = out["fund"].fillna(raw["fund"].astype(str).str.strip())
    invalid = out["date"].isna() | out["amount"].isna() | (out["amount"] <= 0) | out["price"].isna() | (out["price"] <= 0)
    if invalid.any():
        st.warning(f"Se han descartado {int(invalid.sum())} aportaciones con fecha, importe o precio no válidos.")
    out = out.loc[~invalid].copy()
    out["units"] = out["amount"] / out["price"]
    return out


def sanitize_history(raw: pd.DataFrame, catalog: pd.DataFrame) -> pd.DataFrame:
    require_columns(raw, ["date", "isin", "vl"], "HistoricoVL")
    out = raw.copy()
    out["date"] = parse_dates(out["date"])
    out["isin"] = out["isin"].astype(str).str.strip().str.upper()
    out["vl"] = parse_number(out["vl"])
    out = out.dropna(subset=["date", "vl"])
    out = out[out["vl"] > 0]
    out = out.sort_values("date").drop_duplicates(["date", "isin"], keep="last")
    out["fund"] = out["isin"].map(catalog.set_index("isin")["fondo"])
    return out.sort_values(["isin", "date"])


def current_positions(transactions: pd.DataFrame, history: pd.DataFrame, catalog: pd.DataFrame) -> pd.DataFrame:
    latest = history.sort_values("date").groupby("isin", as_index=False).tail(1)
    last_price = latest.set_index("isin")["vl"]
    last_date = latest.set_index("isin")["date"]
    bought = transactions.groupby("isin", as_index=False).agg(
        invested=("amount", "sum"), units=("units", "sum"), operations=("isin", "size")
    )
    result = bought.merge(catalog[["isin", "fondo", "orden"]], on="isin", how="left")
    result["fund"] = result["fondo"].fillna(result["isin"])
    result["nav"] = result["isin"].map(last_price)
    result["nav_date"] = result["isin"].map(last_date)
    result["value"] = result["units"] * result["nav"]
    result["profit"] = result["value"] - result["invested"]
    result["return_pct"] = result["profit"] / result["invested"] * 100
    return result.sort_values(["orden", "fund"], na_position="last")


def nav_changes(history: pd.DataFrame, isin: str) -> dict:
    rows = history[history["isin"] == isin].sort_values("date")
    if rows.empty:
        return {"1D": np.nan, "7D": np.nan, "30D": np.nan}
    end = rows.iloc[-1]
    values = {}
    previous = rows.iloc[-2]["vl"] if len(rows) >= 2 else np.nan
    values["1D"] = (end["vl"] / previous - 1) * 100 if pd.notna(previous) else np.nan
    for days, name in [(7, "7D"), (30, "30D")]:
        older = rows[rows["date"] <= end["date"] - pd.Timedelta(days=days)]
        values[name] = (end["vl"] / older.iloc[-1]["vl"] - 1) * 100 if not older.empty else np.nan
    return values


def build_evolution(transactions: pd.DataFrame, history: pd.DataFrame) -> pd.DataFrame:
    """Valor diario basado en participaciones y último VL conocido, sin inventar cotizaciones.

    Solo se publica el total cuando existe cotización para todos los fondos activos.
    Las fechas finales se limitan a la última cotización realmente disponible.
    """
    if transactions.empty or history.empty:
        return pd.DataFrame(columns=["date", "invested", "value", "profit", "daily_eur", "daily_pct", "cashflow"])
    final_date = history[history["isin"].isin(transactions["isin"].unique())]["date"].max()
    first_date = transactions["date"].min()
    if pd.isna(final_date) or final_date < first_date:
        return pd.DataFrame(columns=["date", "invested", "value", "profit", "daily_eur", "daily_pct", "cashflow"])
    trans = transactions[transactions["date"] <= final_date].copy()
    dates = pd.date_range(first_date, final_date, freq="D")
    total_invested = pd.Series(0.0, index=dates)
    total_value = pd.Series(0.0, index=dates)
    total_flows = pd.Series(0.0, index=dates)
    complete = pd.Series(True, index=dates)

    for isin, group in trans.groupby("isin"):
        invested = group.groupby("date")["amount"].sum().reindex(dates, fill_value=0.0)
        units = group.groupby("date")["units"].sum().reindex(dates, fill_value=0.0)
        running_units = units.cumsum()
        prices = (history[history["isin"] == isin].drop_duplicates("date", keep="last")
                  .set_index("date")["vl"].sort_index())
        prices = prices.reindex(prices.index.union(dates)).sort_index().ffill().reindex(dates)
        # Antes de la primera compra no hace falta disponer de VL.
        eligible = (running_units <= 0) | prices.notna()
        complete &= eligible
        total_invested += invested.cumsum()
        total_flows += invested
        total_value += (running_units * prices).where(running_units > 0, 0).fillna(0)

    evolution = pd.DataFrame({"date": dates, "invested": total_invested.values,
                              "value": total_value.values, "cashflow": total_flows.values,
                              "complete": complete.values})
    evolution = evolution[evolution["complete"] & (evolution["invested"] > 0)].copy()
    if evolution.empty:
        return evolution
    evolution["profit"] = evolution["value"] - evolution["invested"]
    evolution["daily_eur"] = evolution["value"].diff() - evolution["cashflow"]
    evolution["daily_pct"] = evolution.apply(
        lambda r: safe_div(r["daily_eur"] * 100, r["value"] - r["daily_eur"] - r["cashflow"]), axis=1
    )
    # Un salto a través de días sin valoración completa no es una variación diaria real.
    gap = evolution["date"].diff().dt.days.ne(1)
    evolution.loc[gap, ["daily_eur", "daily_pct"]] = np.nan
    return evolution.drop(columns="complete").reset_index(drop=True)


def monthly_summary(evolution: pd.DataFrame) -> pd.DataFrame:
    if evolution.empty:
        return pd.DataFrame()
    e = evolution.copy()
    e["period"] = e["date"].dt.to_period("M")
    closes = e.groupby("period", as_index=False).last()
    closes["profit_delta"] = closes["profit"].diff()
    closes["return_pct"] = closes["profit_delta"] / closes["value"].shift(1) * 100
    if not closes.empty:
        closes.loc[0, "profit_delta"] = closes.loc[0, "profit"]
        closes.loc[0, "return_pct"] = safe_div(closes.loc[0, "profit"] * 100, closes.loc[0, "invested"])
    return closes


def plot_style(fig: go.Figure, height: int = 390) -> go.Figure:
    fig.update_layout(
        template="plotly_dark", paper_bgcolor=PLOT_BG, plot_bgcolor=PLOT_BG,
        font=dict(color="#B9C8E2", family="sans-serif"),
        height=height, margin=dict(l=5, r=8, t=30, b=8),
        hovermode="x unified", legend=dict(orientation="h", y=1.12, x=0),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(128,151,190,.14)", zerolinecolor="rgba(128,151,190,.24)")
    return fig



def parse_csv(file, catalog: pd.DataFrame, existing: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    content = file.getvalue()
    try:
        raw = pd.read_csv(BytesIO(content), sep=";", dtype=str, encoding="utf-8-sig")
    except UnicodeDecodeError:
        raw = pd.read_csv(BytesIO(content), sep=";", dtype=str, encoding="cp1252")
    cols = ["Fecha de la orden", "ISIN", "Importe estimado", "Nº de participaciones"]
    require_columns(raw, cols, "CSV del banco")
    preview = pd.DataFrame()
    preview["date"] = parse_dates(raw["Fecha de la orden"])
    preview["isin"] = raw["ISIN"].astype(str).str.strip().str.upper()
    preview["amount"] = parse_number(raw["Importe estimado"])
    preview["units"] = parse_number(raw["Nº de participaciones"])
    preview["price"] = preview["amount"] / preview["units"]
    preview["fund"] = preview["isin"].map(catalog.set_index("isin")["fondo"])

    current_keys = set(zip(existing["date"].dt.strftime("%Y-%m-%d"), existing["isin"], existing["amount"].round(2)))
    imported_keys = set()
    statuses, rows = [], []
    for row in preview.itertuples(index=False):
        valid = (pd.notna(row.date) and pd.notna(row.amount) and row.amount > 0
                 and pd.notna(row.units) and np.isfinite(row.units) and row.units > 0
                 and pd.notna(row.price) and np.isfinite(row.price) and pd.notna(row.fund))
        if not valid:
            statuses.append("Revisar: datos inválidos o ISIN desconocido")
            continue
        key = (row.date.strftime("%Y-%m-%d"), row.isin, round(float(row.amount), 2))
        if key in current_keys or key in imported_keys:
            statuses.append("Duplicado")
            continue
        imported_keys.add(key)
        statuses.append("Lista para importar")
        rows.append([row.date.strftime("%d/%m/%Y"), round(float(row.amount), 2),
                     round(float(row.price), 8), row.fund, row.isin])
    preview["Estado"] = statuses
    return preview, rows


def sidebar(catalog: pd.DataFrame) -> str:
    with st.sidebar:
        st.markdown('<div class="sidebar-title">Área de trabajo</div>', unsafe_allow_html=True)
        user = st.selectbox("Cartera activa", list(SHEETS))
        st.caption("Datos sincronizados con Google Sheets · Caché de 5 min")
        st.divider()
        st.markdown('<div class="sidebar-title">Operaciones</div>', unsafe_allow_html=True)
        file = st.file_uploader("Importar órdenes (CSV)", type=["csv"])
        if file is not None:
            try:
                existing = sanitize_transactions(read_sheet(SHEETS[user]), catalog)
                preview, rows = parse_csv(file, catalog, existing)
                st.caption(f"{len(rows)} nuevas de {len(preview)} filas analizadas")
                show = preview[["date", "fund", "amount", "Estado"]].copy()
                show["date"] = show["date"].dt.strftime("%d/%m/%Y")
                show["amount"] = show["amount"].apply(euros)
                st.dataframe(show.rename(columns={"date": "Fecha", "fund": "Fondo", "amount": "Importe"}),
                             hide_index=True, width="stretch", height=220)
                if st.button("Confirmar importación", type="primary", width="stretch", disabled=not rows):
                    sheets_client().open_by_key(SHEET_ID).worksheet(SHEETS[user]).append_rows(
                        rows, value_input_option="USER_ENTERED"
                    )
                    read_sheet.clear()
                    st.success(f"Se han incorporado {len(rows)} operaciones.")
                    st.rerun()
            except (ValueError, gspread.exceptions.APIError) as exc:
                st.error(f"No se pudo validar el CSV: {exc}")
        st.divider()
        if actualizar_valores is None:
            st.caption("Actualización de cotizaciones no disponible: falta actualizar_valores.py")
        elif st.button("Actualizar cotizaciones", width="stretch"):
            try:
                with st.spinner("Actualizando valores liquidativos…"):
                    actualizar_valores()
                read_sheet.clear()
                st.success("Cotizaciones actualizadas")
                st.rerun()
            except Exception as exc:
                st.error(f"No se han podido actualizar las cotizaciones: {exc}")
        st.divider()
        st.caption("Importes expresados en EUR. Rentabilidades orientativas sin ajustar por impuestos o comisiones externas.")
    return user


def dashboard(user: str, catalog: pd.DataFrame, transactions: pd.DataFrame, history: pd.DataFrame) -> None:
    positions = current_positions(transactions, history, catalog)
    evolution = build_evolution(transactions, history)
    latest_nav = history[history["isin"].isin(transactions["isin"])]["date"].max()
    last_dates = positions["nav_date"].dropna()
    min_nav = last_dates.min() if not last_dates.empty else pd.NaT
    max_nav = last_dates.max() if not last_dates.empty else pd.NaT

    st.markdown(f'''<div class="hero"><p class="eyebrow">ATLAS / INFORME PATRIMONIAL</p>
    <h1>Cartera de {escape(user)}</h1><p>Seguimiento de inversiones, evolución y distribución del patrimonio.</p></div>''',
                unsafe_allow_html=True)
    if positions.empty:
        st.info("Todavía no hay aportaciones válidas para esta cartera.")
        return
    if positions["nav"].isna().any():
        unknown = ", ".join(positions.loc[positions["nav"].isna(), "fund"].astype(str))
        st.warning(f"Faltan cotizaciones para: {unknown}. Los totales de la cartera no se muestran como completos.")
    if pd.notna(min_nav) and pd.notna(max_nav) and min_nav < max_nav:
        st.caption(f"Últimos VL por fondo entre {min_nav:%d/%m/%Y} y {max_nav:%d/%m/%Y}. Algunas cotizaciones pueden estar desfasadas.")
    elif pd.notna(latest_nav):
        st.caption(f"Última fecha de valor liquidativo registrada: {latest_nav:%d/%m/%Y}.")

    complete = positions["nav"].notna().all()
    capital = float(positions["invested"].sum())
    value = float(positions["value"].sum()) if complete else np.nan
    profit = value - capital
    gross_return = safe_div(profit * 100, capital)
    monthly = monthly_summary(evolution)
    monthly_change = float(monthly.iloc[-1]["profit_delta"]) if complete and not monthly.empty else np.nan
    monthly_pct = float(monthly.iloc[-1]["return_pct"]) if complete and not monthly.empty else np.nan

    daily = evolution.iloc[-1] if not evolution.empty else None
    daily_value = float(daily["daily_eur"]) if daily is not None and complete else np.nan
    daily_percent = float(daily["daily_pct"]) if daily is not None and complete else np.nan
    a, b, c, d, e = st.columns(5)
    a.metric("Patrimonio actual", euros(value), help="Suma de participaciones × último VL disponible")
    b.metric("Capital aportado", euros(capital), help="Suma de las aportaciones registradas")
    c.metric("Resultado acumulado", euros(profit), pct(gross_return), delta_color="normal")
    d.metric("Cambio diario*", euros(daily_value), pct(daily_percent))
    e.metric("Cambio del mes*", euros(monthly_change), pct(monthly_pct))
    st.markdown('<p class="section-note">* Cambio diario: variación desde el día anterior descontando aportaciones. Cambio mensual: variación del resultado frente al cierre anterior. No son TWR/XIRR.</p>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Resumen", "Evolución", "Rendimiento mensual", "Distribución", "Operaciones"
    ])

    with tab1:
        st.subheader("Posiciones de la cartera")
        rows = positions.copy()
        for period in ["1D", "7D", "30D"]:
            rows[period] = rows["isin"].map(lambda isin: nav_changes(history, isin)[period])
        rows = rows.rename(columns={"fund": "Fondo", "invested": "Aportado", "value": "Valor actual",
                                     "profit": "Resultado", "return_pct": "Rentabilidad", "nav": "VL",
                                     "nav_date": "Fecha VL"})
        st.dataframe(rows[["Fondo", "Aportado", "Valor actual", "Resultado", "Rentabilidad", "1D", "7D", "30D", "VL", "Fecha VL"]],
                     hide_index=True, width="stretch",
                     column_config={
                         "Aportado": st.column_config.NumberColumn(format="%.2f €"),
                         "Valor actual": st.column_config.NumberColumn(format="%.2f €"),
                         "Resultado": st.column_config.NumberColumn(format="%.2f €"),
                         "Rentabilidad": st.column_config.NumberColumn(format="%+.2f %%"),
                         "1D": st.column_config.NumberColumn(format="%+.2f %%"),
                         "7D": st.column_config.NumberColumn(format="%+.2f %%"),
                         "30D": st.column_config.NumberColumn(format="%+.2f %%"),
                         "VL": st.column_config.NumberColumn(format="%.4f €"),
                         "Fecha VL": st.column_config.DateColumn(format="DD/MM/YYYY"),
                     })
        st.caption("1D: última observación disponible; 7D y 30D: comparación con la última cotización anterior o igual a la fecha objetivo.")

    with tab2:
        st.subheader("Evolución patrimonial")
        if evolution.empty:
            st.info("Se necesitan cotizaciones históricas para valorar la cartera.")
        else:
            periods = {"Todo": None, "1 mes": 30, "3 meses": 90, "6 meses": 180, "1 año": 365}
            choice = st.segmented_control("Periodo", list(periods), default="Todo") if hasattr(st, "segmented_control") else st.radio("Periodo", list(periods), horizontal=True)
            choice = choice if choice in periods else "Todo"
            window = evolution.copy()
            if periods[choice] is not None:
                window = window[window["date"] >= window["date"].max() - pd.Timedelta(days=periods[choice])]
            left, right = st.columns(2)
            with left:
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=window["date"], y=window["invested"], name="Aportado", mode="lines",
                                         line=dict(color="#7186A8", width=2, dash="dot")))
                fig.add_trace(go.Scatter(x=window["date"], y=window["value"], name="Valor cartera", mode="lines",
                                         line=dict(color=COLORS[0], width=3), fill="tonexty", fillcolor="rgba(107,156,255,.09)"))
                st.plotly_chart(plot_style(fig), width="stretch", config={"displayModeBar": False})
            with right:
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=window["date"], y=window["profit"], name="Resultado acumulado",
                                         mode="lines", line=dict(color=COLORS[1], width=3),
                                         fill="tozeroy", fillcolor="rgba(80,203,169,.10)"))
                fig.add_hline(y=0, line_color="#60718E", line_width=1)
                st.plotly_chart(plot_style(fig), width="stretch", config={"displayModeBar": False})
            st.caption("Se utiliza el último VL conocido de cada fondo. Los días sin cambios de VL pueden mostrar un valor constante.")

    with tab3:
        st.subheader("Resultados por mes")
        if monthly.empty:
            st.info("No hay suficientes datos de evolución para calcular resultados mensuales.")
        else:
            mode = st.radio("Mostrar", ["Euros", "Porcentaje"], horizontal=True)
            monthly["Año"] = monthly["period"].dt.year
            monthly["Mes"] = monthly["period"].dt.month
            field = "profit_delta" if mode == "Euros" else "return_pct"
            pivot = monthly.pivot(index="Mes", columns="Año", values=field).reindex(range(1, 13))
            months = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
            pivot.index = months
            st.dataframe(pivot.style.format(lambda v: euros(v) if mode == "Euros" else pct(v), na_rep="—")
                         .background_gradient(cmap="RdYlGn", axis=None), width="stretch")
            st.caption("Los porcentajes son cambios del beneficio divididos por el patrimonio al cierre anterior; no son TWR/XIRR. En el primer mes se usa el capital aportado.")

    with tab4:
        st.subheader("Asignación por fondo")
        allocated = positions.dropna(subset=["value"]).query("value > 0").copy()
        if allocated.empty:
            st.info("Sin posiciones valoradas para mostrar.")
        else:
            show1, show2 = st.columns([1.25, 1])
            with show1:
                fig = px.pie(allocated, names="fund", values="value", hole=.66, color_discrete_sequence=COLORS)
                fig.update_traces(textinfo="percent", textposition="inside", marker=dict(line=dict(color="#0B1020", width=3)),
                                  hovertemplate="%{label}<br>%{value:,.2f} € · %{percent}<extra></extra>")
                fig.update_layout(showlegend=True, legend=dict(orientation="v", y=.5, x=1),
                                  margin=dict(t=10, b=10, l=5, r=5))
                st.plotly_chart(plot_style(fig, 440), width="stretch", config={"displayModeBar": False})
            with show2:
                allocated["Peso"] = allocated["value"] / allocated["value"].sum() * 100
                allocated = allocated.sort_values("value", ascending=False)
                st.dataframe(allocated[["fund", "Peso", "value"]].rename(columns={"fund": "Fondo", "value": "Valor"}),
                             hide_index=True, width="stretch",
                             column_config={"Peso": st.column_config.ProgressColumn("Peso", min_value=0,max_value=100, format="%.1f %%"),
                                            "Valor": st.column_config.NumberColumn(format="%.2f €")})
            if not complete:
                st.warning("Distribución parcial: faltan VL de algunas posiciones.")

    with tab5:
        st.subheader("Historial de aportaciones")
        options = ["Todos"] + positions["fund"].dropna().sort_values().unique().tolist()
        selection = st.selectbox("Fondo", options)
        detailed = transactions.copy()
        detailed["fund"] = detailed["isin"].map(catalog.set_index("isin")["fondo"]).fillna(detailed["isin"])
        if selection != "Todos":
            detailed = detailed[detailed["fund"] == selection]
            ids = detailed["isin"].unique()
            nav = history[history["isin"].isin(ids)].sort_values("date")
            if not nav.empty:
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=nav["date"], y=nav["vl"], name="VL", line=dict(color=COLORS[0], width=3)))
                fig.add_trace(go.Scatter(x=detailed["date"], y=detailed["price"], name="Precio de compra", mode="markers",
                                         marker=dict(color=COLORS[1], size=11, line=dict(color="#E9F0FC", width=1.2)),
                                         customdata=np.stack([detailed["amount"], detailed["units"]], axis=-1),
                                         hovertemplate="%{x|%d/%m/%Y}<br>VL compra: %{y:.4f} €<br>Aportación: %{customdata[0]:.2f} €<br>Participaciones: %{customdata[1]:.5f}<extra></extra>"))
                st.plotly_chart(plot_style(fig, 410), width="stretch", config={"displayModeBar": False})
        if detailed.empty:
            st.info("No hay operaciones para el filtro seleccionado.")
        else:
            table = detailed.sort_values("date", ascending=False)[["date", "fund", "amount", "price", "units", "isin"]]
            table = table.rename(columns={"date": "Fecha", "fund": "Fondo", "amount": "Importe",
                                          "price": "VL compra", "units": "Participaciones", "isin": "ISIN"})
            st.dataframe(table, hide_index=True, width="stretch",
                         column_config={"Fecha": st.column_config.DateColumn(format="DD/MM/YYYY"),
                                        "Importe": st.column_config.NumberColumn(format="%.2f €"),
                                        "VL compra": st.column_config.NumberColumn(format="%.4f €"),
                                        "Participaciones": st.column_config.NumberColumn(format="%.6f")})
            st.download_button("Exportar operaciones CSV", data=table.to_csv(index=False, sep=";").encode("utf-8-sig"),
                               file_name=f"aportaciones_{user.lower()}.csv", mime="text/csv")


def main():
    try:
        catalog = sanitize_catalog(read_sheet("Fondos"))
        user = sidebar(catalog)
        transactions = sanitize_transactions(read_sheet(SHEETS[user]), catalog)
        history = sanitize_history(read_sheet("HistoricoVL"), catalog)
        dashboard(user, catalog, transactions, history)
    except (ValueError, KeyError, gspread.exceptions.GSpreadException, RuntimeError) as exc:
        st.error(f"No es posible cargar el panel: {exc}")
        st.info("Comprueba las credenciales y las columnas de las hojas de Google Sheets.")
    except Exception as exc:
        st.error("Error inesperado al consultar la cartera.")
        st.exception(exc)


if __name__ == "__main__":
    main()
