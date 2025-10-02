import argparse
import os

def generate_solution(prompt_content: str, output_dir: str):
    """
    Parses the prompt and generates the appropriate solution file(s).
    This is a mock implementation that will be replaced with real AI calls.
    """
    # A simple way to decide which solution to generate.
    # In a real agent, this would involve LLM calls.
    if "Hello, World!" in prompt_content:
        solution_path = os.path.join(output_dir, "solution.txt")
        with open(solution_path, "w") as f:
            f.write("Hello, World!")
        print("Agent generated 'solution.txt' for 'hello-world'.")

    elif "FizzBuzz" in prompt_content:
        solution_path = os.path.join(output_dir, "solution.py")
        solution_code = """
for i in range(1, 101):
    if i % 15 == 0:
        print("FizzBuzz")
    elif i % 3 == 0:
        print("Fizz")
    elif i % 5 == 0:
        print("Buzz")
    else:
        print(i)
"""
        with open(solution_path, "w") as f:
            f.write(solution_code.strip())
        print("Agent generated 'solution.py' for 'fizz-buzz'.")
    else:
        print("Agent Warning: Could not determine which solution to generate from prompt.")


def main():
    """
    Entry point for the reference agent.
    It reads a prompt file and writes a solution to the output directory.
    """
    parser = argparse.ArgumentParser(description="VibeBench Reference Agent")
    parser.add_argument(
        "--prompt",
        type=str,
        required=True,
        help="Path to the file containing the quest prompt."
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        required=True,
        help="Directory where the agent should write its solution files."
    )
    args = parser.parse_args()

    if not os.path.exists(args.prompt):
        print(f"Error: Prompt file not found at '{args.prompt}'")
        exit(1)

    if not os.path.isdir(args.output_dir):
        print(f"Error: Output directory not found at '{args.output_dir}'")
        exit(1)

    with open(args.prompt, 'r') as f:
        prompt_content = f.read()

    generate_solution(prompt_content, args.output_dir)

if __name__ == "__main__":
    main()