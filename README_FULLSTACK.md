# ZentroMart Support Console (full-stack)

Your original Python agent, RAG knowledge base and Gnani voice code are **unchanged in behaviour**. A web layer was added around them.

## Project structure

```
Check Adw/
├── backend/                 NEW – FastAPI app
│   ├── main.py              app, CORS, serves the frontend
│   ├── config.py            reads .env (DB + Gnani key)
│   ├── database.py          SQLAlchemy connection to SQL Server
│   ├── models.py            tables: customers, products, orders, order_items, tickets
│   ├── schemas.py           input validation
│   ├── routes_dashboard.py  GET  /api/dashboard
│   ├── routes_orders.py     POST /api/orders/verify   (verification gate)
│   ├── routes_tickets.py    POST/GET /api/tickets, PATCH /api/tickets/{id}
│   ├── routes_chat.py       POST /api/chat            (uses agent.py + rag.py)
│   └── routes_voice.py      POST /api/voice/transcribe, /speak (Gnani STT/TTS)
├── frontend/                NEW – HTML / CSS / JavaScript
│   ├── index.html
│   ├── css/styles.css
│   └── js/app.js
├── setup_database.py        NEW – creates tables, loads data/*.csv into SQL Server
├── intents.py               NEW – is_order_request / is_ticket_request / is_policy_question,
│                            moved out of voice_agent_new.py so web + voice share them
├── requirements.txt, .env.example, README_FULLSTACK.md   NEW
├── agent.py, rag.py, kb/, data/, tools/, order_lookup.py, create_ticket.py,
│   voice_agent.py, voice_agent_new.py, run_batch.py …    EXISTING (kept)
```

Only existing file edited: `voice_agent_new.py` – the three intent functions were moved to `intents.py` and are imported back, so its behaviour is identical.

## What changed and why

- **RAG / chatbot** – `routes_chat.py` calls your `answer_question_with_evidence()`. Complaints/“talk to a human” → offers a ticket; “where is my order” → sends the user to Order Lookup (verification); policy questions → RAG answer with its source section; no answer → offers to escalate to a ticket.
- **Orders** – data comes from SQL Server (loaded from your CSVs). The API never returns order details until the last 4 phone digits **or** delivery pincode match (same rule as `order_lookup.py`: 2 attempts, then locked for 15 min). Wrong ID and wrong answer give the same message, so IDs can't be probed.
- **Tickets** – stored in the `tickets` table (the web app no longer writes to `created_tickets.csv`). `setup_database.py` imports your 2 existing CSV tickets once. Customer and order IDs are checked against the dataset.
- **Voice** – the browser records audio, converts it to 16 kHz WAV, the backend sends it to Gnani STT, runs the chatbot, then Gnani TTS (voice Kaveri, model timbre-v2.5 — same as your script) and the browser plays it. Your PC-microphone scripts still work as before.
- **Security** – the Gnani key and DB password live only in `.env` (read by Python); the frontend contains no secrets.

## SQL Server setup (Windows)

1. Install **ODBC Driver 17 or 18 for SQL Server** (Microsoft download). If you use 18, set `DB_DRIVER=ODBC Driver 18 for SQL Server`.
2. Find your server name in SSMS (often `localhost\SQLEXPRESS` or `localhost`).
3. Create an empty database (in SSMS → New Query):
   ```sql
   CREATE DATABASE ZentroMart;
   ```
4. Windows Authentication works with the default `.env` (leave `DB_USER` empty). For SQL login, fill `DB_USER`/`DB_PASSWORD` (the server must allow SQL authentication and TCP/IP).
5. Tables are created and filled by `setup_database.py` (step 4 below) – no SQL scripts needed. Re-running it never duplicates rows.

Tables: `customers` (300), `products` (70), `orders` (1000, all 50 CSV columns), `order_items` (1783), `tickets`. Support logs, pincodes and holidays CSVs are not loaded because the app doesn't use them.

## Run it (VS Code terminal, Windows)

```bash
# 1. in the project folder, activate your existing virtual environment
.venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. add the DB_* lines from .env.example to your existing .env (keep GNANI_API_KEY)

# 4. create tables and load the dataset (once)
python setup_database.py

# 5. start backend + frontend
uvicorn backend.main:app --reload
```

Open **http://localhost:8000** — the backend serves the frontend too. API docs: http://localhost:8000/docs.

Optional: to run the frontend separately (e.g. VS Code Live Server on port 5500), open `frontend/index.html` with it; the page automatically calls the backend on port 8000 and CORS allows it.

## Status

Completed (tested here against the real dataset with SQLAlchemy; see note below)
- Dashboard: total orders, customers, tickets, open tickets, status breakdown, latest tickets
- Order lookup with verification; customer, items, status, delivery, payment, returns/refunds, timeline
- Tickets: create, list, search by ticket or order ID, status filter, update status
- Chatbot on your RAG agent, with sources and escalation to ticket
- Voice page (record → Gnani STT → agent → Gnani TTS → playback)
- Validation, error messages, CORS, `.env` configuration

Needs configuration on your PC
- ODBC driver, `ZentroMart` database, `DB_*` values in `.env`, then `python setup_database.py`
- `GNANI_API_KEY` in `.env` and the Gnani package installed (voice page shows a message if missing)
- Microphone permission in the browser (works on `localhost`)

Not verified: I tested everything on a SQLite database with the same SQLAlchemy code because SQL Server isn't available in my environment, and the Gnani calls couldn't be exercised without your key. The SQL Server connection string and the Gnani wrapper follow your existing scripts, but run `setup_database.py` first and tell me if anything errors.

Notes: the 15-minute lockout and attempt counter live in memory (reset when the server restarts) – fine for a local demo, use a DB table for production. The app has no staff login; add one before exposing it beyond your PC.
