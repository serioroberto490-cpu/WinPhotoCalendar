# Specifiche consolidate — 22 dicembre 2026

Nome vigente dalla v0.3.2: **WinPhotoCalendar**. Sostituisce D11; gli archivi storici conservano i nomi originali.

Queste decisioni aggiornano il [registro originario](../Themed_Photo_Calendar_Handoff_v0.2/REGISTRO_DECISIONI.md) per i punti 1–5 approvati. Le tavole originali rappresentano il concept precedente. Restano validi i requisiti confermati compatibili.

## 1. Aspetto

Frosted Glass predefinito; Dark Glass, Light Glass e Minimal selezionabili. Bolla da 70 px logici regolabile tra 40 e 120, giorno e mese sempre leggibili e aggiornati a mezzanotte. Pannello iniziale 360 × 460 px logici, ridimensionabile. Apertura verso lo spazio disponibile, animazioni brevi e disattivabili.

Slogan: *Every month, a memory.* Firma **RS ecosystem** centrata e discreta in Impostazioni e Informazioni, con nome e versione software in Informazioni. Il simbolo del logo resta da scegliere.

## 2. Indicatore

Le tre varianti della [tavola 09](../Themed_Photo_Calendar_Handoff_v0.2/Grafiche/09_indicatori_bolla.svg) sono selezionabili: nessun indicatore, punto colorato (predefinito), conteggio. La dicitura «decisione ancora aperta» nella tavola è superata.

## 3. Agenda

Titolo, descrizione, data, ora, durata, intera giornata e colore personalizzabile. Ricorrenze giornaliere, settimanali, mensili e annuali, compleanni e anniversari. Preavviso configurabile, rinvio e riepilogo degli appuntamenti persi all'accensione. Tutto locale. Il recupero avviene quando l'app torna in esecuzione; con avvio automatico disattivato occorre aprirla. Nessun avviso garantito a PC spento.

Dalla v0.4.0: un clic sul giorno apre l'agenda con sezioni separate per appuntamenti e note. Gli appuntamenti di intera giornata precedono quelli con orario. La durata può arrivare a 24 ore; gli appuntamenti che terminano dopo mezzanotte sono elencati e contati nella data di inizio. Le note hanno titolo e testo; la data è facoltativa e modificabile. **Note** mostra tutte le note con filtro **Senza data**. La griglia distingue i due tipi di voce; la bolla conta solo gli appuntamenti di oggi. Ricorrenze e promemoria sono previsti per la seconda tappa.

## 4. Fotografie e dati

Dalla v0.3.0 la scelta personalizzata è unica per tutti gli anni, con dodici ritagli locali. Alternativa casuale dalla cartella generale, con sottocartelle opzionali, rimescolamento e frequenza mensile, settimanale, giornaliera o a ogni apertura. Backup e ripristino restano previsti. Un clic sul mese o sull'anno apre una griglia di dodici elementi.

## 5. Desktop

Windows 10 e 11. Trascinamento libero con lucchetto persistente. Clic per aprire o chiudere. Dalla v0.3.1 D10 prevede il desktop come modalità predefinita e il primo piano facoltativo per bolla bloccata e calendario aperto. Allo sblocco entrambi tornano sotto le app. La puntina mantiene aperto il pannello indipendentemente dal blocco. Opacità separate per i due stati della bolla e aumento facoltativo al passaggio del mouse. ESC o clic esterno chiudono il pannello non fissato. Avvio automatico facoltativo, icona nell'area di notifica, nessuna icona nella barra delle applicazioni. Supporto multimonitor.

## Flusso proposto per la revisione grafica

I punti 1–3 descrivono il flusso introdotto in v0.4.0 e le verifiche o estensioni previste. I punti 4–5 restano da definire per promemoria e backup:

1. **Bolla:** contare le occorrenze di oggi, anche se si sta sfogliando un altro mese. A zero nascondere il segnale. Provare il conteggio a due cifre al diametro minimo.
2. **Calendario:** distinguere oggi dal giorno selezionato. Un clic su una data apre l'elenco della [tavola 08](../Themed_Photo_Calendar_Handoff_v0.2/Grafiche/08_calendario_appuntamenti.svg). Mostrare prima gli eventi di intera giornata, poi quelli in ordine di orario. Se manca spazio, rendere scorrevole l'elenco mantenendo accessibile «Nuovo appuntamento».
3. **Modifica:** aprire la scheda sulla data selezionata. Per eventi ricorrenti chiedere se modificare la singola occorrenza o la serie. Proteggere le modifiche in corso alla chiusura del pannello.
4. **Promemoria:** al rientro dalla sospensione o al riavvio mostrare un solo riepilogo degli avvisi scaduti e non ancora gestiti. Conservare i rinvii. Definire finestra temporale del recupero, ora legale e ricorrenze del 29 febbraio o 31 del mese.
5. **Foto:** conservare l'inquadratura separatamente per mese. Prima del ripristino verificare il backup e chiedere conferma prima di sostituire i dati locali.
