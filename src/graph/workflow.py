"""Multi-agent workflow using LangGraph."""

from langgraph.graph import StateGraph, END

from src.agents.researcher import ResearcherAgent
from src.agents.writer import WriterAgent
from src.agents.frontend import FrontendAgent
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


def create_frontend_workflow(output_dir: str = "./output", write_files: bool = True):
    """Create and configure the frontend development workflow.

    This workflow includes:
    1. Researcher: Analyzes requirements and gathers technical information
    2. Writer: Creates documentation and specifications
    3. Frontend: Generates React/Vite code implementation

    Args:
        output_dir: Directory to write generated projects (default: ./output)
        write_files: Whether to automatically write files to disk (default: True)
    """

    researcher = ResearcherAgent()
    writer = WriterAgent()
    frontend = FrontendAgent(output_dir=output_dir, write_files=write_files)

    workflow = StateGraph(AgentState)

    workflow.add_node("researcher", researcher.research)
    workflow.add_node("writer", writer.write)
    workflow.add_node("frontend", frontend.develop)

    workflow.set_entry_point("researcher")

    workflow.add_conditional_edges(
        "researcher",
        lambda state: state["next_agent"],
        {
            "writer": "writer",
            "frontend": "frontend",
            "end": END,
        },
    )

    workflow.add_conditional_edges(
        "writer",
        lambda state: state["next_agent"],
        {
            "frontend": "frontend",
            "end": END,
        },
    )

    workflow.add_conditional_edges(
        "frontend",
        lambda state: state["next_agent"],
        {
            "end": END,
        },
    )

    return workflow.compile()
