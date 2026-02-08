# Quick Reference: Where to Configure Things

## 🎯 Where to Configure Tools

### Direct Tools (Agent controls when to use)

**Location**: Agent's `__init__` method

```python
# src/agents/my_agent.py

class MyAgent(BaseAgent):
    def __init__(self, tool_config: str = "default"):
        super().__init__(...)

        # 👇 CONFIGURE TOOLS HERE
        self.my_tool = MyTool(config=tool_config)

    async def execute(self, state):
        # Use tool
        result = self.my_tool.do_something()
        return state
```

**Example**: `src/agents/frontend.py:34`
```python
self.file_writer = CodeFileWriter(base_output_dir=output_dir)
```

### LLM-Callable Tools (Claude decides when to use)

**Location**: Agent's `__init__` method with `bind_tools()`

```python
from langchain_core.tools import tool

@tool
def my_tool(param: str) -> str:
    """Tool description for Claude."""
    return f"Result: {param}"

class MyAgent(BaseAgent):
    def __init__(self):
        super().__init__(...)

        # 👇 CONFIGURE TOOLS HERE
        self.tools = [my_tool, other_tool]
        self.llm_with_tools = self.llm.bind_tools(self.tools)
```

**Example**: See `src/agents/agent_with_tools_example.py:58-61`

---

## 🤖 Where to Configure Agent Behavior

### Agent System Prompts

**Location**: Markdown config files in `src/agents/configs/`

**Files**:
- `src/agents/configs/researcher.md` - Researcher behavior
- `src/agents/configs/writer.md` - Writer behavior
- `src/agents/configs/frontend.md` - Frontend behavior

**Example**: Edit `src/agents/configs/frontend.md` to change how the Frontend Agent generates code.

### Agent Parameters

**Location**: Agent's `__init__` method parameters

```python
# src/agents/frontend.py

class FrontendAgent(BaseAgent):
    def __init__(
        self,
        model_name: str = "claude-3-5-sonnet-20241022",
        output_dir: str = "./output",        # 👈 Configure output
        write_files: bool = True,            # 👈 Toggle file writing
    ):
        # ...
```

---

## 🔄 Where to Configure Workflows

**Location**: `src/graph/workflow.py`

### Basic Workflow

```python
def create_workflow():
    researcher = ResearcherAgent()
    writer = WriterAgent()

    workflow = StateGraph(AgentState)
    workflow.add_node("researcher", researcher.research)
    workflow.add_node("writer", writer.write)
    workflow.set_entry_point("researcher")
    # Add edges...

    return workflow.compile()
```

### Frontend Workflow

```python
def create_frontend_workflow(
    output_dir: str = "./output",     # 👈 Configure here
    write_files: bool = True
):
    frontend = FrontendAgent(
        output_dir=output_dir,
        write_files=write_files
    )
    # ...
```

---

## 📦 Where to Configure State

**Location**: `src/graph/state.py`

```python
class AgentState(TypedDict):
    """State for the multi-agent system."""

    messages: Annotated[list, add_messages]
    task: str
    research_data: str
    final_output: str
    frontend_code: str
    output_path: str
    project_name: str
    next_agent: str
    # 👆 Add new fields here
```

---

## 📂 Where Generated Files Go

**Default Location**: `./output/`

**Configure**:
```python
# When creating workflow
workflow = create_frontend_workflow(output_dir="./my-projects")

# When creating agent directly
frontend = FrontendAgent(output_dir="./custom-output")
```

**Disable File Writing**:
```python
workflow = create_frontend_workflow(write_files=False)
```

---

## 🎨 Where to Configure LLM Settings

### Model Selection

**Location**: Agent initialization

```python
agent = FrontendAgent(model_name="claude-3-5-sonnet-20241022")
```

### Temperature

**Location**: Agent's `__init__` method

```python
# src/agents/frontend.py:31
super().__init__(
    config_file="frontend.md",
    model_name=model_name,
    temperature=0.3,  # 👈 Configure here
)
```

**Guidelines**:
- `0.0-0.3`: More deterministic (code generation)
- `0.4-0.7`: Balanced (writing, research)
- `0.8-1.0`: More creative (brainstorming)

---

## 🔧 Configuration Hierarchy

```
Project Level (applies to all agents)
└─ CLAUDE.md - Project instructions for Claude Code

Workflow Level (applies to workflow)
└─ src/graph/workflow.py
   ├─ Agent initialization parameters
   └─ Workflow structure and routing

Agent Level (applies to specific agent)
└─ src/agents/my_agent.py
   ├─ __init__ parameters
   ├─ Tool configuration
   └─ LLM settings

Agent Behavior Level (how agent thinks)
└─ src/agents/configs/my_agent.md
   ├─ System prompt
   ├─ Guidelines
   └─ Output format
```

---

## 📋 Common Configuration Tasks

### Add a New Tool

1. Create tool: `src/tools/my_tool.py`
2. Import in agent: `src/agents/my_agent.py`
3. Configure in `__init__`: `self.my_tool = MyTool()`
4. Use in method: `self.my_tool.do_something()`

### Add a New Agent

1. Create config: `src/agents/configs/my_agent.md`
2. Create agent: `src/agents/my_agent.py`
3. Add to workflow: `src/graph/workflow.py`
4. Add state fields if needed: `src/graph/state.py`

### Change Output Location

```python
# Option 1: In workflow
workflow = create_frontend_workflow(output_dir="./projects")

# Option 2: In agent
frontend = FrontendAgent(output_dir="./projects")

# Option 3: Environment variable (custom implementation)
output_dir = os.getenv("OUTPUT_DIR", "./output")
```

### Modify Agent Behavior

Edit the markdown config file:
- `src/agents/configs/researcher.md`
- `src/agents/configs/writer.md`
- `src/agents/configs/frontend.md`

No code changes needed!

---

## 🔗 See Full Documentation

- **[Configuring Tools](./CONFIGURING_TOOLS.md)** - Complete tool configuration guide
- **[Agent Configuration Pattern](./AGENT_CONFIG_PATTERN.md)** - How to customize agents
- **[Frontend Agent](./FRONTEND_AGENT.md)** - Frontend agent specifics
- **[CLAUDE.md](../CLAUDE.md)** - Project-level instructions
