"""Researcher agent implementation."""

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from src.graph.state import AgentState


class ResearcherAgent:
    """Agent responsible for researching topics."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        self.llm = ChatAnthropic(model=model_name, temperature=0)
        self.system_prompt = """You are a research agent. Your job is to gather and analyze information about the given task.
Provide comprehensive research findings that will help other agents complete their work."""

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
