#!/bin/bash

# The Quest Runner will execute this script from within a temporary
# directory containing the agent's output.

SOLUTION_FILE="solution.py"
OUTPUT_LOG="output.log"
EXPECTED_LOG="expected.log"

# 1. Check if the solution file exists
if [ ! -f "$SOLUTION_FILE" ]; then
  echo "Validation Error: Output file '$SOLUTION_FILE' not found."
  exit 1
fi

# 2. Generate the expected FizzBuzz output
for i in {1..100}; do
  if (( i % 15 == 0 )); then
    echo "FizzBuzz"
  elif (( i % 3 == 0 )); then
    echo "Fizz"
  elif (( i % 5 == 0 )); then
    echo "Buzz"
  else
    echo "$i"
  fi
done > "$EXPECTED_LOG"

# 3. Execute the agent's script and capture its output
python3 "$SOLUTION_FILE" > "$OUTPUT_LOG"
if [ $? -ne 0 ]; then
  echo "Validation Error: The script '$SOLUTION_FILE' failed to execute or returned a non-zero exit code."
  rm "$EXPECTED_LOG" "$OUTPUT_LOG"
  exit 1
fi

# 4. Compare the actual output with the expected output
diff_output=$(diff "$EXPECTED_LOG" "$OUTPUT_LOG")
if [ -n "$diff_output" ]; then
  echo "Validation Error: The output of '$SOLUTION_FILE' is incorrect."
  echo "--- DIFF ---"
  echo "$diff_output"
  echo "------------"
  rm "$EXPECTED_LOG" "$OUTPUT_LOG"
  exit 1
fi

# 5. If all checks pass, clean up and exit with success
echo "Validation successful!"
rm "$EXPECTED_LOG" "$OUTPUT_LOG"
exit 0