import os
import json
import uuid
from datetime import datetime, UTC
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import sqlite3

from . import runner, database

# --- Pydantic Models for API data shapes ---

class Quest(BaseModel):
    id: str
    title: str
    description: str

class RunRequest(BaseModel):
    quest_id: str
    loadout_id: str

class Run(BaseModel):
    id: str
    quest_id: str
    loadout_id: str
    status: str
    started_at: str
    completed_at: Optional[str] = None

class Result(BaseModel):
    run_id: str
    metrics: Dict[str, Any]
    artifacts_path: Optional[str] = None

class RunResult(BaseModel):
    run: Run
    result: Optional[Result] = None


# --- API Application ---

app = FastAPI(
    title="VibeBench Harness API",
    description="The central orchestrator for running AI benchmarks.",
)

def get_available_quests() -> List[Quest]:
    """Scans the 'quests' directory to find all available quests."""
    quests = []
    quests_dir = "quests"
    if not os.path.isdir(quests_dir):
        return []

    for quest_id in os.listdir(quests_dir):
        quest_path = os.path.join(quests_dir, quest_id)
        manifest_path = os.path.join(quest_path, "quest.json")
        if os.path.isdir(quest_path) and os.path.exists(manifest_path):
            try:
                with open(manifest_path, "r") as f:
                    manifest = json.load(f)
                    quests.append(
                        Quest(
                            id=quest_id,
                            title=manifest.get("title", "Untitled Quest"),
                            description=manifest.get("description", ""),
                        )
                    )
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load or parse quest manifest '{manifest_path}': {e}")
    return quests

@app.get("/quests", response_model=List[Quest])
def list_quests():
    """Returns a list of all discoverable quests."""
    return get_available_quests()


@app.get("/quests/{quest_id}/runs", response_model=List[RunResult])
def get_runs_for_quest(quest_id: str):
    """Retrieves all historical runs for a specific quest."""
    conn = database.get_db_connection()
    run_records = conn.execute(
        """
        SELECT r.id, r.quest_id, r.loadout_id, r.status, r.started_at, r.completed_at,
               res.metrics, res.artifacts_path
        FROM runs r
        LEFT JOIN results res ON r.id = res.run_id
        WHERE r.quest_id = ?
        ORDER BY r.started_at DESC
        """,
        (quest_id,),
    ).fetchall()
    conn.close()

    if not run_records:
        return []

    run_results = []
    for record in run_records:
        result_data = None
        if record["metrics"]:
            result_data = Result(
                run_id=record["id"],
                metrics=json.loads(record["metrics"]),
                artifacts_path=record["artifacts_path"]
            )

        run_results.append(
            RunResult(
                run=Run(**record),
                result=result_data
            )
        )
    return run_results

@app.post("/runs", response_model=Run, status_code=202)
def create_run(run_request: RunRequest, background_tasks: BackgroundTasks):
    """
    Creates and starts a new Quest run.
    The actual run is executed in the background.
    """
    run_id = str(uuid.uuid4())
    start_time = datetime.now(UTC)

    run = Run(
        id=run_id,
        quest_id=run_request.quest_id,
        loadout_id=run_request.loadout_id,
        status="pending",
        started_at=start_time.isoformat(),
    )

    conn = database.get_db_connection()
    conn.execute(
        "INSERT INTO runs (id, quest_id, loadout_id, status, started_at) VALUES (?, ?, ?, ?, ?)",
        (run.id, run.quest_id, run.loadout_id, run.status, run.started_at),
    )
    conn.commit()
    conn.close()

    background_tasks.add_task(runner.execute_run, run.quest_id, run.loadout_id, run.id)

    return run


@app.get("/runs/{run_id}", response_model=RunResult)
def get_run(run_id: str):
    """Retrieves the status and result of a specific run."""
    conn = database.get_db_connection()
    run_record = conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()

    if not run_record:
        raise HTTPException(status_code=404, detail="Run not found")

    result_record = conn.execute("SELECT * FROM results WHERE run_id = ?", (run_id,)).fetchone()
    conn.close()

    result_data = None
    if result_record:
        result_data = Result(
            run_id=result_record["run_id"],
            metrics=json.loads(result_record["metrics"]),
            artifacts_path=result_record["artifacts_path"]
        )

    return RunResult(run=Run(**run_record), result=result_data)


# Add a root endpoint for basic health checks
@app.get("/")
def read_root():
    return {"message": "VibeBench Harness API is running."}