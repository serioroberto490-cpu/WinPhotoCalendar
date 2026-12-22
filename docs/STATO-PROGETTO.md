# Ripresa del lavoro — 22 dicembre 2026

WinPhotoCalendar v0.3.2, Python 3.12.2 e PySide6 Essentials 6.8.3. Handoff documentale v0.2 conservato. Iniziare dal [README](../README.md) della radice.

v0.3.2: rinominati app, portable, collegamenti e setup. Conservati `DATA_FOLDER` e `AppId` per compatibilità. Sette test superati. Verificati su Windows 11 aggiornamento 0.3.1 → 0.3.2, sostituzione dei collegamenti, avvio, conservazione delle preferenze e disinstallazione. Installazione di prova rimossa. Archivio locale `dist/releases/v0.3.2/` verificato (SHA-256 e manifest); nessuna firma o pubblicazione. [Note](releases/v0.3.2.md).

La modalità in primo piano ora include il pannello aperto. Sette test superati. Portable e setup v0.3.1 compilati e verificati su Windows 11. [Esiti e limiti](releases/v0.3.1.md). Archivio locale `dist/releases/v0.3.1/`, checksum verificato, nessun commit associato. Installazione di prova rimossa.

Al passaggio di consegne la radice non è un repository Git. Dopo la rinomina prevista dall'utente, tenere insieme sorgenti, test, `requirements.txt`, `installer/`, guide, istruzioni e tavole referenziate. Escludere `.venv/`, `build/`, `dist/`, cache e dati utente. Conservare localmente lo ZIP storico. Nessun clone verificato, push o pubblicazione. Prima del push seguire `AGENTS.md`.

v0.3.0: `rotation.py` indicizza le cartelle e gestisce l'ordine casuale per anno. `photos.py` conserva le scelte mensili comuni, migra i ritagli e gestisce opacità e primo piano opzionale. `calendar_app.py` gestisce le griglie di selezione. Sette test superati su Windows 11 con dati sintetici, inclusi controllo dello stile nativo, navigazione e migrazione. Portable locale compilata e avviata.

I punti 1–5 sono approvati nei limiti indicati in [SPECIFICHE.md](SPECIFICHE.md). `photos.py` aggiunge le impostazioni foto e il percorso di origine persistente. Si salvano solo le copie ritagliate a 1020 × 516. Temi, backup e agenda ancora da implementare.

Windows 11 Pro build 26200: l'utente conferma che con la bolla bloccata Win+D mantiene la posizione in v0.1.0. In v0.2.0 cinque test superati (calendario, geometria, interazioni, ritaglio, importazione con dati sintetici). Portable `dist/ThemedPhotoCalendar.exe` aggiornata e avviata, versione e risposta del processo verificate. Nessuna firma, installer o pubblicazione.

Prossimo passo: collaudare Win+D, riavvio Explorer, monitor fisici con DPI diversi e Windows 10 secondo [SVILUPPO.md](SVILUPPO.md). Verificare anche la chiusura con clic brevi ed ESC: a pannello libero lo stato viene campionato ogni 32 ms. Prestazioni non misurate. Se la modalità desktop fallisce, documentare i casi e fermarsi per una decisione.
