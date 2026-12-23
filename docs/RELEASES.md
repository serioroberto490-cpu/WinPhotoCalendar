# Distribuzione Windows

Sorgenti, portable di prova e ultimo setup locale [v0.4.0](releases/v0.4.0.md), senza firma digitale. Nessuna release pubblicata. [Guida](GUIDA.md). Prima di distribuire pubblicamente, verificare licenze e attribuzioni delle dipendenze.

## Preparazione locale

Prerequisiti: [ambiente Python](SVILUPPO.md) e Inno Setup 6 con lingua italiana. Dalla radice in PowerShell, con app chiusa e build autorizzata, eseguire un comando alla volta. Fermarsi in caso di errore. Per rigenerare un setup destinato a un nuovo archivio aggiornare prima la versione in `model.py`.

```powershell
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python build_portable.py
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" installer\calendar.iss
.\.venv\Scripts\python prepare_release.py
```

Il compilatore ricava la versione dalla portable e scrive in `build/setup/`. L'ultimo comando opera solo sul setup esistente. L'archivio locale `dist/releases/v0.4.0/` contiene setup, `.exe.sha256`, `release.json` e il report delle verifiche. La portable in `dist/` è per le prove. Non caricare la cartella di lavoro.

## Regole

1. Per una release richiesta scegliere PATCH per correzioni, MINOR per funzionalità compatibili, MAJOR per incompatibilità. Allineare versione dei sorgenti, metadati, UI, README, changelog e `docs/releases/vX.Y.Z.md`. Distinguere ultima build e ultima pubblicazione.
2. Durante lo sviluppo autorizzato rinnovare la portable di prova in `dist/` a ogni modifica software. Conservare separatamente i setup storici.
3. Compilare il setup solo su richiesta. Prevedere menu Start, collegamento desktop facoltativo, aggiornamento conservativo e disinstallazione da Impostazioni. Evitare elevazione superflua. Verificare su Windows 10 e 11 installazione, avvio, aggiornamento, conservazione dati e disinstallazione. Dichiarare lo stato reale della firma.
4. Preparare in `dist/releases/vX.Y.Z/` il file `WinPhotoCalendar-Setup-X.Y.Z.exe`, il relativo `.exe.sha256` con digest reale e nome file, eventuali report e `release.json` con `version`, `installer`, `sha256`, `size_bytes`, `source_commit` (null se non verificato).
5. `prepare_release.py` verifica versione, digest e conflitti. Rifiuta cartelle incomplete o differenti. Non compila, non usa Git e non pubblica. Il commit di provenienza della build locale resta nullo anche dopo un successivo commit dei sorgenti.
6. Tenere `dist/` fuori da Git. Preparare la guida di installazione e aggiornamento prima della distribuzione. Tag, push, pubblicazione e upload richiedono autorizzazioni distinte.
