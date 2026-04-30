import streamlit as st
import pandas as pd
import calendar

def show_calendario(df):
    st.header("📅 Calendario mensile")
    if df.empty:
        st.warning("Nessun dato disponibile.")
        return
    df = df.copy()
    df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
    df = df.dropna(subset=["Data"])
    if df.empty:
        st.warning("Nessuna data valida presente.")
        return
    c1, c2, c3 = st.columns(3)
    tecnico = c1.selectbox("Tecnico", ["Tutti"] + sorted(df["Tecnico"].dropna().unique()))
    anno = c2.selectbox("Anno", sorted(df["Data"].dt.year.unique(), reverse=True))
    mese = c3.selectbox("Mese", list(range(1,13)), format_func=lambda m: calendar.month_name[m].capitalize())

    dff = df[(df["Data"].dt.year == anno) & (df["Data"].dt.month == mese)].copy()
    if tecnico != "Tutti":
        dff = dff[dff["Tecnico"] == tecnico]
    days = calendar.monthrange(int(anno), int(mese))[1]
    rows = []
    for day in range(1, days + 1):
        cur = dff[dff["Data"].dt.day == day]
        rows.append({
            "Giorno": day,
            "Tecnici": ", ".join(sorted(cur["Tecnico"].dropna().unique())),
            "Presidi": ", ".join(sorted(cur["Presidio"].dropna().unique())),
            "Attività": " | ".join(cur["Attività"].dropna().astype(str).unique()),
            "N. attività": len(cur)
        })
    cal = pd.DataFrame(rows)
    st.dataframe(cal, use_container_width=True, hide_index=True)
