# ZentroMart Support Console – What you need to do next

Read this top to bottom and follow each step in order. No prior knowledge needed. Estimated time: 30–40 minutes. Written for **Windows + VS Code**.

---

## 0. What you received

- A **zip file** with the project (unzip it in Step 2).
- This file (`NEXT_STEPS.md`). It contains everything else you need, including the **Gnani API key** (Step 5) and the **Gnani install command** (Step 3).

---

## 1. Install the software (one time)

| Software | Where to get it | Notes |
|---|---|---|
| **Python 3.10 or newer** | python.org/downloads | Tick **"Add Python to PATH"** in the installer |
| **VS Code** | code.visualstudio.com | |
| **SQL Server** (Express is free) | Microsoft SQL Server Express download | Choose "Basic" install |
| **SQL Server Management Studio (SSMS)** | Microsoft SSMS download | Used to create the database |
| **ODBC Driver 18 for SQL Server** | Microsoft "Download ODBC Driver for SQL Server" | Version 17 also works |

Restart the computer if any installer asks you to.

## 2. Unzip and open the project

1. Unzip the folder somewhere simple, e.g. `C:\ZentroMart` (avoid very long paths).
2. Open VS Code → **File → Open Folder** → choose the unzipped folder (the one containing `agent.py` and `backend`).
3. Open a terminal: **Terminal → New Terminal**. All commands below are typed there. If it says PowerShell and you get a "scripts disabled" error in Step 3, switch to **Command Prompt** using the dropdown (the `v` next to the `+`).

## 3. Create a Python environment and install packages

Type these one at a time:

```bash
python -m venv .venv
```
```bash
.venv\Scripts\activate
```
You should now see `(.venv)` at the start of the line. (Do this activate step again every time you open a new terminal.)

```bash
pip install -r requirements.txt
```

**Voice packages (optional):** if `sounddevice` fails to install, ignore it – the website's voice page does not need it (only the old microphone scripts do).

**Gnani package (needed for the Voice page):** it is not on the public pip index, so it is installed from the file/link supplied with this project. Run:

```bash
GNANI_INSTALL_COMMAND_HERE
```

(If this line still says `GNANI_INSTALL_COMMAND_HERE`, ask the sender for the command. Without it everything works except the Voice page.)

---

## 4. Create the database in SQL Server

1. Open **SSMS**. In the connect window, click **Connect** (server name is usually `localhost\SQLEXPRESS` – **write down exactly what is shown**).
2. Click **New Query** and run:
   ```sql
   CREATE DATABASE ZentroMart;
   ```
   (select the line and press **F5**). You should see "Commands completed successfully".

You do **not** create tables yourself – Step 6 does that.

## 5. Create your `.env` settings file

The zip does not contain a `.env` file (it holds secrets), so you create it:

1. In VS Code's file list (left side), right-click an empty area → **New File** → name it exactly `.env`
2. Paste **all** of this into it:

```
DB_SERVER=localhost\SQLEXPRESS
DB_NAME=ZentroMart
DB_DRIVER=ODBC Driver 18 for SQL Server
DB_USER=
DB_PASSWORD=
DB_TRUST_SERVER_CERT=true
GNANI_API_KEY=PASTE_GNANI_API_KEY_HERE
```

3. Change these if needed:
   - `DB_SERVER` → the server name you wrote down in Step 4 (keep it exactly, including the backslash).
   - `DB_DRIVER` → use `ODBC Driver 17 for SQL Server` if you installed version 17.
   - Leave `DB_USER` and `DB_PASSWORD` **empty** (this uses your Windows login).
   - `GNANI_API_KEY` → replace `PASTE_GNANI_API_KEY_HERE` with the key (no quotes, no spaces). If it still says `PASTE_GNANI_API_KEY_HERE`, ask the sender for the key.
4. Save (Ctrl + S). Keep this file private – never share it or upload it anywhere.

---

## 6. Load the data into SQL Server (one time)

```bash
python setup_database.py
```

Success looks like:
```
Tables ready: customers, order_items, orders, products, tickets
  customers: loaded 300 rows
  products: loaded 70 rows
  orders: loaded 1000 rows
  order_items: loaded 1783 rows
  tickets: imported 2 from created_tickets.csv
Done.
```
Running it again is safe – it will not duplicate anything.

## 7. Start the app

```bash
uvicorn backend.main:app --reload
```

Leave this terminal open. Open your browser at **http://localhost:8000**. The bottom-left of the page should say **"Server connected"**. To stop the app, click in the terminal and press **Ctrl + C**.

## 8. Try each feature (quick test)

1. **Dashboard** – should show 1000 orders, 300 customers.
2. **Order Lookup** – use order `69520867`. Choose *Delivery pincode* and enter `160017` → order details appear. A wrong value is rejected (after 2 wrong tries the order locks for 15 minutes).
3. **Support Tickets** – create a ticket with customer `C100124` and order `69520867`, search for it, and change its status in the table.
4. **AI Chatbot** – ask "How long do refunds take?" and "Do you sell pizza?" (the second offers to raise a ticket).
5. **Voice Support** – needs the Gnani key and package (Steps 3 and 5). Click the microphone, allow microphone access in the browser, speak a question, and it answers aloud.

---

## Common problems

| Message / symptom | Fix |
|---|---|
| `python is not recognized` | Reinstall Python and tick "Add Python to PATH", then reopen VS Code |
| `running scripts is disabled` when activating | Use a **Command Prompt** terminal instead of PowerShell |
| `Data source name not found` / `driver not found` | `DB_DRIVER` in `.env` doesn't match the installed driver (17 vs 18) |
| `Login timeout expired` / `server not found` | `DB_SERVER` is wrong, or the SQL Server service isn't running (Windows → Services → "SQL Server (SQLEXPRESS)" → Start) |
| `Cannot open database "ZentroMart"` | Step 4 was skipped – create the database |
| `Login failed for user` | Leave `DB_USER`/`DB_PASSWORD` empty to use Windows login |
| `certificate verify failed` | Make sure `DB_TRUST_SERVER_CERT=true` in `.env` |
| `Address already in use` (port 8000) | Close the other terminal running the app, or use `uvicorn backend.main:app --port 8001` and open `localhost:8001` |
| Page says "Server offline" | The `uvicorn` command isn't running – repeat Step 7 |
| Voice page says "GNANI_API_KEY" missing | Add the key to `.env`, then stop (Ctrl+C) and restart the app |
| Voice page says the Gnani package is not installed | Install it (Step 3), restart the app |
| Browser can't use the microphone | Open the site as `http://localhost:8000` (not an IP address) and click **Allow** |

## Where to read more

- `README_FULLSTACK.md` – project structure and what each file does.
- http://localhost:8000/docs – interactive list of every API (while the app is running).
- Original capstone docs: `README.md`, `DATA_DICTIONARY.md`.
