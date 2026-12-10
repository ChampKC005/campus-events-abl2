# Campus Events

College Event Registration and Management System for DBMS Activity Based Learning II at Siddaganga Institute of Technology. Flask reads and writes the local MySQL database `college_event_db`. The project includes fictional sample records, two triggers, two stored procedures and ten reporting queries.

## First-time demo setup

Install Git, Python 3.10 or later, and MySQL Server 8.4 with its `mysql` command-line client on your PATH. Start MySQL using your installation's service controls. On macOS with Homebrew MySQL 8.4, run `brew services start mysql@8.4` if it is stopped.

```text
git clone https://github.com/ChampKC005/campus-events-abl2.git
cd campus-events-abl2
```

### macOS or Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp -n .env.example .env
./database/setup.sh -uroot -p
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
Get-Content database/01_schema.sql,database/03_triggers.sql,database/04_procedures.sql,database/02_sample_data.sql | mysql -uroot -p
```

Use the MySQL administrator account on your own computer. Replace `root` if your account has a different name. MySQL prompts for your password with `-p`. Omit that flag if your local account has an empty password. Run the database setup once. It stops if `college_event_db` already exists.

### Configure and launch

In your local `.env`, set `DB_USER` and `DB_PASSWORD` to match your MySQL account. Keep `DB_SOCKET=` empty for TCP on `127.0.0.1:3306`, which is the provided default. For a socket-only account, set `DB_SOCKET` to the server's socket path. Homebrew on the project Mac uses `/tmp/mysql.sock`.

On macOS or Linux:

```sh
.venv/bin/python -m flask --app app run --host 127.0.0.1 --port 5000
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1 --port 5000
```

Open [Campus Events](http://127.0.0.1:5000/dashboard). If that page already displays Campus Events, the app is already running. If a different app owns port 5000, change the launch command to `--port 5001` and open [Campus Events on port 5001](http://127.0.0.1:5001/dashboard).

The dashboard initially shows 24 students, 9 events, 45 registrations and 12 certificates. For the demo, run Query 6 in SQL Query Explorer. It includes the full Hackathon and the empty Bridge Model Workshop. The local Flask server is intended for a classroom demo on each computer.

## Verify and demonstrate

The [six-topic demo guide](docs/REVISED_DEMO_TOPICS.md) covers simple, nested and correlated queries, triggers, stored procedures and an optional MongoDB shell exercise. MongoDB is only needed for that exercise.

Run `tests/verify.py` with your virtual environment's Python while the database still has its original sample data. The integration test removes its temporary rows and may advance auto-increment counters. For SQL demos in the MySQL terminal, run `SOURCE database/06_verification.sql;` from the repository root using a client session started with `--force`. The demo rolls back its writes and deliberately raises three errors.

- [Project report](docs/ABL2_REPORT.pdf) and [SQL reference](docs/SQL_REFERENCE.pdf)
- [PowerPoint slides](docs/Campus_Events_ABL2.pptx)
- [Demonstration guide](docs/DEMONSTRATION_GUIDE.md) and [viva preparation](docs/VIVA_PREPARATION.md)
- [Faculty rubric checklist](docs/RUBRIC.md) and [captured test results](evidence/tests.txt)
- [Editable diagram generator](diagrams/draw.py), SVGs and high-resolution PNGs in `diagrams/`

The capacity and certificate triggers run on inserts. When editing events, the website checks venue limits and existing registrations. It also preserves attendance after certificate issuance. Terminal edits should follow those rules. Click a data column header to sort ascending. Click it again to sort descending. Tables keep this order through automatic five-second polling. Refresh reloads the page and its form choices.
