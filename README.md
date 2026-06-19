# TaskFlow (AutoHeal AI Target Application)

A realistic Task Management REST API featuring a simple, clean, and professional SaaS-style frontend with Light and Dark modes, automated tests, a usage simulation script, and exactly 4 intentional runtime bugs.

This repository serves as a target validation environment for autonomous incident resolution systems like **AutoHeal AI**.

## Features

- **Backend**: Python 3.12, FastAPI, SQLite (SQLAlchemy), standard logging to `logs/application.log`.
- **Frontend**: Clean single-page professional dashboard featuring light/dark mode, real-time statistics, progress tracking, and full task CRUD capabilities.
- **Convenience scripts**: Launch server, run automated tests, and simulate multi-user traffic (which triggers bugs).
- **Tests**: Comprehensive pytest test suite checking CRUD paths and bug behavior.

---

## Setup & Installation

This project utilizes `uv` for python package management.

### Prerequisite: Install uv

If you do not have `uv` installed, run:
```bash
pip install uv
```
Or follow the [official installation instructions](https://github.com/astral-sh/uv).

### Initialize Virtual Environment & Install Dependencies

Run the following command to create a virtual environment and sync dependencies:
```bash
uv sync
```

---

## Running the Application

To start the FastAPI web server, run:
```bash
python scripts/start_server.py
```
This launches the application on **`http://127.0.0.1:8000`**. You can open this URL in any modern browser to interact with the TaskFlow Web UI.

---

## Simulating Traffic & Triggering Bugs

To run a script that simulates realistic user activity and triggers the 4 intentional bugs:
```bash
python scripts/simulate_usage.py
```
This script will execute CRUD operations, trigger API exceptions, and verify that the application continues running. It writes full tracebacks and standard event logs directly to the log file.

---

## Running Tests

To run the automated test suite:
```bash
python scripts/run_tests.py
```
*(Initially, tests associated with the 4 intentional bugs will fail. Once AutoHeal AI resolves the issues, all tests should pass successfully.)*

---

## Log Output

All application activities, requests, and unhandled runtime exceptions are logged into:
```text
logs/application.log
```
This is the file monitored by AutoHeal AI to detect issues, extract stack traces, and trigger resolution workflows.
