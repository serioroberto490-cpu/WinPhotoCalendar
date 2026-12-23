# WinPhotoCalendar

*Every month, a memory.*

Calendario fotografico per chi vuole tenere sul desktop di Windows 10 o 11 foto, appuntamenti e promemoria privati. Il progetto prevede il funzionamento offline, senza account.

**Windows x64 · v0.4.0** · Portable di prova e setup locale aggiornati · Nessuna release pubblicata.

[Installazione e aggiornamento](docs/GUIDA.md) · [Note v0.4.0](docs/releases/v0.4.0.md) · [Cronologia](docs/CHANGELOG.md)

## Primo avvio

Apri la portable `dist/WinPhotoCalendar.exe` oppure installa `WinPhotoCalendar-Setup-0.4.0.exe` dall'archivio locale `dist/releases/v0.4.0/`. Se hai solo i sorgenti, segui la [guida di sviluppo](docs/SVILUPPO.md). Al primo avvio la bolla appare in alto a destra sul desktop.

- Clic sulla bolla per aprire il calendario. Premi il **mese** o l'**anno** per aprire la relativa griglia. Le frecce cambiano pagina e **Oggi** torna alla data corrente.
- **Blocca** salva il blocco della posizione. **Fissa** mantiene aperto il calendario. Quando è libero, fai clic fuori o premi ESC per chiuderlo.
- Clic destro sulla bolla o sull'icona nell'area di notifica: **Ripristina posizione** oppure **Esci**.

In **Impostazioni · Bolla…** seleziona **Sempre in primo piano** e attiva **Blocca** per tenere la bolla e il calendario aperto sopra le app. Sbloccando la bolla entrambi tornano sul desktop, anche con **Fissa** attivo. L'opacità regolabile riguarda la bolla. La modalità predefinita resta sul desktop. Windows 10 è ancora da verificare.

## Scegliere le foto

1. Clic destro sulla bolla o sull'icona di notifica → **Impostazioni · Foto…**.
2. Usa **Sfoglia…** per memorizzare la cartella di origine. Se vuoi, attiva **Includi sottocartelle**.
3. **Personalizzata**: premi un mese, regola il ritaglio e salva. Vale per tutti gli anni. **Riempi mesi vuoti dalla cartella…** propone i file in ordine alfabetico con conferma.
4. **Casuale**: scegli ogni mese, settimana, giorno o apertura. **Rimescola** aggiorna l'elenco e genera un nuovo ordine. Le scelte personalizzate rimangono disponibili.

Formati: JPEG, PNG, BMP e WebP. La rotazione mensile usa un ordine per anno senza ripetizioni con almeno dodici file tutti leggibili e cartella invariata. Le foto casuali richiedono l'accesso agli originali. Se non ci sono foto utilizzabili appare l'illustrazione.

## Da dove iniziare

- [Specifiche approvate e interazioni proposte](docs/SPECIFICHE.md)
- [Stato, decisioni aperte e prossimo passo](docs/STATO-PROGETTO.md)
- [Tavole grafiche originali](Themed_Photo_Calendar_Handoff_v0.2/Grafiche/INDICE.md)

![Concept della bolla con giorno e mese sul desktop](Themed_Photo_Calendar_Handoff_v0.2/Grafiche/01_desktop_compatto.svg)

## Note e appuntamenti

- Clic su un giorno per aprire l'agenda: **Nuova nota…** parte dalla data selezionata; **Nuovo appuntamento…** permette di scegliere intera giornata oppure ora e durata. Seleziona una voce per aprirla, modificarla o eliminarla.
- **Note** apre tutte le note. Usa **Senza data** per filtrare solo quelle libere. Puoi assegnare, cambiare o togliere la data nell'editor con **Associa a una data**.
- Nella griglia un punto verde acqua segnala gli appuntamenti e uno ambra segnala le note. In **Impostazioni · Bolla…** puoi scegliere punto, conteggio o nessun indicatore per gli appuntamenti di oggi.

Ricorrenze, promemoria, temi e backup guidato restano previsti.

## Dati e privacy

Il prototipo funziona offline. In `%LOCALAPPDATA%\Themed Photo Calendar` salva le preferenze in `preferences.ini` e i ritagli personalizzati in `Foto\Mensili\MM.png`. Al primo aggiornamento copia per ogni mese il ritaglio dell'anno corrente o, se assente, dell'anno più recente disponibile. Gli archivi precedenti rimangono intatti. Conserva gli originali per poter rifare il ritaglio.

L'archivio locale di note e appuntamenti è `agenda.sqlite3` nella stessa cartella.

## Sviluppo

La cartella `Themed_Photo_Calendar_Handoff_v0.2/` conserva il materiale di partenza. `docs/` contiene gli aggiornamenti. Il prototipo usa Python, Qt per Python (PySide6) e PyInstaller. Verificare licenze e attribuzioni prima della distribuzione pubblica.

[Confronto tecnico e piano di prova](docs/SVILUPPO.md) · [Distribuzione Windows](docs/RELEASES.md) · [Cronologia](docs/CHANGELOG.md)

RS ecosystem
