"""Example: Frontend development workflow with React + Vite.

This example demonstrates a complete multi-agent workflow for frontend development:
1. Researcher: Analyzes the requirements and gathers technical information
2. Writer: Creates specifications and documentation
3. Frontend: Generates React/Vite implementation code
"""

import asyncio
import os
from dotenv import load_dotenv

from src.graph.workflow import create_frontend_workflow
from src.graph.state import AgentState

load_dotenv()


async def main():
    """Run the frontend development workflow."""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found in environment variables.")
        print("Please set it in your .env file or export it in your shell.")
        return

    workflow = create_frontend_workflow()

    initial_state: AgentState = {
        "messages": [],
        "task": "Create a responsive task management dashboard with React and Vite. Include features for adding, completing, and deleting tasks with a clean, modern UI.",
        "research_data": "",
        "final_output": "",
        "database_schema": "",
        "backend_code": "",
        "frontend_code": "",
        "output_path": "",
        "database_output_path": "",
        "backend_output_path": "",
        "project_name": "task-dashboard",  # Optional: specify project name
        "next_agent": "researcher",
    }

    print("=" * 80)
    print("FRONTEND DEVELOPMENT WORKFLOW")
    print("=" * 80)
    print(f"\nTask: {initial_state['task']}\n")
    print("Starting multi-agent workflow...")
    print("-" * 80)

    # Execute the workflow
    result = await workflow.ainvoke(initial_state)

    # Display results
    print("\n" + "=" * 80)
    print("WORKFLOW COMPLETE")
    print("=" * 80)

    print("\n📊 RESEARCH FINDINGS")
    print("-" * 80)
    research = result.get("research_data", "")
    print(research[:500] + "..." if len(research) > 500 else research)

    print("\n\n📝 SPECIFICATIONS")
    print("-" * 80)
    specs = result.get("final_output", "")
    print(specs[:500] + "..." if len(specs) > 500 else specs)

    print("\n\n💻 FRONTEND CODE")
    print("-" * 80)
    frontend_code = result.get("frontend_code", "")

    # Display the full frontend code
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
    print("Workflow execution completed successfully!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
