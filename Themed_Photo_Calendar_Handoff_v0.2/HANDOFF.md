# Themed Photo Calendar — Handoff progettuale v0.2
22 dicembre 2026 | Progettazione funzionale e grafica | Nessun codice applicativo sviluppato.

## 1. Identità e continuità
Themed Photo Calendar è il nuovo nome definitivo dell'applicativo precedentemente denominato MWP Photo Calendar. È un progetto autonomo, indipendente da MWP Project Manager. Calendario fotografico da tavolo digitale per il desktop Windows, con widget circolare semitrasparente a ingombro ridotto. Filosofia: massima personalizzazione, minimo ingombro, nessuna distrazione, utilità quotidiana. Slogan proposto (non ancora ratificato): Every month, a memory.

Questo handoff sostituisce la specifica v0.1 ove incompatibile. Il pacchetto v0.1 integrale è conservato nella cartella Archivio come riferimento storico; non applicare i suoi requisiti superati. Il numero v0.2 identifica la revisione documentale, non una release software.

## 2. Requisiti funzionali consolidati
- Bolla circolare semitrasparente: numero del giorno e mese corrente sempre visibili (mese NON opzionale), aggiornamento automatico anche a mezzanotte. Mese abbreviato in italiano nei concept (es. DIC).
- Click sulla bolla: apre/chiude il calendario fotografico vicino alla bolla. Trascinamento libero su qualsiasi area utilizzabile del desktop, distinguendo click e drag. Lucchetto per bloccare/sbloccare la posizione, persistente dopo riavvio.
- Modalità A scelta dall'utente: SOLO DESKTOP. La bolla e il pannello non devono rimanere sopra i programmi di lavoro. Nessuna modalità sempre in primo piano. Il fissaggio del pannello non implica priorità sopra altre applicazioni.
- Calendario fotografico mensile, personalizzabile annualmente: dodici fotografie per anno, cambio automatico mensile, archivio locale per anno, sostituzione di un singolo mese senza alterare gli altri, possibilità di riutilizzare le foto precedenti.
- Appuntamenti e promemoria inclusi nel perimetro del prodotto, esclusivamente locali. Nessuna sincronizzazione cloud.
- Compatibilità richiesta: Windows 10 e Windows 11; unica base di codice come obiettivo, modulo di integrazione specifico per le differenze di piattaforma.
- Nessun account, abbonamento, connessione obbligatoria o integrazione con MWP Project Manager.

## 3. Specifiche di dettaglio da mantenere e ratificare
Le caratteristiche seguenti derivano dall'handoff originario e dalle proposte successive. Sono riferimenti di progetto, da approvare dove non già confermati.
- Bolla: diametro indicativo 70 px logici (intervallo originario 60–75 px, regolabilità 40–120 px). Hover con lieve illuminazione.
- Apertura intelligente in funzione dello spazio utile, evitando bordi e taskbar. Supporto multimonitor e DPI diversi; recupero della posizione se un monitor viene scollegato.
- Pannello espanso indicativo 360 × 460 px logici, ridimensionabile; fotografia superiore 16:9, mese/anno, frecce di navigazione, settimana lunedì–domenica, oggi evidenziato, festività italiane anche mobili, pulsante Oggi.
- Click esterno o ESC chiude il calendario non fissato; puntina per mantenere aperto il pannello sul desktop, separata dal lucchetto. Click destro: impostazioni rapide. Animazione breve e fluida, disattivabile.
- Foto: importazione da PC, ritaglio e inquadratura; schermata impostazioni con selettore dell'anno e griglia di 12 miniature. Copia locale delle foto come ipotesi preferenziale (da ratificare).
- Quattro temi: Frosted Glass (satinato, proposto come predefinito), Dark Glass (fumé), Light Glass (chiaro), Minimal (quasi invisibile). Opacità, colore testo, contorno, diametro e dimensione pannello configurabili; adattamento al tema Windows; contrasto su sfondi chiari, scuri e complessi.
- Avvio automatico opzionale, ultima posizione salvata; accesso di recupero dalle icone di notifica, da ratificare. Bolla e pannello senza icona in taskbar o ALT+TAB come obiettivo da verificare.
- La grafica resta quella dei mock originali, da affinare. Il logo testuale è aggiornato al nuovo nome; simbolo e slogan ancora proposti.

## 4. Appuntamenti e promemoria (estensione v0.2)
Inclusione confermata dall'utente. Proposta funzionale per mantenere leggerezza:
- Click sul giorno per consultarne gli appuntamenti e inserirne uno; titolo, descrizione, data e orario oppure intera giornata.
- Modifica ed eliminazione, salvataggio automatico locale.
- Promemoria con preavviso configurabile e notifiche locali di Windows, compatibilmente con le impostazioni del sistema operativo; nessuna notifica cloud.
- Giorni con appuntamenti evidenziati tramite piccolo punto colorato. Elenco giornaliero in una sezione espandibile, così da non aumentare permanentemente l'ingombro del calendario fotografico.
- Indicatore sulla bolla: decisione aperta (A nessuno, B punto colorato, C numero appuntamenti). B consigliato, eventuale configurabilità da discutere. Non assumere che sia stato approvato.
- Da definire: promemoria autonomi rispetto agli appuntamenti, eventuali ricorrenze, scadenze perse a PC spento/app chiusa, sospensione e ripresa, rinvio notifiche, fuso orario/ora legale, comportamento dell'elenco espanso.
- Fuori perimetro iniziale: inviti, condivisione, sincronizzazione Outlook/cloud, calendari multipli avanzati. Nessun servizio Windows dedicato nella proposta attuale. I promemoria richiedono app in esecuzione per la gestione locale, salvo futura strategia esplicitamente validata; non promettere avvisi a PC spento.

## 5. Architettura e integrazione Windows – proposta
Python + PySide6/Qt da validare; finestre senza cornice, distribuzione EXE (senza necessità di Python preinstallato), idealmente un unico installer x64 per Windows 10 e 11. Selezionare una versione delle dipendenze effettivamente compatibile con entrambi i sistemi, verificarne licenze e supporto; Windows 10 1809+ è compreso nelle configurazioni Qt 6.8 x64, ma il target minimo operativo e le architetture aggiuntive sono ancora da definire. Qt 6.12 è indicato dalla documentazione Qt come ultima versione con supporto Windows 10. Supporto del framework non equivale a compatibilità certificata del widget.

Separazione logica:
- modello calendario e festività;
- archivio immagini annuale e ritaglio;
- appuntamenti/promemoria, persistenza locale (SQLite proposto), pianificazione a eventi;
- preferenze e temi;
- bolla e pannello espanso;
- adattatore Windows (rilevamento versione/capacità, priorità finestre, DPI, monitor, avvio e notifiche).
Appuntamenti e impostazioni archiviati sul PC; foto ottimizzate e miniature per limitare memoria/disco. Nessun polling aggressivo o sincronizzazione in background. Misurare RAM e CPU a riposo e in uso: non sono disponibili benchmark effettivi.

## 6. Strategia desktop e rischio tecnico prioritario
Widget ufficiali Windows 11 nel Widgets Board: non adatti come soluzione primaria per il posizionamento libero richiesto. Proposta: applicazione desktop autonoma con aspetto di widget, comportamento sotto le normali finestre. Valutare integrazione desktop non invasiva, preferendo API documentate e un adattatore isolato. Non confermare agganci non documentati a Explorer come soluzione stabile.
Verificare ANZITUTTO su Windows 10 e 11: Win+D/Mostra desktop, gestione ordine Z, finestre normali/massimizzate, taskbar e ALT+TAB, click/drag, riavvio Explorer, monitor multipli, scaling DPI, sospensione/ripresa, trasparenza e blur reale. Non promettere integrazione nativa prima del test.
Fallback grafico: trasparenza senza blur; eventuale finestra discreta indipendente solo se rispetta la modalità A. Se non è possibile soddisfare la modalità solo desktop, documentare il limite e chiedere una decisione, senza introdurre autonomamente il sempre in primo piano. Nessuna modifica invasiva a Explorer. Le API backdrop native di Windows 11 differiscono da Windows 10; usare un'alternativa compatibile quando necessario.

## 7. Stato e prossima sessione
Nessun eseguibile o prototipo funzionante, nessun codice software. Le tavole sono mock vettoriali statici (paesaggi illustrati in luogo delle fotografie reali; appuntamenti dimostrativi). La prossima fase è il consolidamento funzionale/grafico, NON l'implementazione:
1. Confermare logo/slogan, temi, dimensioni, apertura, puntina e menu.
2. Scegliere indicatore appuntamenti sulla bolla, layout elenco giornaliero e flusso di creazione/modifica promemoria.
3. Definire archivio foto e dati, avvisi mancati e backup locale.
4. Approvare strategia e piano di verifica Windows 10/11, inclusi criteri di prestazioni.
5. Solo su autorizzazione esplicita, avviare prototipo tecnico per validare i rischi.
Consultare REGISTRO_DECISIONI.md, ROADMAP.md, CRITERI_ACCETTAZIONE.md e Grafiche/INDICE.md. I requisiti confermati non devono essere riproposti come decisioni aperte.

## 8. Riferimenti tecnici consultati nella precedente sessione
- Qt 6.8 per Windows: https://doc.qt.io/qt-6.8/windows.html
- Qt for Python – piattaforma Windows: https://doc.qt.io/qtforpython-6/overviews/qtdoc-windows.html
- Microsoft – Windows Widgets: https://learn.microsoft.com/en-us/windows/apps/develop/widgets/
- Microsoft – Extended Window Styles: https://learn.microsoft.com/en-us/windows/win32/winmsg/extended-window-styles
- Microsoft – DWM_SYSTEMBACKDROP_TYPE: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwm_systembackdrop_type
- Qt – QWidget e trasparenza: https://doc.qt.io/qt-6.8/qwidget.html
Riferimenti di progetto, da rivalutare al momento dell'implementazione.
