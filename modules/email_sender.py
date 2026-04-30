import streamlit as st
import pandas as pd
from urllib.parse import quote
from io import BytesIO
import matplotlib.pyplot as plt

def _chart_png(df, tecnico="Tutti"):
    data = df.copy()
    if tecnico != "Tutti":
        data = data[data["Tecnico"] == tecnico]
    counts = data["Tipologia"].value_counts()
    fig, ax = plt.subplots(figsize=(10,5))
    counts.plot(kind="bar", ax=ax)
    ax.set_title("Attività per tipologia" + (f" - {tecnico}" if tecnico != "Tutti" else ""))
    ax.set_xlabel("Tipologia")
    ax.set_ylabel("N. attività")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    bio = BytesIO()
    fig.savefig(bio, format="png", dpi=160)
    plt.close(fig)
    bio.seek(0)
    return bio.getvalue()

def show_email(df):
    st.header("📧 Email / bozza Outlook")
    st.info("Su Cloud si apre la bozza tramite mailto: Outlook si apre se sul PC dell'utente è configurato come client email predefinito. Gli allegati vanno scaricati e inseriti manualmente.")
    if df.empty:
        st.warning("Nessun dato disponibile.")
        return
    tecnico = st.selectbox("Report da inviare", ["Tutti"] + sorted(df["Tecnico"].dropna().unique()))
    destinatario = st.text_input("Destinatario", "")
    oggetto = st.text_input("Oggetto", "Report verifiche tecnici")
    data = df.copy()
    if tecnico != "Tutti":
        data = data[data["Tecnico"] == tecnico]
    corpo_default = (
        "Buongiorno,\n\n"
        f"si trasmette riepilogo verifiche tecnici.\n\n"
        f"Tecnico/report: {tecnico}\n"
        f"Attività registrate: {len(data)}\n"
        f"Giorni lavorati: {data['Data'].nunique() if 'Data' in data.columns else 0}\n\n"
        "Cordiali saluti"
    )
    corpo = st.text_area("Corpo email", corpo_default, height=220)
    mailto = f"mailto:{quote(destinatario)}?subject={quote(oggetto)}&body={quote(corpo)}"
    st.markdown(f"<a href='{mailto}' target='_blank'><button style='background:#0f5f8f;color:white;padding:10px 18px;border:0;border-radius:8px;font-size:16px'>📧 Apri bozza email Outlook</button></a>", unsafe_allow_html=True)
    st.divider()
    st.download_button("⬇️ Scarica grafico PNG da allegare", data=_chart_png(df, tecnico), file_name="grafico_verifiche.png", mime="image/png")
