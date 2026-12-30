# Ultimi aggiornamenti di dev

Aggiornato al **30 dicembre 2026**, commit `1f446d9`.

Questo riepilogo copre i sei commit dal 23 settembre al 30 dicembre 2026,
successivi a `3bcc160` (`Dev (#5)`). È ricavato dalla cronologia e dai diff
di `dev`, senza confronto con il branch `main`.

## Dashboard e analisi

- Riorganizzata l'analisi in quattro schermate: ore Jira, contratti commerciali,
  redditività e task CM, navigabili tramite il cubo e con grafici ingrandibili.
- Aggiunti pannelli di filtro indipendenti per schermata: periodo, progetti,
  persone, stato, clienti, valori economici e criteri specifici della vista.
- Introdotti confronti di una task o di un contratto con gli altri elementi
  del perimetro filtrato: media, posizione in classifica e percentile.
- Ampliate le visualizzazioni: attività aperte e chiuse nella settimana,
  previsioni degli incassi per cliente, incassi fino a fine anno e contratti
  firmati per mese.
- Aggiornati gli indicatori economici relativi ai compensi periodici e alla
  tariffa oraria effettiva dei contratti.
- Semplificati i controlli dei filtri, dando precedenza alla selezione del
  perimetro. I filtri restano in memoria e si azzerano al ricaricamento.

Commit: `78fa3f7`, `1439ef2`, `20e2245`.

## Email e scadenze dei contratti

- Aggiunto l'avviso email 30 giorni prima della scadenza del contratto.
- Corretta la gestione dei promemoria degli incontri periodici, escludendo
  gli incontri successivi alla fine del contratto.
- Introdotto il comando `email_contract_report` per un riepilogo delle scadenze,
  con destinatari configurabili, anteprima senza invio e prova SMTP.
- Migliorata la segnalazione degli errori di invio nei comandi di gestione.

Commit: `1439ef2`.

## PDF, dossier e allegati

- Rimosse automaticamente dai PDF trasferte le colonne di spesa senza valori.
- Aggiunta la dicitura “andata-ritorno” per i percorsi riconosciuti.
- Migliorata la formattazione del simbolo euro e degli importi nelle celle.
- Uniformati i nomi di PDF, dossier ZIP, giustificativi e immagini firma secondo
  lo schema `cognome_nome_ID_descrizione.estensione`.
- Allineati i nomi dei download tra frontend e backend.
- Mantenuta la compatibilità con i vecchi nomi dei PDF auto e gestita la
  sostituzione del documento della stessa automobile nello stesso mese.

Commit: `1439ef2`, `71c0d0b`.

## Selezione utenti

- Esteso il comando “mostra tutti gli utenti” dei superuser alla selezione
  utente e alla pagina trasferte, inclusa la selezione per i dossier.
- Nascosti per impostazione predefinita gli utenti inattivi in queste liste.
- Conservata la destinazione di navigazione quando si cambia il filtro utenti.

Commit: `71c0d0b`.

## Manutenzione tecnica

- Corretta la configurazione degli host consentiti.
- Aggiornate dipendenze backend e frontend, inclusi Django e Svelte.
- Impostate versioni minime di alcune dipendenze e una revisione specifica di
  pypdf; aggiunte due eccezioni temporanee nella configurazione Snyk.
- Aggiunti o aggiornati test per grafici, filtri, alert e generazione PDF.

Commit: `f70567d`, `1f446d9`; test nei rispettivi commit funzionali.

## Commit inclusi

| Data | Commit | Aggiornamento |
| --- | --- | --- |
| 23/09/2026 | `78fa3f7` | Dashboard, filtri per schermata e confronti |
| 07/10/2026 | `1439ef2` | Alert e report email, analisi economiche e PDF |
| 19/10/2026 | `20e2245` | Semplificazione dei filtri dei grafici |
| 23/12/2026 | `71c0d0b` | PDF, nomi dei file e selezione utenti |
| 23/12/2026 | `f70567d` | Configurazione degli host consentiti |
| 30/12/2026 | `1f446d9` | Dipendenze e configurazione Snyk |

Il riepilogo descrive le modifiche presenti nel codice. Non attesta una
verifica funzionale dell'applicazione o l'esecuzione dei test.
