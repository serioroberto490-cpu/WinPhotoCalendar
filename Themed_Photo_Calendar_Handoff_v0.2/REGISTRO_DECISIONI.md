# Registro decisioni – revisione progettuale 0.2

## Confermate dall'utente
| ID | Decisione vigente | Origine |
|---|---|---|
| D01 | Calendario fotografico mensile, personalizzazione annuale | v0.1 |
| D02 | Bolla semitrasparente, click per espansione, spostamento libero e blocco persistente | v0.1 |
| D03 | Adattabilità ai diversi desktop e sfondi, minimo ingombro | v0.1 |
| D07 | Giorno e mese sempre visibili nella bolla | 21/12/2026 |
| D08 | Appuntamenti e promemoria locali inclusi; niente cloud | 21/12/2026 |
| D09 | Compatibilità Windows 10 e Windows 11 | 21/12/2026 |
| D10 | Modalità A: solo desktop, senza sempre in primo piano | 21/12/2026 |
| D11 | Nome definitivo: Themed Photo Calendar | 22/12/2026 |

## Proposte e decisioni aperte
| ID | Tema | Proposta / verifica |
|---|---|---|
| D04a | Logo e slogan | Conservare simbolo calendario, slogan Every month, a memory. |
| D04b | Temi e dimensioni | Quattro temi; Frosted Glass predefinito; bolla 70 px, pannello 360 × 460 px logici |
| D04c | Interazioni | Puntina distinta dal lucchetto, click esterno/ESC, menu contestuale, hover, animazione disattivabile |
| D04d | Desktop | Apertura intelligente, multimonitor, DPI, recupero area notifica, avvio opzionale |
| D04e | Roadmap | Verifica Windows anticipata su entrambi i sistemi |
| D05 | Tecnologia | Python + PySide6/Qt da validare; unico codice e installer x64 come obiettivo |
| D12 | Archivio | Copie locali foto, SQLite per appuntamenti; backup e struttura da definire |
| D13 | Flusso appuntamenti | Click giorno, elenco espandibile, titolo/descrizione/data/orario, intera giornata, modifica/elimina |
| D14 | Promemoria | Preavviso, notifiche locali, gestione mancati e ricorrenze da definire |
| D15 | Indicatore sulla bolla | A nessuno, B punto (raccomandato), C numero; nessuna scelta ancora effettuata |
| D16 | Grafica desktop | Blur se supportato, fallback traslucido; confermare modalità A in ogni caso |
| D17 | Target piattaforma | Build minime, architetture, collaudo, target RAM/CPU e licenze da definire |

## Superamenti della v0.1
- D04 (nome provvisorio) superata da D11; gli altri aspetti D04 restano proposte.
- Mese opzionale superato da D07.
- D06 (agenda e notifiche escluse) parzialmente superata da D08. L'esclusione del cloud resta valida.
- Sempre in primo piano opzionale superato da D10.
- Windows 11 come unico riferimento di collaudo ampliato a Windows 10 e 11 da D09.

Le decisioni proposte non devono essere presentate come già approvate. Nessuna implementazione avviata.
