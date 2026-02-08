"""Example: Creating a custom agent using markdown configuration."""

import asyncio
import os
from dotenv import load_dotenv

from src.graph.state import AgentState
from src.agents.base import BaseAgent
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()


class ReviewerAgent(BaseAgent):
    """Agent that reviews and provides feedback on content."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        # This would load from src/agents/configs/reviewer.md if it existed
        # For this example, we'll create a simple config inline
        super().__init__(
            config_file="writer.md",  # Reusing existing config for demo
            model_name=model_name,
            temperature=0.3,
        )

    async def review(self, state: AgentState) -> AgentState:
        """Review content and provide feedback."""
        content = state.get("final_output", "")

        messages = [
            SystemMessage(content="You are a reviewer. Analyze the content and provide constructive feedback."),
            HumanMessage(content=f"Review this content:\n\n{content}"),
        ]

        response = await self.llm.ainvoke(messages)

        state["messages"].append(response)
        state["review_feedback"] = response.content
        state["next_agent"] = "end"

        return state


async def main():
    """Demonstrate custom agent usage."""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found.")
        return

    # Create a reviewer agent instance
    reviewer = ReviewerAgent()

    # Simulate state with content to review
    state: AgentState = {
        "messages": [],
        "task": "Review article about AI",
        "research_data": "",
        "final_output": "AI is transforming industries through automation and data analysis.",
        "next_agent": "reviewer",
    }

    print("Running custom reviewer agent...")
    print(f"Content to review: {state['final_output']}\n")

    result = await reviewer.review(state)

    print("\n" + "=" * 80)
    print("REVIEW FEEDBACK")
    print("=" * 80)
    print(result.get("review_feedback", "No feedback"))


if __name__ == "__main__":
    asyncio.run(main())
