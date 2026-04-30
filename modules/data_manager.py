import os, json, re
from datetime import datetime
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "database")
DATA_FILE = os.path.join(DB_DIR, "dati.xlsx")
CONFIG_FILE = os.path.join(DB_DIR, "config.json")
COLUMNS = ["ID", "Data", "Tecnico", "Presidio", "Tipologia", "Gruppo", "Attività", "Note", "Ore"]

DEFAULT_CONFIG = {
    "tecnici": ["Tecnico 1"],
    "presidi": ["sconosciuto"],
    "tipologie": ["PREVENTIVA", "VSE", "VSE SISTEMI", "NON REPERIBILE/NON FORMULATO"],
    "gruppi": {"Funzionale 1": [], "Funzionale 2": [], "Funzionale 3": [], "Funzionale 4": []}
}

def ensure_files():
    os.makedirs(DB_DIR, exist_ok=True)
    if not os.path.exists(DATA_FILE):
        pd.DataFrame(columns=COLUMNS).to_excel(DATA_FILE, index=False)
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CONFIG, f, ensure_ascii=False, indent=2)

def load_data():
    ensure_files()
    try:
        df = pd.read_excel(DATA_FILE)
    except Exception:
        df = pd.DataFrame(columns=COLUMNS)
    for c in COLUMNS:
        if c not in df.columns:
            df[c] = ""
    df = df[COLUMNS]
    if not df.empty:
        df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
    return df

def save_full_data(df):
    ensure_files()
    out = df.copy()
    for c in COLUMNS:
        if c not in out.columns:
            out[c] = ""
    out = out[COLUMNS]
    out.to_excel(DATA_FILE, index=False)

def append_record(df, record):
    ensure_files()
    record = record.copy()
    record["ID"] = datetime.now().strftime("%Y%m%d%H%M%S")
    for c in COLUMNS:
        record.setdefault(c, "")
    new = pd.DataFrame([record])[COLUMNS]
    final = pd.concat([df, new], ignore_index=True)
    save_full_data(final)
    return final

def load_config():
    ensure_files()
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        config = json.load(f)
    for k, v in DEFAULT_CONFIG.items():
        config.setdefault(k, v)
    for g in ["Funzionale 1", "Funzionale 2", "Funzionale 3", "Funzionale 4"]:
        config["gruppi"].setdefault(g, [])
    return config

def save_config(config):
    ensure_files()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

MONTH_MAP = {
    "GENNAIO":1,"FEBBRAIO":2,"MARZO":3,"APRILE":4,"MAGGIO":5,"GIUGNO":6,
    "LUGLIO":7,"AGOSTO":8,"SETTEMBRE":9,"OTTOBRE":10,"NOVEMBRE":11,"DICEMBRE":12
}

def _safe_list(series):
    return sorted({str(x).strip() for x in series.dropna().unique() if str(x).strip() and str(x).strip().lower() != "nan"})

def import_recap_excel(file, config=None):
    if config is None:
        config = load_config()
    raw = pd.read_excel(file)
    required = ["TIPOLOGIA VERIFICHE", "TECNICO", "PRESIDIO", "MESE", "ANNO"]
    missing = [c for c in required if c not in raw.columns]
    if missing:
        raise ValueError(f"Colonne mancanti: {missing}")

    tecnici = _safe_list(raw["TECNICO"])
    presidi = _safe_list(raw["PRESIDIO"]) or ["sconosciuto"]
    tipologie = _safe_list(raw["TIPOLOGIA VERIFICHE"])
    funz = [x for x in tipologie if x.upper().startswith("FUNZIONALE")]
    altre_tip = [x for x in tipologie if not x.upper().startswith("FUNZIONALE")]

    config["tecnici"] = sorted(set(config.get("tecnici", [])) | set(tecnici))
    config["presidi"] = sorted(set(config.get("presidi", [])) | set(presidi))
    config["tipologie"] = sorted(set(config.get("tipologie", [])) | set(altre_tip))
    config.setdefault("gruppi", {})
    for i, s in enumerate(funz[:4], start=1):
        body = s.split(":", 1)[1] if ":" in s else s
        acts = [a.strip().title() for a in body.split(",") if a.strip()]
        key = f"Funzionale {i}"
        config["gruppi"][key] = sorted(set(config["gruppi"].get(key, [])) | set(acts))
    for i in range(1, 5):
        config["gruppi"].setdefault(f"Funzionale {i}", [])

    day_cols = [c for c in raw.columns if str(c).strip().upper().startswith("GIORNO")]
    rows = []
    for _, r in raw.iterrows():
        tecnico = r.get("TECNICO")
        tip = r.get("TIPOLOGIA VERIFICHE")
        mese = r.get("MESE")
        anno = r.get("ANNO")
        presidio = r.get("PRESIDIO") if pd.notna(r.get("PRESIDIO")) else "sconosciuto"
        if pd.isna(tecnico) or pd.isna(tip) or pd.isna(mese) or pd.isna(anno):
            continue
        try:
            year = int(float(anno))
            month = MONTH_MAP.get(str(mese).strip().upper())
            if not month:
                continue
        except Exception:
            continue
        tip_str = str(tip).strip()
        if tip_str.upper().startswith("FUNZIONALE"):
            idx = funz.index(tip_str) + 1 if tip_str in funz else 1
            gruppo = f"Funzionale {idx}"
            tipologia = "FUNZIONALE"
            attivita = "; ".join(config["gruppi"].get(gruppo, []))
        else:
            gruppo = "Altro"
            tipologia = tip_str
            attivita = tip_str
        for c in day_cols:
            val = r.get(c)
            if pd.notna(val) and str(val).strip():
                m = re.search(r"(\d+)", str(c))
                if not m:
                    continue
                try:
                    day = int(m.group(1))
                    data = pd.Timestamp(year=year, month=month, day=day)
                except Exception:
                    continue
                rows.append({
                    "ID": datetime.now().strftime("%Y%m%d%H%M%S%f"),
                    "Data": data, "Tecnico": str(tecnico).strip(), "Presidio": str(presidio).strip(),
                    "Tipologia": tipologia, "Gruppo": gruppo, "Attività": attivita,
                    "Note": f"Importato da Excel: valore giorno = {val}", "Ore": ""
                })
    return pd.DataFrame(rows, columns=COLUMNS), config
