import sqlite3
import uuid
from typing import Optional
from datetime import datetime

DB_FILE = "vibebench.db"

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Creates the necessary database tables if they don't already exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # --- Create 'runs' table ---
    # Stores information about a single execution of a Quest with a Loadout.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS runs (
        id TEXT PRIMARY KEY,
        quest_id TEXT NOT NULL,
        loadout_id TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('pending', 'running', 'success', 'failed')),
        started_at TEXT NOT NULL,
        completed_at TEXT
    );
    """)

    # --- Create 'results' table ---
    # Stores the output and metrics of a completed run.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS results (
        run_id TEXT PRIMARY KEY,
        metrics TEXT, -- Stored as a JSON string
        artifacts_path TEXT,
        FOREIGN KEY (run_id) REFERENCES runs (id)
    );
    """)

    conn.commit()
    conn.close()
    print(f"Database tables created successfully in '{DB_FILE}'.")

def create_run(quest_id: str, loadout_id: str) -> str:
    """
    Creates a new run record in the database and returns the new run's ID.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    new_run_id = str(uuid.uuid4())
    started_at = datetime.utcnow().isoformat()

    cursor.execute("""
        INSERT INTO runs (id, quest_id, loadout_id, status, started_at)
        VALUES (?, ?, ?, 'pending', ?)
    """, (new_run_id, quest_id, loadout_id, started_at))

    conn.commit()
    conn.close()

    return new_run_id

def get_run(run_id: str) -> Optional[sqlite3.Row]:
    """
    Retrieves a single run from the database by its ID.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM runs WHERE id = ?", (run_id,))
    run = cursor.fetchone()

    conn.close()
    return run

def main():
    """
    Main function to initialize the database.
    This allows the script to be run directly to set up the DB.
    """
    print("Initializing VibeBench database...")
    create_tables()

if __name__ == "__main__":
    main()