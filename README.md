# Multi-Agent System with LangGraph

A multi-agent system built with LangGraph and Claude, demonstrating coordinated AI agents working together to accomplish complex tasks.

## Overview

This project implements a multi-agent workflow where specialized agents collaborate:
- **Researcher Agent**: Gathers and analyzes information
- **Writer Agent**: Creates content based on research findings

The agents communicate through a graph-based workflow managed by LangGraph.

## Project Structure

```
multi-agent/
├── src/
│   ├── agents/          # Agent implementations
│   │   ├── researcher.py
│   │   └── writer.py
│   ├── tools/           # Custom tools for agents
│   └── graph/           # Workflow definitions
│       ├── state.py     # State management
│       └── workflow.py  # Graph workflow
├── examples/            # Example scripts
│   └── run_example.py
├── tests/              # Test files
├── requirements.txt    # Dependencies
├── pyproject.toml      # Project configuration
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

Run the example workflow:

```bash
python examples/run_example.py
```

This will execute a multi-agent workflow where:
1. The researcher agent analyzes the given task
2. The writer agent creates content based on the research
3. The final output is displayed

## Customization

### Adding New Agents

1. Create a new agent file in `src/agents/`:
```python
from langchain_anthropic import ChatAnthropic
from src.graph.state import AgentState

class YourAgent:
    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        self.llm = ChatAnthropic(model=model_name)

    async def execute(self, state: AgentState) -> AgentState:
        # Your agent logic here
        return state
```

2. Add the agent to the workflow in `src/graph/workflow.py`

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
