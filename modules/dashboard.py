import streamlit as st
import pandas as pd
import plotly.express as px

def _prepare(df):
    df = df.copy()
    df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
    df = df.dropna(subset=["Data"])
    if not df.empty:
        df["Mese"] = df["Data"].dt.to_period("M").astype(str)
        df["Settimana"] = df["Data"].dt.isocalendar().week.astype(int)
        df["Anno"] = df["Data"].dt.year
    return df

def show_dashboard(df):
    st.header("📊 Dashboard generale")
    df = _prepare(df)
    if df.empty:
        st.warning("Nessun dato disponibile.")
        return
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Attività registrate", len(df))
    c2.metric("Tecnici", df["Tecnico"].nunique())
    c3.metric("Presidi", df["Presidio"].nunique())
    c4.metric("Giorni lavorati totali", df[["Tecnico", "Data"]].drop_duplicates().shape[0])

    st.divider()
    f1, f2, f3 = st.columns(3)
    tecnico = f1.multiselect("Filtra tecnici", sorted(df["Tecnico"].dropna().unique()))
    presidio = f2.multiselect("Filtra presidi", sorted(df["Presidio"].dropna().unique()))
    anni = f3.multiselect("Filtra anni", sorted(df["Anno"].dropna().unique()))
    dff = df.copy()
    if tecnico: dff = dff[dff["Tecnico"].isin(tecnico)]
    if presidio: dff = dff[dff["Presidio"].isin(presidio)]
    if anni: dff = dff[dff["Anno"].isin(anni)]

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(dff["Tecnico"].value_counts().reset_index(), x="Tecnico", y="count", title="Attività per tecnico", labels={"count":"N. attività"})
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.pie(dff, names="Tipologia", title="Distribuzione tipologie")
        st.plotly_chart(fig, use_container_width=True)

    trend = dff.groupby("Mese").size().reset_index(name="Attività")
    fig = px.line(trend, x="Mese", y="Attività", markers=True, title="Trend mensile attività")
    st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.bar(dff["Presidio"].value_counts().reset_index(), x="Presidio", y="count", title="Attività per presidio", labels={"count":"N. attività"})
        st.plotly_chart(fig, use_container_width=True)
    with c4:
        giorni = dff[["Tecnico", "Data"]].drop_duplicates().groupby("Tecnico").size().reset_index(name="Giorni lavorati")
        fig = px.bar(giorni, x="Tecnico", y="Giorni lavorati", title="Giorni lavorati per tecnico")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Dettaglio dati")
    st.dataframe(dff.sort_values("Data", ascending=False), use_container_width=True)
