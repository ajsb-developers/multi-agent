"""Frontend agent implementation for React/Vite development."""

from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.base import BaseAgent
from src.graph.state import AgentState


class FrontendAgent(BaseAgent):
    """Agent responsible for generating React/Vite frontend code."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(
            config_file="frontend.md",
            model_name=model_name,
            temperature=0.3,  # Lower temperature for more consistent code generation
        )

    async def develop(self, state: AgentState) -> AgentState:
        """Generate frontend code based on requirements."""
        task = state["task"]
        research_data = state.get("research_data", "")
        content = state.get("final_output", "")

        # Build context from previous agent outputs
        context_parts = []
        if research_data:
            context_parts.append(f"Research findings:\n{research_data}")
        if content:
            context_parts.append(f"Content requirements:\n{content}")

        context = "\n\n".join(context_parts) if context_parts else "No additional context."

        prompt = f"""Task: {task}

{context}

Generate a complete React + Vite frontend implementation. Include:
1. Component code (React functional components)
2. Vite configuration
3. Package.json with dependencies
4. Any necessary styles or utility files
5. Setup instructions

Ensure the code follows best practices and is production-ready."""

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=prompt),
        ]

        response = await self.llm.ainvoke(messages)

        state["frontend_code"] = response.content
        state["messages"].append(response)
        state["next_agent"] = "end"

        return state
