"""Multi-agent workflow using LangGraph."""

from langgraph.graph import StateGraph, END

from src.agents.researcher import ResearcherAgent
from src.agents.writer import WriterAgent
from src.agents.database import DatabaseAgent
from src.agents.backend import BackendAgent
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


def create_fullstack_workflow(
    output_dir: str = "./output",
    write_files: bool = True,
    backend_framework: str = "express"
):
    """Create and configure the full-stack development workflow.

    This workflow includes:
    1. Researcher: Analyzes requirements and gathers technical information
    2. Database: Designs Supabase schema with RLS policies
    3. Backend: Generates API code with Supabase integration
    4. Frontend: Generates React/Vite code that connects to the backend

    Args:
        output_dir: Directory to write generated projects (default: ./output)
        write_files: Whether to automatically write files to disk (default: True)
        backend_framework: Backend framework (express or fastapi, default: express)

    Returns:
        Compiled workflow
    """

    researcher = ResearcherAgent()
    database = DatabaseAgent(output_dir=output_dir, write_files=write_files)
    backend = BackendAgent(
        output_dir=output_dir,
        write_files=write_files,
        framework=backend_framework
    )
    frontend = FrontendAgent(output_dir=output_dir, write_files=write_files)

    workflow = StateGraph(AgentState)

    # Add all nodes
    workflow.add_node("researcher", researcher.research)
    workflow.add_node("database", database.design)
    workflow.add_node("backend", backend.develop)
    workflow.add_node("frontend", frontend.develop)

    # Start with researcher
    workflow.set_entry_point("researcher")

    # Researcher -> Database
    workflow.add_conditional_edges(
        "researcher",
        lambda state: state["next_agent"],
        {
            "database": "database",
            "writer": "database",  # If researcher routes to writer, go to database instead
            "end": END,
        },
    )

    # Database -> Backend
    workflow.add_conditional_edges(
        "database",
        lambda state: state["next_agent"],
        {
            "backend": "backend",
            "end": END,
        },
    )

    # Backend -> Frontend
    workflow.add_conditional_edges(
        "backend",
        lambda state: state["next_agent"],
        {
            "frontend": "frontend",
            "end": END,
        },
    )

    # Frontend -> End
    workflow.add_conditional_edges(
        "frontend",
        lambda state: state["next_agent"],
        {
            "end": END,
        },
    )

    return workflow.compile()
