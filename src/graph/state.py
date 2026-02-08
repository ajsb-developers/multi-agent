"""State definitions for the multi-agent workflow."""

from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the multi-agent system."""

    messages: Annotated[list, add_messages]
    task: str
    research_data: str
    final_output: str
    frontend_code: str
    next_agent: str
