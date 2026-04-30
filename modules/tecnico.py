import streamlit as st
import pandas as pd
import plotly.express as px

def show_tecnico(df):
    st.header("👤 Schede tecnici")
    if df.empty or "Tecnico" not in df.columns:
        st.warning("Nessun dato disponibile.")
        return
    df = df.copy()
    df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
    df = df.dropna(subset=["Data"])
    if df.empty:
        st.warning("Nessuna data valida presente.")
        return
    tecnico = st.selectbox("Seleziona tecnico", sorted(df["Tecnico"].dropna().unique()))
    dft = df[df["Tecnico"] == tecnico].copy()
    dft["Anno"] = dft["Data"].dt.year
    dft["Mese"] = dft["Data"].dt.to_period("M").astype(str)
    dft["Settimana"] = dft["Data"].dt.isocalendar().week.astype(int)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Attività totali", len(dft))
    c2.metric("Giorni lavorati", dft["Data"].nunique())
    c3.metric("Settimane lavorate", dft["Settimana"].nunique())
    c4.metric("Presidi", dft["Presidio"].nunique())

    tab1, tab2, tab3 = st.tabs(["Riepilogo", "Grafici", "Storico"])
    with tab1:
        st.subheader("Giorni lavorati per mese")
        mese = dft[["Mese", "Data"]].drop_duplicates().groupby("Mese").size().reset_index(name="Giorni lavorati")
        st.dataframe(mese, use_container_width=True)
        st.subheader("Giorni lavorati per settimana")
        sett = dft[["Anno", "Settimana", "Data"]].drop_duplicates().groupby(["Anno", "Settimana"]).size().reset_index(name="Giorni lavorati")
        st.dataframe(sett, use_container_width=True)

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(dft["Tipologia"].value_counts().reset_index(), x="Tipologia", y="count", title=f"Tipologie svolte - {tecnico}", labels={"count":"N. attività"})
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig = px.pie(dft, names="Presidio", title=f"Presidi - {tecnico}")
            st.plotly_chart(fig, use_container_width=True)
        trend = dft.groupby("Mese").size().reset_index(name="Attività")
        fig = px.line(trend, x="Mese", y="Attività", markers=True, title=f"Trend mensile - {tecnico}")
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.dataframe(dft.sort_values("Data", ascending=False), use_container_width=True)
