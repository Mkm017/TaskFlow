import time
import httpx

# API URL with a trailing slash to match FastAPI routing and avoid static folder shadowing
API_URL = "http://127.0.0.1:8000/api/v1/tasks/"

def run_simulation():
    print("==================================================")
    print("Starting Taskforce User Traffic & Incident Simulator")
    print("==================================================")
    
    # Initialize HTTP client
    client = httpx.Client()
    
    # ----------------------------------------------------
    # STEP 0: Trigger BUG 4 (ZeroDivisionError)
    # Check stats when database is empty (or might be empty)
    # ----------------------------------------------------
    print("\n[Step 0] Requesting stats on potential empty DB (Check Bug 4)...")
    try:
        response = client.get(f"{API_URL}stats")
        if response.status_code == 500:
            print("   [BUG TRIGGERED] Bug 4 triggered successfully (ZeroDivisionError on empty DB)")
            print(f"   Status Code: {response.status_code}, Response: {response.text}")
        else:
            print(f"   Stats loaded: {response.text} (DB might not be empty)")
    except Exception as e:
        print(f"   [ERROR] Connection error: {e}")

    # ----------------------------------------------------
    # STEP 1: Normal Operations (Success paths)
    # ----------------------------------------------------
    print("\n[Step 1] Creating a series of tasks (Normal behaviour)...")
    created_ids = []
    tasks_to_create = [
        {"title": "Deploy staging server", "description": "Configure cloud instance and domain DNS settings.", "priority": "high", "due_date": "2026-06-25"},
        {"title": "Implement auth middleware", "description": "Verify token expiration and JWT signature verification.", "priority": "high"},
        {"title": "Design project schema", "description": "Draft relations for user preferences, tasks and histories.", "priority": "medium", "due_date": "2026-07-01", "metadata": {"category": "database"}},
        {"title": "Write unit tests", "description": "Cover API router paths and model constraints.", "priority": "low", "metadata": {"category": "testing"}},
    ]
    
    for i, t in enumerate(tasks_to_create):
        try:
            response = client.post(API_URL, json=t)
            if response.status_code == 201:
                task = response.json()
                created_ids.append(task["id"])
                print(f"   Created task {i+1}: '{task['title']}' (ID: {task['id']})")
            else:
                print(f"   [ERROR] Failed to create task {i+1}: {response.text}")
        except Exception as e:
            print(f"   [ERROR] Request failed: {e}")
            
    # ----------------------------------------------------
    # STEP 2: Update Task (Success path)
    # ----------------------------------------------------
    if created_ids:
        print(f"\n[Step 2] Modifying task status (ID: {created_ids[0]})...")
        try:
            update_payload = {"is_completed": True}
            response = client.put(f"{API_URL}{created_ids[0]}", json=update_payload)
            if response.status_code == 200:
                print(f"   Updated task {created_ids[0]} status to completed.")
            else:
                print(f"   [ERROR] Failed to update task: {response.text}")
        except Exception as e:
            print(f"   [ERROR] Request failed: {e}")
            
    # ----------------------------------------------------
    # STEP 3: List Tasks (Success path)
    # ----------------------------------------------------
    print("\n[Step 3] Fetching list of all tasks...")
    try:
        response = client.get(API_URL)
        if response.status_code == 200:
            tasks = response.json()
            print(f"   Successfully retrieved {len(tasks)} tasks.")
        else:
            print(f"   [ERROR] Failed to retrieve task list: {response.text}")
    except Exception as e:
        print(f"   [ERROR] Request failed: {e}")

    # ----------------------------------------------------
    # STEP 4: Trigger BUG 1 (SQLite OperationalError)
    # Fetch tasks sorted by due_date, which triggers due_datetime sort error
    # ----------------------------------------------------
    print("\n[Step 4] Querying list sorted by due_date (Check Bug 1)...")
    try:
        response = client.get(f"{API_URL}?sort_by=due_date")
        if response.status_code == 500:
            print("   [BUG TRIGGERED] Bug 1 triggered successfully (SQLite OperationalError - no such column)")
            print(f"   Status Code: {response.status_code}, Response: {response.text}")
        else:
            print(f"   [ERROR] Bug 1 not triggered. Server returned code {response.status_code}: {response.text}")
    except Exception as e:
        print(f"   [ERROR] Request failed: {e}")

    # ----------------------------------------------------
    # STEP 5: Trigger BUG 2 (NoneType AttributeError)
    # Fetch details of non-existent task ID 9999
    # ----------------------------------------------------
    print("\n[Step 5] Fetching details of non-existent task ID 9999 (Check Bug 2)...")
    try:
        response = client.get(f"{API_URL}9999")
        if response.status_code == 500:
            print("   [BUG TRIGGERED] Bug 2 triggered successfully (AttributeError - NoneType object has no attribute 'title')")
            print(f"   Status Code: {response.status_code}, Response: {response.text}")
        else:
            print(f"   [ERROR] Bug 2 not triggered. Server returned code {response.status_code}: {response.text}")
    except Exception as e:
        print(f"   [ERROR] Request failed: {e}")

    # ----------------------------------------------------
    # STEP 6: Trigger BUG 3 (KeyError)
    # Create task with empty metadata (missing "category" key)
    # ----------------------------------------------------
    print("\n[Step 6] Creating task with empty metadata dictionary (Check Bug 3)...")
    try:
        payload = {
            "title": "Buggy Metadata Task",
            "description": "Trigger KeyError category",
            "priority": "low",
            "metadata": {}  # Omitting 'category' key inside metadata
        }
        response = client.post(API_URL, json=payload)
        if response.status_code == 500:
            print("   [BUG TRIGGERED] Bug 3 triggered successfully (KeyError - 'category')")
            print(f"   Status Code: {response.status_code}, Response: {response.text}")
        else:
            print(f"   [ERROR] Bug 3 not triggered. Server returned code {response.status_code}: {response.text}")
    except Exception as e:
        print(f"   [ERROR] Request failed: {e}")

    # ----------------------------------------------------
    # STEP 7: Fetch Stats (Success Path)
    # ----------------------------------------------------
    print("\n[Step 7] Checking stats after items created (Success path)...")
    try:
        response = client.get(f"{API_URL}stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   Stats loaded: Total={stats['total_count']}, Completed={stats['completed_count']}, Rate={stats['completion_rate']}%")
        else:
            print(f"   [ERROR] Failed to fetch stats: {response.text}")
    except Exception as e:
        print(f"   [ERROR] Request failed: {e}")

    print("\n==================================================")
    print("Traffic Simulation Completed.")
    print("Verify errors & logs inside: logs/application.log")
    print("==================================================")

if __name__ == "__main__":
    run_simulation()
