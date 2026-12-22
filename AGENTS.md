# WinPhotoCalendar — istruzioni di progetto

Nome vigente dalla v0.3.2: WinPhotoCalendar. Conservare il percorso dati storico e l'AppId di installazione per compatibilità. Gli archivi e le tavole originali mantengono i nomi storici.

Leggere `README.md`, `docs/STATO-PROGETTO.md` e `docs/SPECIFICHE.md` prima di intervenire. Per i punti 1–5 approvati prevalgono le nuove specifiche sul pacchetto storico `Themed_Photo_Calendar_Handoff_v0.2/`. Conservare originali, grafiche e archivio. Documentazione in italiano.

## Vincoli

- Windows 10 e 11, offline, nessun account o cloud. Solo desktop predefinito. Dalla v0.3.1 il calendario segue la bolla bloccata anche in primo piano. La puntina regola solo la chiusura. Nessuna modifica invasiva a Explorer.
- Autorizzati prototipo Windows in Python + PySide6 e portable di prova. Richiedere autorizzazione per cambi di tecnologia, piattaforma o configurazione.
- Firma esatta **RS ecosystem** piccola, centrata, senza link, in Impostazioni e Informazioni. Nome e versione leggibili in Informazioni. Lasciare libera la bolla.
- Preservare file e modifiche dell'utente. Non modificare progetti di riferimento. Escludere dati personali, segreti, certificati, cache e pacchetti da Git. Nessun comando distruttivo.

## Ripresa e verifiche

Aggiornare `docs/STATO-PROGETTO.md` con decisioni, motivazioni, verifiche, limiti e prossimo passo. Controllare collegamenti relativi e coerenza con le specifiche. In ambiente virtuale: `python -m unittest -v`; per aggiornare la portable autorizzata `python build_portable.py`. Consultare `docs/SVILUPPO.md`. Entrata `calendar_app.py`, modello e versione `model.py`, integrazione `desktop.py`.

Prima di un commit verificare `git status --short`, `git diff`, `git diff --cached`, `git ls-files` e `git check-ignore -v` sui file dubbi. Includere solo sorgenti, risorse, test, configurazioni condivise, dipendenze riproducibili, licenze e documentazione necessari. Prima del push provare, se possibile, un clone pulito del commit autorizzato seguendo le sole istruzioni versionate. Segnalare le verifiche mancanti. Dopo il push verificare il ramo remoto.

## Distribuzione

Seguire [docs/RELEASES.md](docs/RELEASES.md). Versione software unica per UI e metadati, allineata a README, changelog e note. Distinguere revisione documentale, sorgenti, ultima build e ultima pubblicazione.

`dist/` esclusa da Git. In `dist/releases/vX.Y.Z/` conservare `WinPhotoCalendar-Setup-X.Y.Z.exe`, relativo `.exe.sha256`, report reali e `release.json`. Non sovrascrivere archivi diversi. `installer/calendar.iss` definisce il setup Inno Setup 6; `prepare_release.py` archivia il setup già compilato. La portable di prova è separata dall'archivio e si aggiorna a ogni modifica software nel ciclo di build autorizzato.

Nessuna build, staging, commit, tag, push, pubblicazione o caricamento senza richiesta esplicita per l'operazione. Un push non autorizza una release. Dichiarare sempre file interessati, risultati effettivi e limiti.
