# Job Application Tracker (CLI)

A command-line tool to track job applications, interview rounds, and follow-ups — built with **Python** and **MySQL**.

Created as a personal project while job-hunting after completing a Python Full Stack Development course, applying SQL (JOINs, GROUP BY, HAVING, LIKE, IN, BETWEEN) and Python (OOP, exception handling, mysql-connector) together in one real tool.

---

## Features

- Add companies and applications
- Log interview rounds per application
- Update application status (applied / interviewing / offer / rejected / ghosted)
- View the full pipeline (company + application + interview round count) using JOINs
- Auto-flag **stale applications** — no response in 14+ days — using `GROUP BY` + `HAVING`
- Find companies with 2+ rejected interview rounds
- Search applications by company name (`LIKE`)
- Filter applications by status (`IN`)
- View applications within a date range (`BETWEEN`)
- Quick status summary (count per status)

---

## Tech Stack

- **Python 3** — CLI, OOP (`Company`, `Application`, `InterviewRound` classes)
- **MySQL** — via `mysql-connector-python`
- Core SQL concepts used: `JOIN` (INNER + LEFT), `GROUP BY`, `HAVING`, `LIKE`, `IN`, `BETWEEN`, `ORDER BY`, `COUNT()`, `DATEDIFF()`

---

## Project Structure

```
job_tracker/
├── db.py       # MySQL connection, table creation, query runner (try/except/finally)
├── models.py   # OOP classes: Company, Application, InterviewRound
├── queries.py  # Reporting queries: JOINs, HAVING, LIKE, IN, BETWEEN
└── cli.py      # Menu-driven interface tying everything together
```

---

## Setup

### 1. Prerequisites
- Python 3.10+
- MySQL Server (e.g. via XAMPP) running on `localhost:3306`
- `mysql-connector-python` installed:
  ```bash
  pip install mysql-connector-python
  ```

### 2. Create the database
```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS job_tracker;"
```

### 3. Configure credentials
In `db.py`, update `DB_CONFIG` with your MySQL username/password:
```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password_here",
    "database": "job_tracker"
}
```

### 4. Create the tables
```bash
python db.py
```
You should see: `Tables created successfully (or already existed).`

### 5. Run the tracker
```bash
python cli.py
```

---

## Usage Flow

Follow this order the first time you use it:

1. **Option 1** — Add a company
2. **Option 2** — Add an application (you'll be shown company IDs to pick from)
3. **Option 3** — Log an interview round for that application (optional)
4. **Option 4** — Update the application's status as things progress
5. **Option 5** — View the full pipeline anytime
6. **Option 6** — Check for stale applications (no movement in 14+ days)

---

## Example: Full Pipeline Output

```
Company             Role                     Status         Applied     Rounds
-------------------------------------------------------------------------------
Infosys             Python Developer         interviewing   2026-07-10  2
TCS                 Backend Intern           applied        2026-07-15  0
```

---

## Future Improvements

- Export pipeline to JSON/CSV
- Pandas + Matplotlib dashboard (applications by status, response rate over time)
- Email/desktop reminder for stale applications
- Migrate to Django + React for a full web version

---

## Author

Daniya Muhammed
GitHub: [daniyamuhammedp](https://github.com/daniyamuhammedp)
