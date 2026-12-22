# Pronostici Serie A2

Semplice pagina web con pulsante **PRONOSTICO**. Il workflow GitHub Actions prova ad aggiornare i dati due volte al giorno.

## Pubblicazione
1. Caricare tutti i file del progetto nel repository GitHub `simbraca-dev/serie-a2-pronostici` (ramo `main`).
2. In **Settings → Pages**, scegliere **Deploy from a branch**, ramo `main`, cartella `/ (root)` e salvare.
3. In **Actions**, abilitare i workflow se GitHub lo richiede e avviare `Aggiorna pronostici Serie A2` con **Run workflow**.

## Nota sui dati
Le pagine LNP possono modificare struttura o caricamento. Il workflow fallisce senza sovrascrivere i dati se non riconosce le tabelle. La prima versione usa i fixture della 17a giornata forniti dall'utente e una formula provvisoria basata sui punti totali delle tabelle squadra. Le classifiche individuali vengono archiviate, ma non entrano ancora nella formula del punteggio: è necessario completare la validazione dei dati e dei minuti/partite disputate prima di chiamarla versione definitiva.
