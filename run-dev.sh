#!/bin/bash

# This script launches the full VibeBench development environment,
# including the backend API and the frontend UI.

echo "--- Starting VibeBench Development Environment ---"

# Exit immediately if a command exits with a non-zero status.
set -e

# Function to clean up background processes on exit
cleanup() {
    echo "\n--- Shutting down development environment ---"
    # Kill all child processes of this script
    pkill -P $$
}

# Trap the EXIT signal to run the cleanup function
trap cleanup EXIT

# 1. Initialize the database
# This ensures the DB is ready before the API starts.
echo "[1/3] Initializing the database..."
python3 -m src.main init-db

# 2. Start the Backend API Server
echo "[2/3] Starting the Harness API server on http://127.0.0.1:8000..."
uvicorn src.api:app --reload &
API_PID=$!

# 3. Start the Frontend Dev Server
echo "[3/3] Starting the Frontend UI on http://localhost:5173..."
# The -- --host flag is added to make the server accessible from outside the container if needed
npm --prefix ./frontend run dev -- --host &
FRONTEND_PID=$!

echo "\n--- VibeBench is running! ---"
echo "Backend API available at http://127.0.0.1:8000"
echo "Frontend UI available at http://localhost:5173"
echo "Press Ctrl+C to shut down."

# Wait for either process to exit. The trap will handle cleanup.
wait $API_PID $FRONTEND_PID