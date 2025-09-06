import argparse
import sys
import traceback

from agent.graph import agent  # Import the compiled LangGraph agent


def main():
    """
    Entry point for running the AI-powered engineering project planner.
    - Accepts user prompt for project description.
    - Passes prompt into LangGraph agent pipeline (Planner → Architect → Coder).
    - Prints the final structured state including generated files and task progress.
    """
    # Set up command-line arguments
    parser = argparse.ArgumentParser(description="Run engineering project planner")
    parser.add_argument(
        "--recursion-limit", "-r",
        type=int,
        default=100,
        help="Recursion limit for processing (default: 100)"
    )

    args = parser.parse_args()

    try:
        # Prompt user for a project idea
        user_prompt = input("Enter your project prompt: ")

        # Invoke the agent pipeline with the user prompt
        result = agent.invoke(
            {"user_prompt": user_prompt},
            {"recursion_limit": args.recursion_limit}  # Controls loop depth for coder agent
        )

        # Output the final state (plan, tasks, generated files)
        print("Final State:", result)

    except KeyboardInterrupt:
        # Gracefully handle user cancelation (Ctrl+C)
        print("\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        # Print full traceback for debugging and exit with error code
        traceback.print_exc()
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


# Run the main function when executed as a script
if __name__ == "__main__":
    main()

#DevArchitect: Intelligent Multi-Agent Coding and Project Orchestration