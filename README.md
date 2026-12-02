# UniManage — Python Edition

A standalone university management system with a Tkinter desktop interface and SQLite database. Designed as a local academic administration and GitHub portfolio project.

## Features

- Dashboard with student, faculty, course, enrollment, attendance and fee counts.
- Create, read, update, delete and search records in six management modules.
- Student and faculty profiles, course assignments and semester-based enrollments.
- Marks, automatic letter grades, attendance history and attendance percentage.
- Fee tracking in whole PKR, paid amounts and outstanding balances.
- Academic and financial reports, CSV exports, parameterized SQL and relational constraints.
- Persistent local storage with no external server or paid dependencies.

## Install and run (Kali Linux / Debian)

```bash
sudo apt update
sudo apt install python3 python3-tk
python3 app.py
```

Run the commands from the project directory after extracting the ZIP. Python 3.10+ recommended, with a working graphical desktop and SQLite 3.38+ recommended. On Windows, install Python from python.org with Tcl/Tk support, then run `python app.py`.

The app creates `university.db` automatically next to `app.py`. To select a separate database, run `python3 app.py --db demo.db`.

## Example workflow

1. Add a student: roll number CS-001, name Demo Student, department Computing, semester 3.
2. Add faculty: staff number F-001, name Demo Faculty, department Computing.
3. Add course: code CS101, title Programming, credits 3, faculty ID from the faculty table.
4. Add enrollment using the student and course IDs, term Fall 2026 and marks 88.
5. Add attendance using the enrollment ID, date 2026-12-01 and status Present.
6. Add fees using the student ID, term Fall 2026, total 25000 and paid 10000.
7. View the academic report (grade A) and fee report (outstanding PKR 15000).

IDs are generated automatically. Search any displayed field. Double-click an existing record to edit it. Export CSV saves the currently displayed results. Related records must be removed first before deleting a referenced student, course or enrollment.

## Example grading and attendance rules

| Marks | Grade |
| --- | --- |
| 85–100 | A |
| 75–<85 | B |
| 65–<75 | C |
| 50–<65 | D |
| Below 50 | F |
| Unentered | Pending |

Present and Late count toward attendance; Excused is excluded from the denominator. A percentage is blank if there are no non-excused sessions. These are example policies, not the official policies of a particular university.

## Project structure

```text
app.py                 Tkinter desktop UI
 database.py            Data access and validation
 schema.sql             Tables, constraints and report views
 tests/test_database.py Unit tests
 .github/workflows/     Continuous integration
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Four automated database tests cover CRUD, searching, report calculations, relational integrity, input constraints and parameterized queries. GUI startup and navigation were smoke-tested under a virtual Linux display; full interactive UI testing has not been performed.

## Security and limitations

This is a single-operator local prototype, not production student-information software. It has no login, role-based access, encryption at rest, network access or audit trail. Use fictional records in demonstrations. Protect your database using operating-system permissions; do not commit real student data or CSV exports. Back up the database while the app is closed. The `.gitignore` excludes common local database and export formats.

## Publish to GitHub

After reviewing the source and checking `git status`, run from this project directory (with Git and GitHub CLI installed):

```bash
gh auth login
git init -b main
git add .
git commit -m "Initial Python university management system"
gh repo create university-management-python --public --source=. --remote=origin --push
```

Choose your own software license before distributing it as open source. This package does not assign a license on your behalf.
