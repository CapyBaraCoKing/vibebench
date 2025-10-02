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
        # This now calls the actual Quest Runner
        runner.execute_run(args.quest, args.loadout)
    elif args.command == "init-db":
        print("Initializing database...")
        database.create_tables()

if __name__ == "__main__":
    main()