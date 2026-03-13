# Multi-Agent System with LangGraph

A multi-agent system built with LangGraph and Claude, demonstrating coordinated AI agents working together to accomplish complex tasks.

## Overview

This project implements a multi-agent workflow where specialized agents collaborate:
- **Researcher Agent**: Gathers information and provides architectural guidance (tech stack, design decisions, trade-offs)
- **Writer Agent**: Creates content based on research findings
- **Database Agent**: Designs Supabase schemas with RLS policies
- **Backend Agent**: Generates API code (Express/FastAPI) with Supabase integration
- **Frontend Agent**: Generates React/Vite applications with modern best practices

The agents communicate through a graph-based workflow managed by LangGraph.

**🚀 New**: Generate complete full-stack web applications with database, backend API, and frontend in one workflow!

**Key Features**:
- **Architectural Guidance**: Researcher Agent provides tech stack recommendations, design decisions, and implementation guidance
- **Markdown Configuration**: Agents use markdown files for easy customization without code changes - see [Agent Configuration Pattern](docs/AGENT_CONFIG_PATTERN.md)
- **Automatic File Creation**: Generated projects are written to disk with proper structure

## Project Structure

```
multi-agent/
├── src/
│   ├── agents/          # Agent implementations
│   │   ├── base.py      # Base agent class with config loading
│   │   ├── configs/     # Markdown configuration files
│   │   │   ├── researcher.md
│   │   │   ├── writer.md
│   │   │   └── frontend.md
│   │   ├── researcher.py
│   │   ├── writer.py
│   │   └── frontend.py
│   ├── tools/           # Custom tools for agents
│   └── graph/           # Workflow definitions
│       ├── state.py     # State management
│       └── workflow.py  # Graph workflow
├── docs/                # Documentation
│   ├── AGENT_CONFIG_PATTERN.md
│   └── FRONTEND_AGENT.md
├── examples/            # Example scripts
│   ├── run_example.py
│   ├── custom_agent_example.py
│   ├── frontend_agent_example.py
│   └── frontend_workflow_example.py
├── tests/              # Test files
├── requirements.txt    # Dependencies
├── pyproject.toml      # Project configuration
├── CLAUDE.md           # Project instructions for Claude Code
└── .env.example        # Environment variables template
```

## Setup

### Prerequisites

- Python 3.10 or higher
- An Anthropic API key

### Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Usage

### Basic Workflow

Run the basic example workflow:

```bash
python examples/run_example.py
```

This will execute a multi-agent workflow where:
1. The researcher agent analyzes the given task
2. The writer agent creates content based on the research
3. The final output is displayed

### Frontend Development Workflow

Run the frontend development workflow:

```bash
python examples/frontend_workflow_example.py
```

This executes a complete frontend development workflow:
1. The researcher agent analyzes requirements and gathers technical information
2. The writer agent creates specifications and documentation
3. The frontend agent generates React/Vite implementation code
4. **Files are automatically created** in `./output/` directory

The generated project is ready to run:
```bash
cd ./output/task-dashboard
npm install
npm run dev
```

For more details, see the [Frontend Agent Documentation](docs/FRONTEND_AGENT.md).

### Full-Stack Development Workflow 🚀

Generate a complete web application with database, backend API, and frontend:

```bash
python examples/fullstack_workflow_example.py
```

This executes a complete full-stack development workflow:
1. The researcher agent analyzes requirements
2. The database agent designs Supabase schema with RLS policies
3. The backend agent generates API code (Express or FastAPI)
4. The frontend agent creates React/Vite application
5. **Three project directories are automatically created** in `./output/`

Generated structure:
```
./output/
├── project-name-database/     # Supabase migrations & schema
├── project-name-backend/      # API server (Express/FastAPI)
└── project-name-frontend/     # React/Vite application
```

Setup and run:
```bash
# 1. Run database migration in Supabase
# 2. Setup backend
cd ./output/project-name-backend
npm install && npm run dev

# 3. Setup frontend
cd ./output/project-name-frontend
npm install && npm run dev
```

**Features**:
- User authentication (Supabase Auth)
- Database with Row Level Security
- RESTful API with validation
- Modern React UI
- Production-ready code

For more details, see the [Full-Stack Development Guide](docs/FULLSTACK_DEVELOPMENT.md).

## Documentation

### Understanding the Workflow

- **[Workflow State Flow](docs/WORKFLOW_STATE_FLOW.md)** - Deep dive into how state flows through agents, including:
  - How the workflow consumes state (all at once vs piecemeal)
  - What each agent reads and writes
  - State accumulation visualization
  - Why the blackboard pattern is used

- **[Architecture Pattern](docs/ARCHITECTURE_PATTERN.md)** - Explains the Blackboard + DAG architecture
- **[Researcher Enhancements](docs/RESEARCHER_ENHANCEMENTS.md)** - How the researcher provides architectural guidance
- **[Full-Stack Development](docs/FULLSTACK_DEVELOPMENT.md)** - Complete guide to generating full-stack apps

## Customization

### Agent Configuration Pattern

This project uses markdown files to configure agent behaviors. To modify an agent's behavior, simply edit its configuration file in `src/agents/configs/`. No code changes required!

**Example**: Edit `src/agents/configs/researcher.md` to change how the researcher agent behaves.

See the [full documentation](docs/AGENT_CONFIG_PATTERN.md) for details.

### Adding New Agents

1. Create a configuration file in `src/agents/configs/your_agent.md`:
```markdown
# Your Agent Configuration

## Role
You are a [role] agent responsible for [purpose].

## Objectives
- Objective 1
- Objective 2
```

2. Create the agent class in `src/agents/your_agent.py`:
```python
from src.agents.base import BaseAgent
from src.graph.state import AgentState

class YourAgent(BaseAgent):
    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(
            config_file="your_agent.md",
            model_name=model_name,
            temperature=0.5,
        )

    async def execute(self, state: AgentState) -> AgentState:
        # Your agent logic here
        return state
```

3. Add the agent to the workflow in `src/graph/workflow.py`

### Modifying the State

Edit `src/graph/state.py` to add new fields to the agent state:

```python
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    # Add your custom fields here
```

## Development

Install development dependencies:

```bash
pip install -e ".[dev]"
```

Run tests:

```bash
pytest
```

Format code:

```bash
black src/ examples/ tests/
ruff check src/ examples/ tests/
```

## License

MIT
