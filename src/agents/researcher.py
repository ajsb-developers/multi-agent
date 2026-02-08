"""Researcher agent implementation."""

from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.base import BaseAgent
from src.graph.state import AgentState


class ResearcherAgent(BaseAgent):
    """Agent responsible for researching topics."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(
            config_file="researcher.md",
            model_name=model_name,
            temperature=0,
        )

    async def research(self, state: AgentState) -> AgentState:
        """Execute research on the given task."""
        task = state["task"]

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Research the following task: {task}"),
        ]

        response = await self.llm.ainvoke(messages)

        state["research_data"] = response.content
        state["messages"].append(response)
        state["next_agent"] = "writer"

        return state
