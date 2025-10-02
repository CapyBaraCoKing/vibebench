from fastapi import FastAPI

app = FastAPI(
    title="VibeBench Harness API",
    description="The Builder's Proving Ground for AI.",
    version="0.1.0",
)

import os
import json
from typing import List
from fastapi import BackgroundTasks
from . import database, runner
from .schemas import Quest, Run, RunCreate

QUESTS_DIR = "quests"

@app.get("/")
def read_root():
    """
    A welcoming endpoint to verify the API is running.
    """
    return {"message": "Welcome to the VibeBench Harness API!"}


@app.get("/quests", response_model=List[Quest])
def list_quests():
    """
    Lists all available Quests by scanning the 'quests' directory.
    """
    quests = []
    if not os.path.exists(QUESTS_DIR):
        return []

    for quest_id in os.listdir(QUESTS_DIR):
        quest_path = os.path.join(QUESTS_DIR, quest_id)
        if os.path.isdir(quest_path):
            manifest_path = os.path.join(quest_path, "quest.json")
            if os.path.exists(manifest_path):
                try:
                    with open(manifest_path, "r") as f:
                        manifest_data = json.load(f)
                        # Add the quest_id from the directory name
                        quest = Quest(
                            id=quest_id,
                            title=manifest_data.get("title", "Untitled Quest"),
                            description=manifest_data.get("description", "")
                        )
                        quests.append(quest)
                except json.JSONDecodeError:
                    # Handle cases with malformed JSON
                    print(f"Warning: Could not decode JSON for quest '{quest_id}'")
                    continue
    return quests


@app.post("/runs", response_model=Run, status_code=202)
def create_and_run_quest(run_create: RunCreate, background_tasks: BackgroundTasks):
    """
    Creates a new Run, schedules it for execution, and returns the run details.
    """
    # This is a placeholder for the actual runner logic.
    # We'll update the runner to accept a run_id and update its status.
    def placeholder_runner(run_id: str, quest_id: str, loadout_id: str):
        print(f"Executing run {run_id} for quest '{quest_id}' with loadout '{loadout_id}'...")
        # In the future, this will call the real runner.
        runner.execute_run(quest_id, loadout_id)

    # Create a new run in the database
    new_run_id = database.create_run(
        quest_id=run_create.quest_id,
        loadout_id=run_create.loadout_id
    )

    # Schedule the placeholder runner in the background
    background_tasks.add_task(
        placeholder_runner,
        new_run_id,
        run_create.quest_id,
        run_create.loadout_id
    )

    # For now, we manually construct the response.
    # The next step will involve creating a get_run function.
    from datetime import datetime
    new_run = Run(
        id=new_run_id,
        quest_id=run_create.quest_id,
        loadout_id=run_create.loadout_id,
        status="pending",
        started_at=datetime.utcnow(),
        completed_at=None
    )

    return new_run


@app.get("/runs/{run_id}", response_model=Run)
def get_run_status(run_id: str):
    """
    Retrieves the status and details of a specific run.
    """
    db_run = database.get_run(run_id)
    if db_run is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Run not found")

    # The database returns a Row object, which can be converted to a dict
    # and then passed to the Pydantic model for validation and serialization.
    return Run.model_validate(dict(db_run))