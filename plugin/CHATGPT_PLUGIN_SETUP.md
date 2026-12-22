# Collegamento di JARVIS AI a ChatGPT

JARVIS AI si collega a ChatGPT come plugin privato con server MCP remoto Streamable HTTP.

## Requisiti prima della registrazione

1. Pubblicare il servizio MCP su un host accessibile da Internet.
2. Ottenere l'URL HTTPS reale, che termina con `/mcp`.
3. Impostare `OPENROUTER_API_KEY`, `APP_ENV=production` e `JARVIS_MCP_AUTH_TOKEN` come variabili segrete sul provider.
4. Verificare che `GET /health` restituisca HTTP 200 e che la connessione MCP funzioni con autenticazione Bearer.

Non usare `localhost`, URL di esempio o token nel repository. Non inserire mai la chiave OpenRouter nel plugin ChatGPT: deve rimanere sul server.

## Creare il pacchetto privato

Dopo il deployment:

```powershell
py scripts/build_chatgpt_plugin.py --server-url https://NOME-SERVIZIO.onrender.com/mcp
```

Il pacchetto prodotto contiene `plugin.json`, `mcp.json`, il workflow JARVIS e l'icona. `mcp.json` configura una credenziale API key in schema Bearer: il valore effettivo del token viene inserito nella connessione ChatGPT, non nel file ZIP.

## Strumenti disponibili

- `ask_jarvis`: inoltra una richiesta a OpenRouter e sceglie il modello in base al compito.
- `jarvis_status`: controlla il servizio senza rivelare segreti.
- `remember_fact`: salva un fatto soltanto su richiesta esplicita.
- `search_memory`: cerca i fatti salvati.
- `forget_fact`: elimina un fatto mediante la sua chiave.

Il plugin va provato dopo la registrazione: verifica inizializzazione MCP, discovery degli strumenti, autenticazione, chiamate valide e chiamate non autorizzate.
