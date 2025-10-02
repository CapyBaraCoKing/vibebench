import uvicorn
from .api import app
from . import database

def main():
    """
    Main entry point for VibeBench.
    Initializes the database and starts the Harness API server.
    """
    # --- Initialize Database ---
    # Ensures the database and tables are created before the API starts.
    print("Initializing database...")
    database.create_tables()

    # --- Start Harness API ---
    # The API provides endpoints to manage and monitor Quests and Runs.
    print("Starting VibeBench Harness API...")
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()