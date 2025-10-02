#!/bin/bash

# This script provides a one-command setup and test run for VibeBench development.
# It ensures the environment is clean and the core loop is functional.

echo "--- VibeBench Dev Setup & Test ---"

# Exit immediately if a command exits with a non-zero status.
set -e

# 1. Initialize the database
# This ensures we have a fresh start for every run.
echo "\n[STEP 1/2] Initializing the database..."
python3 -m src.main init-db

# 2. Execute a test run using the CLI
# This performs an end-to-end test of the core engine.
echo "\n[STEP 2/2] Running the 'fizz-buzz' quest..."
python3 -m src.main run --quest fizz-buzz --loadout mock-loadout

echo "\n--- Dev setup and test run complete! ---"
echo "The core engine appears to be working correctly."