"""Writer agent implementation."""

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from src.graph.state import AgentState


class WriterAgent:
    """Agent responsible for writing content based on research."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        self.llm = ChatAnthropic(model=model_name, temperature=0.7)
        self.system_prompt = """You are a writer agent. Your job is to create well-structured, engaging content based on research data.
Use the research findings to write comprehensive and informative content."""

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
