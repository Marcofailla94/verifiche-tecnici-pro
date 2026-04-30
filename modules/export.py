import streamlit as st
import pandas as pd
from io import BytesIO

def _to_excel_bytes(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Dati")
        if not df.empty:
            riepilogo = df.groupby(["Tecnico", "Tipologia"]).size().reset_index(name="N. attività")
            riepilogo.to_excel(writer, index=False, sheet_name="Riepilogo")
    output.seek(0)
    return output.getvalue()

def show_export(df):
    st.header("📤 Export Excel")
    if df.empty:
        st.warning("Nessun dato disponibile.")
        return
    df = df.copy()
    df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
    c1, c2, c3 = st.columns(3)
    tecnico = c1.selectbox("Tecnico", ["Tutti"] + sorted(df["Tecnico"].dropna().unique()))
    presidio = c2.selectbox("Presidio", ["Tutti"] + sorted(df["Presidio"].dropna().unique()))
    tipologia = c3.selectbox("Tipologia", ["Tutti"] + sorted(df["Tipologia"].dropna().unique()))
    dff = df.copy()
    if tecnico != "Tutti": dff = dff[dff["Tecnico"] == tecnico]
    if presidio != "Tutti": dff = dff[dff["Presidio"] == presidio]
    if tipologia != "Tutti": dff = dff[dff["Tipologia"] == tipologia]
    st.dataframe(dff, use_container_width=True)
    st.download_button(
        "⬇️ Scarica Excel filtrato",
        data=_to_excel_bytes(dff),
        file_name="report_verifiche_tecnici.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
