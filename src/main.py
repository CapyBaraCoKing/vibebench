import argparse
from . import runner, database

def main():
    """
    Main entry point for the VibeBench CLI.
    """
    parser = argparse.ArgumentParser(
        description="VibeBench: The Builder's Proving Ground for AI."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- The 'run' command ---
    run_parser = subparsers.add_parser(
        "run", help="Execute a single Quest run with a specific Loadout."
    )
    run_parser.add_argument(
        "--quest",
        type=str,
        required=True,
        help="The ID of the Quest to run (e.g., 'fizz-buzz')."
    )
    run_parser.add_argument(
        "--loadout",
        type=str,
        required=True,
        help="The ID of the Loadout to use (e.g., 'gpt-4-turbo')."
    )

    # --- The 'init-db' command ---
    init_db_parser = subparsers.add_parser(
        "init-db", help="Initialize or re-initialize the VibeBench database."
    )

    args = parser.parse_args()

    if args.command == "run":
        # For direct CLI runs, we'll need to create the DB record here first
        # This is a bit of a workaround to keep the CLI functional after API changes
        import uuid
        from datetime import datetime, UTC

        run_id = str(uuid.uuid4())
        start_time = datetime.now(UTC)

        conn = database.get_db_connection()
        conn.execute(
            "INSERT INTO runs (id, quest_id, loadout_id, status, started_at) VALUES (?, ?, ?, ?, ?)",
            (run_id, args.quest, args.loadout, "pending", start_time.isoformat()),
        )
        conn.commit()
        conn.close()

        runner.execute_run(args.quest, args.loadout, run_id)

    elif args.command == "init-db":
        print("Initializing database...")
        database.create_tables()

if __name__ == "__main__":
    main()