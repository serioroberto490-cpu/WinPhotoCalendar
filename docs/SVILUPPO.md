# Scelta tecnica e prova di fattibilità

WinPhotoCalendar 0.4.0: Windows x64, Python 3.12.2, PySide6 Essentials 6.8.3. Da PowerShell nella radice, con desktop interattivo:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python calendar_app.py
```

Chiudere con **Esci** dal menu della bolla. Per rigenerare la portable locale autorizzata, chiudere l'eseguibile precedente ed eseguire `.\.venv\Scripts\python build_portable.py`. Risultato: `dist/WinPhotoCalendar.exe`.

`model.py` contiene versione, calendario e posizionamento; `calendar_app.py` gestisce interfaccia e preferenze, `photos.py` gestisce selezione, anteprima e salvataggio atomico dei ritagli. `agenda.py` gestisce l'archivio SQLite e `agenda_dialog.py` le finestre di consultazione e modifica. `desktop.py` usa l'ordine delle finestre senza modificare Explorer. L'ordine viene regolato all'apertura: verificare i casi in cui la shell lo modifica successivamente.

| Candidato | Accesso alle finestre | Verifica prioritaria |
|---|---|---|
| Python + PySide6/Qt | [QWidget.winId()](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QWidget.html) restituisce un identificatore che può cambiare durante l'esecuzione. | Gestire `WinIdChange` nell'adattatore Windows e verificare che la bolla conservi il comportamento previsto quando si ricrea la finestra. |
| C# + WPF | [HwndSource](https://github.com/dotnet/wpf/blob/main/src/Microsoft.DotNet.Wpf/src/PresentationCore/System/Windows/InterOp/HwndSource.cs) offre `AddHook` e `RemoveHook` per i messaggi della finestra Windows. | Verificare che, dopo riapertura del pannello, ogni messaggio venga gestito una sola volta e che l'attivazione rispetti l'ordine delle finestre. |

WPF rimane un'alternativa da considerare solo previa approvazione. Prima della distribuzione verificare prestazioni, supporto delle build Windows concordate e licenze.

## Protocollo proposto

Ripetere su Windows 10 e 11 registrando build, hardware, monitor, DPI e versione delle dipendenze. Per ogni prova annotare atteso, osservato, esito ed eventuale riproduzione.

1. Verificare che bolla e pannello restino dietro le app per impostazione predefinita. Con primo piano abilitato verificare che la bolla bloccata e il calendario aperto coprano le app, senza sottrarre il focus, e che tornino dietro allo sblocco.
2. Con una finestra attiva premere Win+D, interagire con la bolla e ripristinare le finestre. Verificare accesso al widget sul desktop, ritorno sotto i programmi e assenza dalla taskbar. Annotare separatamente ALT+TAB.
3. Provare clic, trascinamento, blocco e riavvio. Aprire il pannello da centro e angoli, trasferire tra monitor con DPI diversi e scollegare il monitor attivo. Bolla e comandi devono restare raggiungibili.
4. Riavviare Explorer, sospendere e riprendere. Controllare recupero del widget e dell'icona di notifica, senza duplicati. Ripetere senza sfocatura.
5. Misurare RAM e CPU dopo cinque minuti di inattività, latenza e fluidità di dieci aperture, dimensione della portable quando disponibile. Confrontare a parità di macchina e risorse; definire le soglie prima del collaudo. Dimensione del setup solo dopo build autorizzata.

## Casi da aggiungere al collaudo funzionale

Integrare i [criteri originari](../Themed_Photo_Calendar_Handoff_v0.2/CRITERI_ACCETTAZIONE.md) con:

- Cambiare indicatore e riavviare; verificare persistenza, leggibilità a 40 e 120 px e passaggio di data.
- Provare tutte le ricorrenze, compleanni, anniversari, intera giornata e rinvii oltre mezzanotte. Verificare il recupero senza notifiche duplicate.
- Associare la stessa foto a due mesi, rimuovere l'originale esterno e sostituire un solo mese. Verificare anche la foto predefinita.
- Ripristinare un backup offline su un profilo di prova e confrontare immagini, ritagli, eventi, avvisi e preferenze. Provare un archivio danneggiato senza perdita dei dati correnti.
