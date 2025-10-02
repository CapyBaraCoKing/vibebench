#!/bin/bash

# The Quest Runner will execute this script from within a temporary
# directory containing the agent's output.

# Define the expected output file and content
SOLUTION_FILE="solution.txt"
EXPECTED_CONTENT="Hello, World!"

# 1. Check if the solution file exists
if [ ! -f "$SOLUTION_FILE" ]; then
  echo "Validation Error: Output file '$SOLUTION_FILE' not found."
  exit 1
fi

# 2. Check if the content matches exactly
FILE_CONTENT=$(cat "$SOLUTION_FILE")
if [ "$FILE_CONTENT" != "$EXPECTED_CONTENT" ]; then
  echo "Validation Error: Content of '$SOLUTION_FILE' is incorrect."
  echo "Expected: '$EXPECTED_CONTENT'"
  echo "Got: '$FILE_CONTENT'"
  exit 1
fi

# 3. If all checks pass, exit with success
echo "Validation successful!"
exit 0