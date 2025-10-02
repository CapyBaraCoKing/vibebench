#!/bin/bash

# This script provides a one-command startup for VibeBench development.
# It initializes the database and launches the Harness API server.

echo "--- VibeBench Dev Startup ---"

# Exit immediately if a command exits with a non-zero status.
set -e

# 1. Start the VibeBench Harness API
# The main script now handles database initialization and starts the server.
echo "\n[STEP 1/1] Launching the Harness API..."
python3 -m src.main

echo "\n--- VibeBench Harness API is running ---"
echo "Access the API at http://localhost:8000"
echo "API documentation is available at http://localhost:8000/docs"