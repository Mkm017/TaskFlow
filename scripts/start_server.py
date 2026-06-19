import os
import sys
import uvicorn

# Ensure the root directory is on the python search path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    print("Starting Task Manager API server on http://127.0.0.1:8000...")
    # Run uvicorn on localhost, port 8000
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
