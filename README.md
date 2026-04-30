# Gestione Verifiche Tecnici - Streamlit PRO

Applicazione Streamlit per registrare, consultare e analizzare le attività dei tecnici che svolgono controlli/manutenzioni su apparecchiature medicali in ospedale.

## Funzioni

- Inserimento attività giornaliera
- Tecnici, presidi, tipologie e attività modificabili da interfaccia
- Gruppi Funzionale 1, 2, 3, 4
- Scheda singolo tecnico
- Giorni lavorati per mese, anno e settimana
- Calendario mensile giorno per giorno
- Dashboard generale con grafici
- Export Excel filtrato
- Bozza email Outlook tramite `mailto:` compatibile con Streamlit Cloud
- Import del file Excel originario con colonne GIORNO 1-31

## Avvio locale

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Pubblicazione su GitHub + Streamlit Cloud

1. Crea un repository GitHub, ad esempio `verifiche_tecnici_pro`.
2. Carica tutti i file e le cartelle di questo progetto.
3. Vai su Streamlit Cloud.
4. Crea una nuova app collegando il repository.
5. Imposta come main file: `app.py`.
6. Deploy.

## Nota importante sui dati

Questa versione salva i dati nel file `database/dati.xlsx`.
Va benissimo per uso locale e demo su Cloud. Per uso multiutente stabile in Cloud, conviene passare a Supabase.

## Email Outlook

Su Cloud non si usa `win32com`. Il pulsante email crea un link `mailto:`: apre Outlook se sul computer dell'utente Outlook è il programma email predefinito.
Gli allegati non possono essere inseriti automaticamente dal browser: il programma fa scaricare Excel/grafico e l'utente li allega alla bozza.
