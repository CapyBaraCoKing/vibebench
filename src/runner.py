import os
import subprocess
import tempfile
import shutil
import time
import json
import uuid
from datetime import datetime, UTC

from . import database

def _execute_agent(prompt_path: str, output_dir: str, agent_script_path: str):
    """
    Executes an agent script as a separate process.
    """
    print(f"Executing agent '{agent_script_path}'...")

    agent_command = [
        "python3",
        agent_script_path,
        "--prompt",
        prompt_path,
        "--output-dir",
        output_dir,
    ]

    process = subprocess.run(
        agent_command,
        capture_output=True,
        text=True,
    )

    if process.returncode != 0:
        print("--- AGENT STDOUT ---")
        print(process.stdout)
        print("--- AGENT STDERR ---")
        print(process.stderr)
        raise RuntimeError(f"Agent script '{agent_script_path}' failed with exit code {process.returncode}")

    print("Agent execution successful.")
    print(process.stdout)


def execute_run(quest_id: str, loadout_id: str, run_id: str):
    """
    Executes a full quest run in an isolated environment.
    """
    start_time = datetime.now(UTC)
    print(f"[{run_id}] Starting run for Quest '{quest_id}' with Loadout '{loadout_id}'...")

    conn = database.get_db_connection()
    # The 'run' record is now created by the API, so we just update its status
    conn.execute(
        "UPDATE runs SET status = ? WHERE id = ?",
        ("running", run_id),
    )
    conn.commit()

    quest_dir = os.path.join("quests", quest_id)
    if not os.path.isdir(quest_dir):
        print(f"Error: Quest directory not found at '{quest_dir}'")
        conn.execute("UPDATE runs SET status = ?, completed_at = ? WHERE id = ?", ("failed", datetime.now(UTC).isoformat(), run_id))
        conn.commit()
        conn.close()
        return

    run_dir = tempfile.mkdtemp(prefix=f"vibebench_{quest_id}_")
    print(f"[{run_id}] Created temporary run directory: {run_dir}")

    try:
        prompt_path = os.path.join(quest_dir, "prompt.txt")

        # In a real scenario, the loadout config would specify the agent script.
        # For now, we hardcode the reference agent.
        agent_script_path = os.path.abspath("src/agent.py")
        _execute_agent(prompt_path, run_dir, agent_script_path)

        validate_script_path = os.path.join(quest_dir, "validate.sh")
        if not os.path.exists(validate_script_path):
             raise FileNotFoundError(f"`validate.sh` not found in {quest_dir}!")

        os.chmod(validate_script_path, 0o755)
        abs_validate_path = os.path.abspath(validate_script_path)

        print(f"[{run_id}] Executing validation script...")
        process = subprocess.run(
            [abs_validate_path],
            cwd=run_dir,
            capture_output=True,
            text=True,
            shell=True,
        )

        end_time = datetime.now(UTC)
        execution_ms = int((end_time - start_time).total_seconds() * 1000)

        if process.returncode == 0:
            status = "success"
            print(f"[{run_id}] Validation successful.")
        else:
            status = "failed"
            print(f"[{run_id}] Validation failed.")
            print("--- VALIDATOR STDOUT ---")
            print(process.stdout)
            print("--- VALIDATOR STDERR ---")
            print(process.stderr)

        metrics = {"execution_ms": execution_ms, "validator_exit_code": process.returncode}

        conn.execute("INSERT INTO results (run_id, metrics, artifacts_path) VALUES (?, ?, ?)", (run_id, json.dumps(metrics), run_dir))
        conn.execute("UPDATE runs SET status = ?, completed_at = ? WHERE id = ?", (status, end_time.isoformat(), run_id))
        conn.commit()
        print(f"[{run_id}] Run finished with status: {status}. Results saved.")

    except Exception as e:
        end_time = datetime.now(UTC)
        print(f"[{run_id}] An unexpected error occurred: {e}")
        conn.execute("UPDATE runs SET status = ?, completed_at = ? WHERE id = ?", ("failed", end_time.isoformat(), run_id))
        conn.commit()
    finally:
        conn.close()

def main():
    """For direct testing of the runner."""
    import uuid
    from datetime import datetime, UTC

    print("--- Testing Quest Runner with External Agent ---")

    if os.path.exists(database.DB_FILE):
        os.remove(database.DB_FILE)
    database.create_tables()

    conn = database.get_db_connection()

    # --- Run 'hello-world' ---
    print("\n--- Running 'hello-world' Quest ---")
    hw_run_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO runs (id, quest_id, loadout_id, status, started_at) VALUES (?, ?, ?, ?, ?)",
        (hw_run_id, "hello-world", "mock-loadout", "pending", datetime.now(UTC).isoformat()),
    )
    conn.commit()
    execute_run("hello-world", "mock-loadout", hw_run_id)

    # --- Run 'fizz-buzz' ---
    print("\n--- Running 'fizz-buzz' Quest ---")
    fb_run_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO runs (id, quest_id, loadout_id, status, started_at) VALUES (?, ?, ?, ?, ?)",
        (fb_run_id, "fizz-buzz", "mock-loadout", "pending", datetime.now(UTC).isoformat()),
    )
    conn.commit()
    execute_run("fizz-buzz", "mock-loadout", fb_run_id)

    conn.close()

if __name__ == "__main__":
    main()