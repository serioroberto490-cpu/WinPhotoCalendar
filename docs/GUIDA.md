# WinPhotoCalendar — Windows x64

1. Copia il setup v0.4.0 e il file `.exe.sha256` nella stessa cartella. Verifica che il digest del setup corrisponda al valore ricevuto da una fonte attendibile. Da PowerShell usa `Get-FileHash -Algorithm SHA256 -Path .\WinPhotoCalendar-Setup-0.4.0.exe`.
2. Se stai usando la portable o una versione installata, scegli **Esci** dal menu della bolla. Avvia il setup per il tuo utente. Il pacchetto locale v0.4.0 non è firmato digitalmente.
3. Conferma la destinazione proposta. Il collegamento nel menu Start è automatico; quello sul desktop è facoltativo. Concludi la procedura e avvia WinPhotoCalendar.
4. Fai clic sulla bolla per aprire il calendario. Clic destro per impostare le foto e il comportamento. Con **Sempre in primo piano** e **Blocca** attivi, sia la bolla sia il calendario aperto restano sopra le applicazioni. **Fissa** tiene aperto il pannello al clic esterno.
5. Fai clic su un giorno per inserire note e appuntamenti. **Note** apre tutte le note, anche quelle senza data.

## Aggiornamento e disinstallazione

Prima di aggiornare, chiudi l'app e copia `%LOCALAPPDATA%\Themed Photo Calendar` in una cartella sicura. Conserva anche la cartella di origine delle foto casuali. Esegui il nuovo setup sullo stesso account nella destinazione precedente.

Per disinstallare, chiudi l'app e scegli **WinPhotoCalendar** in **Impostazioni → App** di Windows. Le preferenze, i ritagli e l'archivio locale `agenda.sqlite3` rimangono nel profilo e sono condivisi con la portable.
