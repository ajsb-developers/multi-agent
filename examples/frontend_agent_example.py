"""Example: Using the Frontend agent directly.

This example shows how to use the Frontend agent independently
to generate React/Vite code without a full workflow.
"""

import asyncio
import os
from dotenv import load_dotenv

from src.agents.frontend import FrontendAgent
from src.graph.state import AgentState

load_dotenv()


async def main():
    """Run the frontend agent directly."""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found in environment variables.")
        print("Please set it in your .env file or export it in your shell.")
        return

    # Create frontend agent
    frontend_agent = FrontendAgent()

    # Define the task
    task = """Create a simple counter component in React that:
- Displays a count starting at 0
- Has buttons to increment and decrement the count
- Has a reset button
- Uses modern React hooks
- Includes proper styling with CSS"""

    # Prepare state
    state: AgentState = {
        "messages": [],
        "task": task,
        "research_data": "",
        "final_output": "",
        "database_schema": "",
        "backend_code": "",
        "frontend_code": "",
        "output_path": "",
        "database_output_path": "",
        "backend_output_path": "",
        "project_name": "counter-app",  # Specify project name
        "next_agent": "frontend",
    }

    print("=" * 80)
    print("FRONTEND AGENT - DIRECT USAGE")
    print("=" * 80)
    print(f"\nTask: {task}\n")
    print("Generating frontend code...")
    print("-" * 80)

    # Execute the agent
    result = await frontend_agent.develop(state)

    # Display results
    print("\n" + "=" * 80)
    print("GENERATED FRONTEND CODE")
    print("=" * 80)

    frontend_code = result.get("frontend_code", "")
    if frontend_code:
        print(frontend_code)
    else:
        print("No frontend code generated.")

    # Show output path
    output_path = result.get("output_path", "")
    if output_path:
        print(f"\n\n📂 PROJECT LOCATION")
        print("-" * 80)
        print(f"Files created in: {output_path}")
        print("\nTo run the project:")
        print(f"  cd {output_path}")
        print("  npm install")
        print("  npm run dev")

    print("\n" + "=" * 80)
    print("Code generation completed!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
