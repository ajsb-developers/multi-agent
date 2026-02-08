# Agent Configuration Pattern

This project uses markdown files to configure agent behaviors and prompts, making them easy to modify without changing code.

## Overview

Instead of hardcoding system prompts in Python files, agent configurations are stored in markdown files under `src/agents/configs/`. This approach provides:

- **Separation of concerns**: Prompts are separate from code logic
- **Easy maintenance**: Update agent behavior by editing markdown
- **Version control friendly**: Track prompt changes separately
- **Better readability**: Markdown formatting for documentation
- **Team collaboration**: Non-technical users can modify agent behavior

## File Structure

```
src/agents/
├── base.py                    # BaseAgent class with config loading
├── configs/
│   ├── researcher.md          # Researcher agent configuration
│   ├── writer.md              # Writer agent configuration
│   └── your_agent.md          # Your custom agent config
├── researcher.py              # Researcher agent implementation
└── writer.py                  # Writer agent implementation
```

## How It Works

### 1. Configuration Files (Markdown)

Agent configurations are written in markdown with clear sections:

```markdown
# Agent Name Configuration

## Role
[Description of the agent's role]

## Objectives
- Objective 1
- Objective 2

## Guidelines
[Specific instructions for behavior]

## Output Format
[Expected output structure]
```

### 2. Base Agent Class

The `BaseAgent` class handles loading configurations:

```python
from src.agents.base import BaseAgent

class YourAgent(BaseAgent):
    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(
            config_file="your_agent.md",  # Your config file
            model_name=model_name,
            temperature=0.7,
        )
```

### 3. Using Configuration in Agents

The system prompt is automatically loaded from the markdown file:

```python
from langchain_core.messages import SystemMessage, HumanMessage

async def execute(self, state: AgentState) -> AgentState:
    messages = [
        SystemMessage(content=self.system_prompt),  # Loaded from markdown
        HumanMessage(content="Your task here"),
    ]
    response = await self.llm.ainvoke(messages)
    return state
```

## Creating a New Agent

### Step 1: Create Configuration File

Create `src/agents/configs/your_agent.md`:

```markdown
# Your Agent Configuration

## Role
You are a [role] agent responsible for [purpose].

## Objectives
- Goal 1
- Goal 2
- Goal 3

## Guidelines
- Guideline 1
- Guideline 2

## Output Format
[Expected output structure]
```

### Step 2: Implement Agent Class

Create `src/agents/your_agent.py`:

```python
"""Your agent implementation."""

from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.base import BaseAgent
from src.graph.state import AgentState


class YourAgent(BaseAgent):
    """Description of your agent."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(
            config_file="your_agent.md",
            model_name=model_name,
            temperature=0.5,
        )

    async def execute(self, state: AgentState) -> AgentState:
        """Execute your agent's task."""
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Task: {state['task']}"),
        ]

        response = await self.llm.ainvoke(messages)

        # Update state as needed
        state["messages"].append(response)
        state["next_agent"] = "next_agent_name"

        return state
```

### Step 3: Add to Workflow

Update `src/graph/workflow.py`:

```python
from src.agents.your_agent import YourAgent

def create_workflow():
    your_agent = YourAgent()

    workflow.add_node("your_agent", your_agent.execute)
    # Add edges for routing
```

## Benefits of This Pattern

### 1. Rapid Iteration
Modify agent behavior by editing markdown files without touching code:
- Test different prompts
- Adjust instructions
- Refine output formats

### 2. Documentation
Configuration files serve as documentation:
- Clear role definitions
- Explicit objectives
- Documented guidelines

### 3. A/B Testing
Easily test different agent configurations:
- Create alternative config files
- Switch between configs
- Compare performance

### 4. Team Collaboration
Non-developers can contribute:
- Product managers define behavior
- Domain experts provide guidance
- Writers refine output quality

## Advanced Usage

### Multiple Configurations

Support different agent variants:

```python
class ResearcherAgent(BaseAgent):
    def __init__(
        self,
        config_file: str = "researcher.md",  # Default
        model_name: str = "claude-3-5-sonnet-20241022"
    ):
        super().__init__(config_file=config_file, model_name=model_name)

# Use different configs
basic_researcher = ResearcherAgent("researcher.md")
advanced_researcher = ResearcherAgent("researcher_advanced.md")
```

### Dynamic Configuration

Load configs based on context:

```python
def __init__(self, research_type: str = "general"):
    config_map = {
        "general": "researcher.md",
        "technical": "researcher_technical.md",
        "market": "researcher_market.md",
    }
    super().__init__(config_file=config_map[research_type])
```

## Best Practices

1. **Use Clear Headers**: Organize configs with consistent sections
2. **Include Examples**: Show expected input/output formats
3. **Be Specific**: Provide concrete guidelines, not vague instructions
4. **Version Control**: Track config changes with meaningful commit messages
5. **Test Changes**: Verify behavior after modifying configurations
6. **Document Assumptions**: Note any dependencies or prerequisites

## Example Configurations

See the existing configs for reference:
- `src/agents/configs/researcher.md` - Research agent
- `src/agents/configs/writer.md` - Writing agent
