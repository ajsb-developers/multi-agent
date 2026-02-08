# Multi-Agent System Project Guide

This is a LangGraph-based multi-agent system using Claude (Anthropic) as the LLM provider.

## Project Structure

- `src/agents/` - Individual agent implementations (Researcher, Writer, etc.)
- `src/graph/` - LangGraph workflow and state definitions
- `src/tools/` - Custom tools that agents can use
- `examples/` - Example scripts demonstrating the workflow
- `tests/` - Test files

## Key Conventions

### Agent Implementation
- Each agent should be in its own file in `src/agents/`
- Agents should accept `AgentState` and return `AgentState`
- Use async methods (`async def`) for agent functions
- Set the `next_agent` field in state to control workflow routing
- Use Claude 3.5 Sonnet (`claude-3-5-sonnet-20241022`) as the default model

### State Management
- All state changes go through `AgentState` (defined in `src/graph/state.py`)
- Use `Annotated[list, add_messages]` for message history
- Add new state fields to the TypedDict when needed

### Workflow Configuration
- Workflows are defined in `src/graph/workflow.py`
- Use conditional edges for routing between agents
- Always compile the workflow before use

### Dependencies
- Use `langchain-anthropic` for Claude integration
- Keep LangGraph and LangChain versions in sync
- API keys go in `.env` file (never commit)

## Common Tasks

### Adding a New Agent
1. Create file in `src/agents/your_agent.py`
2. Implement class with async method that takes/returns `AgentState`
3. Add node to workflow in `src/graph/workflow.py`
4. Update conditional edges for routing

### Extending State
1. Add fields to `AgentState` in `src/graph/state.py`
2. Update agents to read/write the new fields
3. Update workflow edges if routing logic changes

### Testing
- Run tests with `pytest`
- Use `pytest-asyncio` for async test functions
- Mock LLM calls in tests to avoid API costs

## Environment
- Python 3.10+
- Requires `ANTHROPIC_API_KEY` environment variable
- Use virtual environment for isolation

## Code Style
- Format with Black (line length: 100)
- Lint with Ruff
- Use type hints
- Keep async/await consistent throughout
