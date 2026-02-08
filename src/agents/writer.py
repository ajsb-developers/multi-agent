"""Writer agent implementation."""

from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.base import BaseAgent
from src.graph.state import AgentState


class WriterAgent(BaseAgent):
    """Agent responsible for writing content based on research."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(
            config_file="writer.md",
            model_name=model_name,
            temperature=0.7,
        )

    async def write(self, state: AgentState) -> AgentState:
        """Generate written content based on research."""
        task = state["task"]
        research_data = state.get("research_data", "")

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(
                content=f"Based on this research:\n\n{research_data}\n\nWrite content for: {task}"
            ),
        ]

        response = await self.llm.ainvoke(messages)

        state["final_output"] = response.content
        state["messages"].append(response)
        state["next_agent"] = "end"

        return state
