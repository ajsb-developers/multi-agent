"""Example script demonstrating the multi-agent workflow."""

import asyncio
import os
from dotenv import load_dotenv

from src.graph.workflow import create_workflow
from src.graph.state import AgentState

load_dotenv()


async def main():
    """Run the multi-agent workflow example."""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found in environment variables.")
        print("Please set it in your .env file or export it in your shell.")
        return

    workflow = create_workflow()

    initial_state: AgentState = {
        "messages": [],
        "task": "Explain the benefits of multi-agent systems in AI applications",
        "research_data": "",
        "final_output": "",
        "database_schema": "",
        "backend_code": "",
        "frontend_code": "",
        "output_path": "",
        "database_output_path": "",
        "backend_output_path": "",
        "project_name": "",
        "next_agent": "researcher",
    }

    print("Starting multi-agent workflow...")
    print(f"Task: {initial_state['task']}\n")

    result = await workflow.ainvoke(initial_state)

    print("\n" + "=" * 80)
    print("WORKFLOW COMPLETE")
    print("=" * 80)
    print("\nFinal Output:")
    print(result["final_output"])


if __name__ == "__main__":
    asyncio.run(main())
