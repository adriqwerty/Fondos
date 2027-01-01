import datetime as dt
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

import fundly
import gspread
import pandas as pd
import requests
from bs4 import BeautifulSoup
from google.oauth2.service_account import Credentials

# =========================
# CONFIG
# =========================
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
SPREADSHEET_ID = "1QA6bpWTw_uILBwO3-z7GXfA3QOGor_EoX4m-ljdsTe4"
HEADERS = {"User-Agent": "Mozilla/5.0"}
DIAS_FONDO_NUEVO = 30   # historia que se carga si un ISIN aún no tiene datos
DIAS_SOLAPE = 10        # se revisan estos días antes del último dato, para tapar huecos
HOJAS_APORTACIONES = ["Aportaciones_A", "Aportaciones_B", "Aportaciones_C"]

# =========================
# AUTH GOOGLE SHEETS
# =========================
def get_service_account_info():
    if "GOOGLE_CREDS" in os.environ:
        return json.loads(os.environ["GOOGLE_CREDS"])
    try:
        import streamlit as st
        return st.secrets["gcp_service_account"]
    except Exception:
        raise RuntimeError("No credentials found (Streamlit secrets or GOOGLE_CREDS env var)")

def connect_gsheets():
    if os.path.exists("credentials.json"):
        creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    else:
        creds = Credentials.from_service_account_info(get_service_account_info(), scopes=SCOPES)
    return gspread.authorize(creds)

# =========================
# LAZY INIT SHEETS
# =========================
client = None
sh = None
ws_fondos = None
ws_hist = None

def init_sheets():
    global client, sh, ws_fondos, ws_hist
    if ws_hist is not None:
        return
    client = connect_gsheets()
    sh = client.open_by_key(SPREADSHEET_ID)
    ws_fondos = sh.worksheet("Fondos")
    ws_hist = sh.worksheet("HistoricoVL")

# =========================
# CLEANERS
# =========================
def clean_vl(x):
    try:
        return float(str(x).strip().replace(",", ""))
    except ValueError:
        return None

def clean_date(x):
    match = re.search(r'([A-Za-z]{3,9}\s\d{1,2},\s\d{4})', str(x))
    return match.group(1) if match else x

def normalizar_fecha(x):
    """Devuelve YYYY-MM-DD aunque la hoja muestre la fecha como DD/MM/YYYY."""
    texto = str(x).strip()
    iso = re.match(r"\d{4}-\d{2}-\d{2}", texto)
    if iso:
        return iso.group(0)
    fecha = pd.to_datetime(texto, dayfirst=True, errors="coerce")
    return texto if pd.isna(fecha) else fecha.strftime("%Y-%m-%d")

# =========================
# FUENTES DE DATOS
# =========================
def fetch_fundly(isin, inicio):
    datos = fundly.history(isin, start=inicio, currency="EUR").to_pandas()
    serie = datos.squeeze("columns") if isinstance(datos, pd.DataFrame) else datos
    serie = serie.dropna()
    return pd.DataFrame({"date": pd.to_datetime(serie.index), "vl": serie.values})

def fetch_boursorama_lu1295551144():
    """Respaldo específico para LU1295551144."""
    url = "https://www.boursorama.com/bourse/opcvm/cours/historique/0P00016RPN"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    table = BeautifulSoup(r.text, "lxml").find("table")
    if not table:
        return None
    data = []
    for fila in table.find_all("tr")[1:]:
        cols = fila.find_all("td")
        if len(cols) >= 2:
            data.append({"date": cols[0].get_text(strip=True), "vl": cols[1].get_text(strip=True)})
    if not data:
        return None
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    vl = df["vl"].str.replace(r"\s", "", regex=True).str.replace(",", ".")
    df["vl"] = pd.to_numeric(vl, errors="coerce")
    return df

def fetch_ft(isin):
    """Respaldo: Financial Times."""
    url = f"https://markets.ft.com/data/funds/tearsheet/historical?s={isin}:EUR"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    table = BeautifulSoup(r.text, "lxml").find("table")
    if not table:
        return None
    data = []
    for fila in table.find_all("tr")[1:]:
        cols = fila.find_all("td")
        if len(cols) >= 5:
            data.append({"date": cols[0].get_text(strip=True), "vl": cols[4].get_text(strip=True)})
    if not data:
        return None
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"].apply(clean_date), errors="coerce")
    df["vl"] = df["vl"].apply(clean_vl)
    return df

def procesar_un_isin(row, existing_keys):
    """Prueba fundly y, si falla o no trae datos, la fuente de respaldo."""
    isin = str(row["isin"]).strip()
    if not isin:
        return None

    fechas = [k.split("_")[0] for k in existing_keys if k.endswith("_" + isin)]
    ultima = pd.to_datetime(max(fechas, default=None), errors="coerce")
    if pd.isna(ultima):
        inicio = dt.date.today() - dt.timedelta(days=DIAS_FONDO_NUEVO)
    else:
        inicio = ultima.date() - dt.timedelta(days=DIAS_SOLAPE)

    compra = pd.to_datetime(row.get("compra"), errors="coerce")
    if not pd.isna(compra):
        # Si el histórico no llega hasta la compra, se descarga desde ella
        primera = pd.to_datetime(min(fechas, default=None), errors="coerce")
        if pd.isna(primera) or primera > compra + pd.Timedelta(days=7):
            inicio = compra.date()

    respaldo = (fetch_boursorama_lu1295551144 if isin == "LU1295551144"
                else lambda: fetch_ft(isin))
    df = None
    for nombre, fuente in (("fundly", lambda: fetch_fundly(isin, inicio.isoformat())),
                           ("respaldo", respaldo)):
        try:
            df = fuente()
        except Exception as e:
            print(f"⚠ {isin} ({nombre}): {e}")
            continue
        if df is not None:
            df = df.dropna(subset=["date", "vl"])
            if not df.empty:
                print(f"• {isin}: {nombre}, último dato {df['date'].max():%d/%m/%Y}")
                break
    if df is None or df.empty:
        print(f"❌ {isin}: sin datos en ninguna fuente")
        return None

    df = df[df["date"] >= pd.Timestamp(inicio)].sort_values("date")
    if df.empty:
        return None
    if not pd.isna(compra) and inicio == compra.date() and df["date"].iloc[0] > compra + pd.Timedelta(days=7):
        print(f"⚠ {isin}: los datos solo llegan hasta el {df['date'].iloc[0]:%d/%m/%Y}, no hasta la compra")
    df = df.assign(isin=isin, date_str=df["date"].dt.strftime("%Y-%m-%d"),
                   vl=df["vl"].astype(float).round(6))
    df = df.drop_duplicates("date_str")
    df = df[~(df["date_str"] + "_" + isin).isin(existing_keys)]
    return None if df.empty else df[["date_str", "isin", "vl"]].values.tolist()

# =========================
# GOOGLE SHEETS HELPERS
# =========================
def load_fondos():
    init_sheets()
    return pd.DataFrame(ws_fondos.get_all_records())

def load_primeras_compras():
    """Fecha de la primera compra de cada ISIN, mirando todas las carteras."""
    init_sheets()
    primeras = {}
    for hoja in HOJAS_APORTACIONES:
        for f in sh.worksheet(hoja).get_all_records():
            isin = str(f.get("isin", "")).strip()
            fecha = pd.to_datetime(normalizar_fecha(f.get("date", "")),
                                   format="%Y-%m-%d", errors="coerce")
            if isin and not pd.isna(fecha):
                primeras[isin] = min(fecha, primeras.get(isin, fecha))
    return primeras

def load_existing_keys():
    # Si la lectura falla, el script se detiene: seguir duplicaría el histórico
    init_sheets()
    return {f"{normalizar_fecha(f['date'])}_{str(f['isin']).strip()}"
            for f in ws_hist.get_all_records()}

# =========================
# MAIN
# =========================
def actualizar_valores():
    print("📥 Cargando datos iniciales de Google Sheets...")
    fondos = load_fondos()
    fondos["isin"] = fondos["isin"].astype(str).str.strip()
    fondos = fondos.drop_duplicates("isin")
    compras = load_primeras_compras()
    fondos["compra"] = fondos["isin"].map(compras)
    for isin in sorted(set(compras) - set(fondos["isin"])):
        print(f"⚠ {isin}: tiene compras pero no está en la hoja Fondos")
    for isin, fecha in compras.items():
        print(f"🛒 {isin}: primera compra el {fecha:%d/%m/%Y}")
    existing_keys = load_existing_keys()
    print(f"📊 Fondos: {len(fondos)} | 🔑 Registros en histórico: {len(existing_keys)}")

    filas = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        for res in executor.map(lambda r: procesar_un_isin(r, existing_keys),
                                fondos.to_dict("records")):
            if res:
                filas.extend(res)

    if filas:
        print(f"📤 Subiendo {len(filas)} filas nuevas...")
        ws_hist.append_rows(filas, value_input_option="RAW")
        print("✔ Datos subidos con éxito.")
    else:
        print("✔ Sin nuevos datos que añadir hoy.")
    print("\n✅ PROCESO COMPLETADO")

if __name__ == "__main__":
    actualizar_valores()