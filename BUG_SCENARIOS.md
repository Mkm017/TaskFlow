# Bug Scenarios Guide (For Evaluator Reference Only)

This guide documents how to trigger and reproduce the exactly 4 intentional runtime bugs in this Task Management demo repository. It is intended for evaluator verification and should **not** be consumed by the autonomous AI.

---

## Bug 1: SQLite/SQLAlchemy OperationalError

### Description
An invalid database column sorting error is triggered when listing tasks sorted by due date.

### Reproduction
* **Endpoint**: `GET /api/v1/tasks/`
* **Query Parameter**: `sort_by=due_date`
* **Example curl Request**:
  ```bash
  curl -X GET "http://127.0.0.1:8000/api/v1/tasks/?sort_by=due_date"
  ```

### Expected Runtime Exception
* **Exception Type**: `sqlalchemy.exc.OperationalError` (or `sqlite3.OperationalError`)
* **Error Message**: `(sqlite3.OperationalError) no such column: tasks.due_datetime`

### Expected Log Behavior
* **Level**: `ERROR`
* **Message**: Contains the details of the request (`GET '/api/v1/tasks/'`) and writes a complete multi-line traceback terminating with `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such column: tasks.due_datetime`.

---

## Bug 2: NoneType AttributeError

### Description
An attribute access exception is triggered when requesting the details of a task ID that does not exist in the database.

### Reproduction
* **Endpoint**: `GET /api/v1/tasks/{task_id}` (where `{task_id}` is a non-existent integer, e.g., `9999`)
* **Example curl Request**:
  ```bash
  curl -X GET "http://127.0.0.1:8000/api/v1/tasks/9999"
  ```

### Expected Runtime Exception
* **Exception Type**: `AttributeError`
* **Error Message**: `'NoneType' object has no attribute 'title'`

### Expected Log Behavior
* **Level**: `ERROR`
* **Message**: Contains details of the request (`GET '/api/v1/tasks/9999'`) and writes a complete traceback containing the lines where it attempts to fetch `.title` on the missing task object in `app/services/task_service.py`.

---

## Bug 3: KeyError Exception

### Description
A key error is triggered during task creation when a custom `metadata` dictionary payload is supplied but does not contain a required categorization key.

### Reproduction
* **Endpoint**: `POST /api/v1/tasks/`
* **Example Payload**:
  ```json
  {
    "title": "Perform server diagnostics",
    "description": "Examine memory allocations.",
    "priority": "low",
    "metadata": {
      "owner": "Mitanshu"
    }
  }
  ```
* **Example curl Request**:
  ```bash
  curl -X POST "http://127.0.0.1:8000/api/v1/tasks/" \
       -H "Content-Type: application/json" \
       -d '{"title": "Perform diagnostics", "metadata": {"owner": "Mitanshu"}}'
  ```

### Expected Runtime Exception
* **Exception Type**: `KeyError`
* **Error Message**: `'category'`

### Expected Log Behavior
* **Level**: `ERROR`
* **Message**: Logs a complete traceback pointing to `app/api/v1/endpoints/tasks.py` where the code attempts to lookup `task_in.metadata["category"]` without safe lookup verification.

---

## Bug 4: ZeroDivisionError

### Description
A divide by zero mathematical error is triggered when generating task completion metrics on an empty database.

### Reproduction
* **Endpoint**: `GET /api/v1/tasks/stats`
* **Pre-condition**: Ensure the database is completely empty (no tasks created, or all tasks deleted). You can empty the database using the Web UI Developer Control Panel or by running a script/removing the `tasks.db` SQLite file.
* **Example curl Request**:
  ```bash
  curl -X GET "http://127.0.0.1:8000/api/v1/tasks/stats"
  ```

### Expected Runtime Exception
* **Exception Type**: `ZeroDivisionError`
* **Error Message**: `division by zero`

### Expected Log Behavior
* **Level**: `ERROR`
* **Message**: Logs a complete traceback pointing to `app/services/task_service.py` where the service attempts to calculate `completion_rate = completed_count / total_count` without checking if `total_count` is `0`.
