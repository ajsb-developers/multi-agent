"""Multi-agent workflow using LangGraph."""

from langgraph.graph import StateGraph, END

from src.agents.researcher import ResearcherAgent
from src.agents.writer import WriterAgent
from src.graph.state import AgentState


def create_workflow():
    """Create and configure the multi-agent workflow."""

    researcher = ResearcherAgent()
    writer = WriterAgent()

    workflow = StateGraph(AgentState)

    workflow.add_node("researcher", researcher.research)
    workflow.add_node("writer", writer.write)

    workflow.set_entry_point("researcher")

    workflow.add_conditional_edges(
        "researcher",
        lambda state: state["next_agent"],
        {
            "writer": "writer",
            "end": END,
        },
    )

    workflow.add_conditional_edges(
        "writer",
        lambda state: state["next_agent"],
        {
            "end": END,
        },
    )

    return workflow.compile()
