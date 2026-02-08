# Configuring Tools for Agents

This guide explains how to give agents access to tools in the multi-agent system.

## Two Types of Tools

### 1. Direct Tools (Agent-Controlled)
Tools that the agent code directly calls (like `CodeFileWriter`)

### 2. LLM-Callable Tools (Function Calling)
Tools that Claude can autonomously decide to call

---

## Method 1: Direct Tools (Simple)

**Use Case**: When you want the agent to always use a tool at a specific point in the workflow.

### Where to Configure

**Location**: In the agent's `__init__` method

**Example**: `src/agents/frontend.py`

```python
from src.tools.file_writer import CodeFileWriter

class FrontendAgent(BaseAgent):
    def __init__(self, output_dir: str = "./output", write_files: bool = True):
        super().__init__(
            config_file="frontend.md",
            model_name="claude-3-5-sonnet-20241022",
            temperature=0.3,
        )

        # 🎯 CONFIGURE TOOL HERE
        self.write_files = write_files
        if write_files:
            self.file_writer = CodeFileWriter(base_output_dir=output_dir)

    async def develop(self, state: AgentState) -> AgentState:
        # Generate code...
        response = await self.llm.ainvoke(messages)

        # Use the tool directly
        if self.write_files:
            result = self.file_writer.write_project(
                content=response.content,
                project_name=project_name
            )

        return state
```

### Creating a New Direct Tool

1. **Create tool file**: `src/tools/my_tool.py`
   ```python
   class MyTool:
       def __init__(self, config_param: str):
           self.config_param = config_param

       def do_something(self, input_data: str) -> str:
           # Tool implementation
           return f"Processed: {input_data}"
   ```

2. **Add to agent**: `src/agents/my_agent.py`
   ```python
   from src.tools.my_tool import MyTool

   class MyAgent(BaseAgent):
       def __init__(self):
           super().__init__(...)
           self.my_tool = MyTool(config_param="value")  # 👈 Configure here

       async def execute(self, state):
           # Use tool
           result = self.my_tool.do_something(data)
           return state
   ```

3. **Configure in workflow**: `src/graph/workflow.py`
   ```python
   def create_my_workflow(tool_config: str = "default"):
       my_agent = MyAgent()  # Tool is already configured in __init__
       # ... rest of workflow
   ```

---

## Method 2: LLM-Callable Tools (Function Calling)

**Use Case**: When you want Claude to autonomously decide when and how to use tools.

### Where to Configure

**Location 1**: In the agent's `__init__` method

**Example**: `src/agents/agent_with_tools_example.py`

```python
from langchain_core.tools import tool

# Define a tool
@tool
def search_npm_package(package_name: str) -> dict:
    """Search for information about an npm package.

    Args:
        package_name: The npm package name

    Returns:
        Package information
    """
    return {"name": package_name, "version": "1.0.0"}

class MyAgent(BaseAgent):
    def __init__(self):
        super().__init__(...)

        # 🎯 CONFIGURE TOOLS HERE
        self.tools = [search_npm_package, other_tool, ...]

        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)

    async def execute(self, state):
        # Use LLM with tools
        response = await self.llm_with_tools.ainvoke(messages)

        # Check if Claude called any tools
        if response.tool_calls:
            for tool_call in response.tool_calls:
                # Execute the tool...
                pass

        return state
```

**Location 2**: As a parameter (more flexible)

```python
class FlexibleAgent(BaseAgent):
    def __init__(self, tools: list = None):
        super().__init__(...)

        # 🎯 CONFIGURE TOOLS VIA PARAMETER
        self.tools = tools or []

        if self.tools:
            self.llm_with_tools = self.llm.bind_tools(self.tools)
        else:
            self.llm_with_tools = self.llm
```

### Creating LLM-Callable Tools

1. **Create tool file**: `src/tools/web_tools.py`
   ```python
   from langchain_core.tools import tool

   @tool
   def search_web(query: str) -> str:
       """Search the web for information.

       Args:
           query: Search query

       Returns:
           Search results
       """
       # Implementation
       return f"Results for: {query}"

   @tool
   def fetch_url(url: str) -> str:
       """Fetch content from a URL.

       Args:
           url: The URL to fetch

       Returns:
           Page content
       """
       # Implementation
       return f"Content from {url}"
   ```

2. **Configure in agent**: `src/agents/researcher.py`
   ```python
   from src.tools.web_tools import search_web, fetch_url

   class ResearcherAgent(BaseAgent):
       def __init__(self):
           super().__init__(...)

           # 🎯 ADD TOOLS HERE
           self.tools = [search_web, fetch_url]
           self.llm_with_tools = self.llm.bind_tools(self.tools)
   ```

3. **Handle tool calls in agent method**:
   ```python
   async def research(self, state):
       response = await self.llm_with_tools.ainvoke(messages)

       # Process tool calls
       if response.tool_calls:
           for tool_call in response.tool_calls:
               tool_name = tool_call["name"]
               tool_args = tool_call["args"]

               # Find and execute tool
               for tool in self.tools:
                   if tool.name == tool_name:
                       result = tool.invoke(tool_args)
                       # Add result to messages and continue...

       return state
   ```

---

## Configuration Locations Summary

| Configuration Method | Location | Use Case |
|---------------------|----------|----------|
| **Direct Tool - Fixed** | Agent `__init__` | Tool always used at specific point |
| **Direct Tool - Configurable** | Agent `__init__` with params | Tool behavior varies per workflow |
| **LLM Tool - Fixed** | Agent `__init__` with `bind_tools()` | Same tools for all uses of agent |
| **LLM Tool - Flexible** | Agent `__init__` with tools parameter | Different tools per workflow |
| **Workflow Level** | `workflow.py` when creating agent | Configure tools when building workflow |

---

## Complete Example: Adding a New Tool

Let's add a "code validation" tool to the Frontend Agent.

### Step 1: Create the Tool

**File**: `src/tools/code_validator.py`

```python
from langchain_core.tools import tool

@tool
def validate_react_syntax(code: str) -> dict:
    """Validate React component syntax.

    Args:
        code: React component code to validate

    Returns:
        Validation results
    """
    # Simple validation (in real app, use proper parser)
    errors = []

    if "class " in code and "extends React.Component" not in code:
        errors.append("Use functional components instead of class components")

    if "var " in code:
        errors.append("Use 'const' or 'let' instead of 'var'")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": []
    }
```

### Step 2: Configure in Agent

**Option A**: Agent always uses it (Direct Tool)

```python
# In src/agents/frontend.py
from src.tools.code_validator import CodeValidator

class FrontendAgent(BaseAgent):
    def __init__(self, validate_code: bool = True):
        super().__init__(...)

        # Configure tool
        self.validate_code = validate_code
        if validate_code:
            self.validator = CodeValidator()

    async def develop(self, state):
        # Generate code...
        response = await self.llm.ainvoke(messages)

        # Validate if enabled
        if self.validate_code:
            validation = self.validator.validate(response.content)
            if not validation["valid"]:
                # Handle validation errors...
                pass

        return state
```

**Option B**: Claude decides when to use it (LLM Tool)

```python
# In src/agents/frontend.py
from src.tools.code_validator import validate_react_syntax

class FrontendAgent(BaseAgent):
    def __init__(self):
        super().__init__(...)

        # Configure LLM-callable tools
        self.tools = [validate_react_syntax]
        self.llm_with_tools = self.llm.bind_tools(self.tools)

    async def develop(self, state):
        # Claude can now call validate_react_syntax when needed
        response = await self.llm_with_tools.ainvoke(messages)

        # Handle tool calls...
        return state
```

### Step 3: Configure in Workflow (Optional)

```python
# In src/graph/workflow.py

def create_frontend_workflow(
    output_dir: str = "./output",
    validate_code: bool = True  # 👈 Pass config to agent
):
    frontend = FrontendAgent(validate_code=validate_code)
    # ... rest of workflow
```

---

## Best Practices

### When to Use Direct Tools
- File I/O operations
- Database operations
- Required preprocessing/postprocessing
- Deterministic operations that always run

### When to Use LLM-Callable Tools
- Optional research/lookup operations
- Decision-based tool usage
- External API calls
- Web searches
- Complex multi-step operations where Claude decides the flow

### Tool Configuration Tips

1. **Keep tools focused**: One tool = one responsibility
2. **Use type hints**: Help Claude understand parameters
3. **Write clear docstrings**: Claude reads these to decide when to use tools
4. **Make tools configurable**: Allow enabling/disabling via parameters
5. **Handle errors gracefully**: Tools should return useful error messages

---

## Example Tools by Category

### File Operations (Direct)
- `CodeFileWriter` - Write generated code to disk
- `ProjectScaffolder` - Create project structure
- `ConfigGenerator` - Generate config files

### Research Tools (LLM-Callable)
- `search_documentation` - Search docs
- `fetch_npm_info` - Get package info
- `check_compatibility` - Browser compatibility

### Validation Tools (Both)
- `validate_code` - Check syntax
- `lint_code` - Run linter
- `check_dependencies` - Verify packages

### External APIs (LLM-Callable)
- `search_web` - Web search
- `fetch_github` - GitHub API
- `query_stackoverflow` - SO search

---

## See Also

- [Agent Configuration Pattern](./AGENT_CONFIG_PATTERN.md)
- [Frontend Agent Documentation](./FRONTEND_AGENT.md)
- [LangChain Tools Documentation](https://python.langchain.com/docs/modules/agents/tools/)
