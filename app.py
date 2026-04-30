import streamlit as st
import pandas as pd
from modules.data_manager import (
    load_data, save_full_data, append_record, load_config, save_config,
    import_recap_excel, ensure_files
)
from modules.dashboard import show_dashboard
from modules.tecnico import show_tecnico
from modules.calendario import show_calendario
from modules.export import show_export
from modules.email_sender import show_email

st.set_page_config(page_title="Verifiche Tecnici", page_icon="🏥", layout="wide")
ensure_files()

st.markdown("""
<style>
.main-header{background:linear-gradient(90deg,#0f5f8f,#1f8abd);padding:18px 22px;border-radius:16px;color:white;margin-bottom:18px}
.main-header h1{margin:0;font-size:32px}.main-header p{margin:6px 0 0 0;font-size:15px;opacity:.95}
.metric-card{background:#f7f9fc;border:1px solid #e6eaf0;border-radius:14px;padding:12px}
</style>
<div class='main-header'><h1>🏥 Gestione Verifiche Tecnici</h1><p>Dashboard PRO per controlli e manutenzioni su apparecchiature medicali</p></div>
""", unsafe_allow_html=True)

config = load_config()
df = load_data()

menu = st.sidebar.radio("Menu", [
    "➕ Inserimento attività", "📊 Dashboard generale", "👤 Schede tecnici",
    "📅 Calendario mensile", "⚙️ Configurazioni", "📤 Export", "📧 Email"
])

if menu == "➕ Inserimento attività":
    st.header("➕ Inserimento attività giornaliera")
    with st.form("form_inserimento", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        tecnico = c1.selectbox("Tecnico", config.get("tecnici", []))
        presidio = c2.selectbox("Presidio", config.get("presidi", ["sconosciuto"]))
        data = c3.date_input("Data")

        c4, c5 = st.columns(2)
        tipologia = c4.selectbox("Tipologia verifica", config.get("tipologie", []) + ["FUNZIONALE", "Altro"])
        gruppo = c5.selectbox("Gruppo funzionale", list(config.get("gruppi", {}).keys()))

        elenco_attivita = config.get("gruppi", {}).get(gruppo, [])
        attivita = st.multiselect("Attività svolte", elenco_attivita)
        altra_attivita = st.text_input("Altra attività / descrizione libera")
        note = st.text_area("Note")
        ore = st.number_input("Ore lavorate (opzionale)", min_value=0.0, max_value=24.0, step=0.5, value=0.0)
        salva = st.form_submit_button("💾 Salva attività")

    if salva:
        attivita_finale = "; ".join(attivita)
        if altra_attivita.strip():
            attivita_finale = (attivita_finale + "; " if attivita_finale else "") + altra_attivita.strip()
        if not attivita_finale:
            st.error("Inserisci almeno un'attività o una descrizione libera.")
        else:
            df = append_record(df, {
                "Data": str(data), "Tecnico": tecnico, "Presidio": presidio,
                "Tipologia": tipologia, "Gruppo": gruppo, "Attività": attivita_finale,
                "Note": note, "Ore": ore if ore else ""
            })
            st.success("Attività salvata correttamente.")

    st.subheader("Ultime attività inserite")
    st.dataframe(load_data().sort_values("Data", ascending=False).head(20), use_container_width=True)

elif menu == "📊 Dashboard generale":
    show_dashboard(df)

elif menu == "👤 Schede tecnici":
    show_tecnico(df)

elif menu == "📅 Calendario mensile":
    show_calendario(df)

elif menu == "⚙️ Configurazioni":
    st.header("⚙️ Configurazioni")
    tab1, tab2, tab3, tab4 = st.tabs(["Tecnici", "Presidi", "Tipologie", "Import Excel"])

    with tab1:
        st.write("Tecnici attuali")
        st.dataframe(pd.DataFrame({"Tecnico": config.get("tecnici", [])}), use_container_width=True)
        nuovo = st.text_input("Aggiungi tecnico")
        if st.button("Aggiungi tecnico") and nuovo.strip():
            if nuovo.strip() not in config["tecnici"]:
                config["tecnici"].append(nuovo.strip())
                config["tecnici"] = sorted(config["tecnici"])
                save_config(config)
                st.rerun()

    with tab2:
        st.dataframe(pd.DataFrame({"Presidio": config.get("presidi", [])}), use_container_width=True)
        nuovo = st.text_input("Aggiungi presidio")
        if st.button("Aggiungi presidio") and nuovo.strip():
            if nuovo.strip() not in config["presidi"]:
                config["presidi"].append(nuovo.strip())
                config["presidi"] = sorted(config["presidi"])
                save_config(config)
                st.rerun()

    with tab3:
        st.write("Tipologie generali")
        st.dataframe(pd.DataFrame({"Tipologia": config.get("tipologie", [])}), use_container_width=True)
        nuova_tip = st.text_input("Aggiungi tipologia")
        if st.button("Aggiungi tipologia") and nuova_tip.strip():
            if nuova_tip.strip() not in config["tipologie"]:
                config["tipologie"].append(nuova_tip.strip())
                config["tipologie"] = sorted(config["tipologie"])
                save_config(config)
                st.rerun()

        st.divider()
        gruppo_sel = st.selectbox("Seleziona gruppo funzionale", list(config.get("gruppi", {}).keys()))
        st.dataframe(pd.DataFrame({"Attività": config["gruppi"].get(gruppo_sel, [])}), use_container_width=True)
        nuova_att = st.text_input("Aggiungi attività al gruppo")
        if st.button("Aggiungi attività") and nuova_att.strip():
            if nuova_att.strip() not in config["gruppi"][gruppo_sel]:
                config["gruppi"][gruppo_sel].append(nuova_att.strip())
                config["gruppi"][gruppo_sel] = sorted(config["gruppi"][gruppo_sel])
                save_config(config)
                st.rerun()

    with tab4:
        st.info("Carica il file Excel originario con colonne TIPOLOGIA VERIFICHE, TECNICO, PRESIDIO, MESE, ANNO, GIORNO 1-31. Verrà convertito in formato database.")
        file = st.file_uploader("Carica Recap verifiche tecnici.xlsx", type=["xlsx"])
        sostituisci = st.checkbox("Sostituisci i dati attuali", value=False)
        if st.button("Importa Excel") and file is not None:
            new_df, new_config = import_recap_excel(file, config)
            final = new_df if sostituisci else pd.concat([df, new_df], ignore_index=True)
            save_full_data(final)
            save_config(new_config)
            st.success(f"Import completato: {len(new_df)} righe convertite.")
            st.rerun()

elif menu == "📤 Export":
    show_export(df)

elif menu == "📧 Email":
    show_email(df)
