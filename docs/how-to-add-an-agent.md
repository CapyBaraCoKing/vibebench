# How to Add a Custom Agent to VibeBench

VibeBench is designed to be language-agnostic, meaning you can benchmark an agent written in any programming language (Python, Node.js, Go, Rust, or even a compiled binary) as long as it adheres to a simple file-based contract.

## The Agent Contract

The "Harness" (the VibeBench runner) doesn't care what your agent does internally. It only cares about how it receives its instructions and where it places its output.

An agent must be an **executable script or binary** that accepts two command-line arguments:

1.  `--prompt <path>`: The absolute path to a text file containing the prompt for the quest. Your agent must read this file to get its instructions.
2.  `--output-dir <path>`: The absolute path to an empty, temporary directory. Your agent must write all of its output files (e.g., `solution.py`, `output.txt`) into this directory.

The Harness will call your agent like this:
```sh
/path/to/your/agent --prompt /tmp/vibebench_xyz/prompt.txt --output-dir /tmp/vibebench_xyz/
```

Your agent must exit with a status code of `0` on success. A non-zero exit code will be treated as a failure of the agent itself (not a failure of the quest validation).

## Example: A Simple Python Agent

Here is the reference agent used in VibeBench, which demonstrates the contract perfectly.

**File:** `src/agent.py` (for reference)
```python
import argparse
import os

def generate_solution(prompt_content: str, output_dir: str):
    # In a real agent, you would parse the prompt and
    # call an LLM API here.
    if "FizzBuzz" in prompt_content:
        solution_path = os.path.join(output_dir, "solution.py")
        # ... (code to write FizzBuzz solution) ...
        with open(solution_path, "w") as f:
            f.write("# FizzBuzz implementation...")
        print("Agent generated 'solution.py'.")
    else:
        # ... handle other prompts ...
        pass

def main():
    parser = argparse.ArgumentParser(description="VibeBench Custom Agent")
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

    with open(args.prompt, 'r') as f:
        prompt_content = f.read()

    generate_solution(prompt_content, args.output_dir)

if __name__ == "__main__":
    main()
```

## Creating a Loadout for Your Agent

Once you have your agent script, you need to create a "Loadout" to tell VibeBench how to run it. Loadouts are simple JSON files stored in the `loadouts/` directory.

1.  **Create a Loadout File:**
    Create a file like `loadouts/my-custom-agent.json`. The filename will be the loadout's ID.

2.  **Configure the Loadout:**
    The key part is the `"agent_script"` property in the `config` object. This should be the path to your executable agent, relative to the project root.

    **File:** `loadouts/my-custom-agent.json`
    ```json
    {
      "title": "My Custom Agent (Node.js)",
      "config": {
        "model": "custom-logic",
        "agent_script": "path/to/my/agent.js"
      }
    }
    ```

    If your agent isn't directly executable (e.g., a `.js` or `.ts` file), you'll need a small wrapper script to run it.

    **Example Wrapper (`run_js_agent.sh`):**
    ```bash
    #!/bin/bash
    # This script runs the Node.js agent, forwarding the arguments.
    node /path/to/my/agent.js "$@"
    ```
    Make it executable (`chmod +x run_js_agent.sh`) and point to it in your loadout:
    ```json
    {
      "config": {
        "agent_script": "run_js_agent.sh"
      }
    }
    ```

That's it! Your custom agent is now ready to be selected and benchmarked in VibeBench.