# JARVIS AI – Multi-Model Edition

JARVIS AI è composto da un motore OpenRouter, un server MCP Streamable HTTP pensato per ChatGPT e un client desktop Windows. Il pacchetto contiene anche il modello di plugin ChatGPT, pronto da completare con l'URL HTTPS reale del server dopo il deployment.

## Funzioni implementate

- Routing automatico configurabile per richieste rapide, ragionamento, programmazione.
- Scelta manuale del modello tramite ID OpenRouter.
- Server MCP remoto con autenticazione Bearer in produzione.
- Strumenti MCP: `ask_jarvis`, `jarvis_status`, `remember_fact`, `search_memory`, `forget_fact`.
- Memoria SQLite controllata dall'utente: salva solo fatti esplicitamente richiesti, può cercarli ed eliminarli.
- Conservazione del campo `reasoning_details` nella cronologia assistant, quando fornito dal provider.
- API locale FastAPI e interfaccia desktop Tkinter.
- Generatore di un pacchetto plugin ChatGPT collegato a un endpoint HTTPS reale.

## Avvio Windows (locale)

1. Installa Python 3.11 o superiore.
2. Estrai la cartella e apri PowerShell al suo interno.
3. Esegui:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Inserisci la tua chiave OpenRouter in `.env`, salva il file e avvia:

```powershell
py run_windows.py
```

Non condividere la chiave API. Per avviare localmente il server MCP:

```powershell
py -m jarvis.mcp_server
```

## Collegamento a ChatGPT

ChatGPT deve poter raggiungere un server MCP pubblico con HTTPS e trasporto Streamable HTTP, normalmente all'indirizzo `/mcp`. Un server che gira solo sul PC non è raggiungibile da ChatGPT sul web.

Il progetto contiene `render.yaml` e `Dockerfile` per un primo deployment su Render. Il deployment deve avere queste variabili segrete/configurazione:

- `APP_ENV=production`
- `OPENROUTER_API_KEY`: chiave OpenRouter privata.
- `JARVIS_MCP_AUTH_TOKEN`: token Bearer distinto dalla chiave OpenRouter.
- `JARVIS_DB_PATH`: percorso del database SQLite.

Dopo il deployment, genera il pacchetto ChatGPT con l'URL effettivo:

```powershell
py scripts/build_chatgpt_plugin.py --server-url https://NOME-SERVIZIO.onrender.com/mcp
```

Il comando crea `dist/jarvis-ai-chatgpt.zip`, verifica i manifest e non accetta URL segnaposto o non HTTPS. Questo ZIP va registrato come plugin privato ChatGPT; la credenziale Bearer va inserita nel flusso di collegamento, mai nel pacchetto.

## Importante: servizio gratuito e memoria

La configurazione Render di partenza usa il piano Free per evitare costi automatici. I servizi web Free vanno in sleep dopo 15 minuti di inattività e possono impiegare circa un minuto a riavviarsi alla richiesta successiva. Il filesystem è effimero: il database SQLite può andare perso in caso di sleep, restart o nuovo deploy. Il piano Free non supporta dischi persistenti.

Per avere memoria davvero persistente e un server sempre attivo serve configurare storage/compute a pagamento oppure un database esterno adatto. Non attivare risorse a pagamento senza averne prima verificato il costo e ottenuto l'autorizzazione del titolare dell'account.

## Routing

I modelli si configurano con `JARVIS_MODEL_DEFAULT`, `JARVIS_MODEL_FAST`, `JARVIS_MODEL_REASONING`, e `JARVIS_MODEL_CODING`. Il client MCP corrente accetta richieste testuali, non allegati immagine. I campi vuoti usano il modello predefinito. Il routing attuale usa regole di parole chiave trasparenti: non è un classificatore autonomo basato su AI e può richiedere regolazioni.

## Sicurezza

- Le chiavi non sono incluse nel pacchetto.
- In produzione il server rifiuta l'avvio se mancano le credenziali obbligatorie.
- Le chiamate MCP richiedono un token Bearer.
- La memoria salva solo dati richiesti esplicitamente dall'utente; può essere cercata e cancellata tramite strumenti dedicati.
- Evita di memorizzare password, chiavi o altri segreti.
