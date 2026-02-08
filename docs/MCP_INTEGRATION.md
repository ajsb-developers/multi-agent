# MCP Integration Guide

Model Context Protocol (MCP) allows your agents to access external data sources and tools through standardized servers.

## What is MCP?

MCP is Anthropic's protocol for connecting Claude to:
- File systems
- Databases
- APIs
- Version control (Git, GitHub)
- Web search
- Custom data sources

## When to Use MCP vs. Direct Tools

### Use MCP When:
- ✅ Accessing external data sources (databases, APIs)
- ✅ Need real-time/dynamic data
- ✅ Want to use pre-built MCP servers
- ✅ Sharing context across multiple sessions
- ✅ Enterprise integrations

### Use Direct Tools When:
- ✅ Simple, deterministic operations (like file writing)
- ✅ Custom business logic specific to your app
- ✅ Operations that don't need external data
- ✅ Agent-to-agent communication via state

## MCP Integration Approaches

### Approach 1: MCP for External Context, State for Agent Communication

**Best Practice**: Use MCP to bring external context into the system, use State to pass data between agents.

```
External Data (MCP) → Researcher Agent → State → Writer Agent → State → Frontend Agent
                          ↓                          ↓                        ↓
                     Research via MCP          Uses research         Uses research
                                               from state            from state
```

### Approach 2: Each Agent Uses MCP Independently

Each agent connects to MCP servers as needed.

```
Researcher Agent → MCP (web search, docs)
Writer Agent → MCP (style guides, examples)
Frontend Agent → MCP (component library, npm registry)
```

## Setting Up MCP

### Installation

```bash
# Install MCP Python SDK
pip install mcp

# Add to requirements.txt
echo "mcp>=1.0.0" >> requirements.txt
```

### Configuration

Create MCP configuration file:

**File**: `mcp_config.json`

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/files"]
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    },
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "DATABASE_URL": "${DATABASE_URL}"
      }
    }
  }
}
```

## Example: Researcher Agent with MCP

**File**: `src/agents/researcher_with_mcp.py`

```python
"""Researcher agent with MCP integration."""

from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from src.agents.base import BaseAgent
from src.graph.state import AgentState


class ResearcherWithMCP(BaseAgent):
    """Researcher agent that uses MCP for external data access."""

    def __init__(
        self,
        model_name: str = "claude-3-5-sonnet-20241022",
        mcp_servers: dict = None
    ):
        super().__init__(
            config_file="researcher.md",
            model_name=model_name,
            temperature=0,
        )
        self.mcp_servers = mcp_servers or {}
        self.anthropic = Anthropic()

    async def research_with_mcp(self, state: AgentState) -> AgentState:
        """Execute research using MCP for external context."""
        task = state["task"]

        # Connect to MCP server (e.g., filesystem, web search)
        server_params = StdioServerParameters(
            command="npx",
            args=["-y", "@modelcontextprotocol/server-filesystem", "./docs"]
        )

        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize the connection
                await session.initialize()

                # List available tools from MCP server
                tools = await session.list_tools()

                # Create message with MCP tools available
                messages = [{
                    "role": "user",
                    "content": f"Research the following task using available tools: {task}"
                }]

                # Call Claude with MCP tools
                response = self.anthropic.messages.create(
                    model=self.model_name,
                    max_tokens=4096,
                    tools=[
                        {
                            "name": tool.name,
                            "description": tool.description,
                            "input_schema": tool.inputSchema
                        }
                        for tool in tools
                    ],
                    messages=messages
                )

                # Handle tool calls if Claude wants to use MCP tools
                while response.stop_reason == "tool_use":
                    tool_results = []

                    for tool_use in response.content:
                        if tool_use.type == "tool_use":
                            # Execute the tool via MCP
                            result = await session.call_tool(
                                tool_use.name,
                                tool_use.input
                            )
                            tool_results.append({
                                "type": "tool_result",
                                "tool_use_id": tool_use.id,
                                "content": str(result)
                            })

                    # Continue conversation with tool results
                    messages.append({"role": "assistant", "content": response.content})
                    messages.append({"role": "user", "content": tool_results})

                    response = self.anthropic.messages.create(
                        model=self.model_name,
                        max_tokens=4096,
                        tools=tools,
                        messages=messages
                    )

                # Extract final response
                final_content = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_content += block.text

                state["research_data"] = final_content
                state["next_agent"] = "writer"

                return state
```

## Example: Using MCP in Workflow

**File**: `src/graph/workflow_with_mcp.py`

```python
"""Workflow with MCP-enabled agents."""

from langgraph.graph import StateGraph, END

from src.agents.researcher_with_mcp import ResearcherWithMCP
from src.agents.writer import WriterAgent
from src.agents.frontend import FrontendAgent
from src.graph.state import AgentState


def create_mcp_workflow(
    mcp_config: dict = None,
    output_dir: str = "./output"
):
    """Create workflow with MCP-enabled agents.

    Args:
        mcp_config: MCP server configuration
        output_dir: Output directory for generated code
    """

    # Researcher uses MCP for external data
    researcher = ResearcherWithMCP(mcp_servers=mcp_config)

    # Other agents use state for communication
    writer = WriterAgent()
    frontend = FrontendAgent(output_dir=output_dir)

    workflow = StateGraph(AgentState)

    workflow.add_node("researcher", researcher.research_with_mcp)
    workflow.add_node("writer", writer.write)
    workflow.add_node("frontend", frontend.develop)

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
```

## Common MCP Servers

### 1. Filesystem Server
Access local files and directories

```bash
npx -y @modelcontextprotocol/server-filesystem /path/to/files
```

**Use Cases**:
- Read documentation files
- Access code examples
- Load configuration files

### 2. GitHub Server
Interact with GitHub repositories

```bash
npx -y @modelcontextprotocol/server-github
```

**Use Cases**:
- Search repositories
- Read issues and PRs
- Access code from GitHub

### 3. PostgreSQL Server
Query databases

```bash
npx -y @modelcontextprotocol/server-postgres
```

**Use Cases**:
- Fetch user data
- Query analytics
- Access stored procedures

### 4. Web Search Server
Search the web

```bash
npx -y @modelcontextprotocol/server-brave-search
```

**Use Cases**:
- Research current information
- Find documentation
- Gather examples

## Best Practices

### 1. Use MCP for External Context

```python
# ✅ Good: Use MCP for external data
researcher = ResearcherWithMCP()
research_data = await researcher.research_with_mcp(state)

# Share via state
state["research_data"] = research_data
```

### 2. Use State for Agent Communication

```python
# ✅ Good: Pass data between agents via state
state = {
    "research_data": "...",  # From researcher
    "final_output": "...",   # From writer
    "frontend_code": "..."   # From frontend
}
```

### 3. Don't Overuse MCP

```python
# ❌ Bad: Using MCP for simple operations
# Don't use MCP just to pass data between agents

# ✅ Good: Use direct tools or state
self.file_writer.write_project(content)
state["output_path"] = result["output_path"]
```

## Hybrid Approach (Recommended)

Combine MCP, State, and Direct Tools:

```
External World (MCP)
    ↓
Researcher Agent (uses MCP to gather external data)
    ↓
State (research_data)
    ↓
Writer Agent (uses state, no MCP needed)
    ↓
State (final_output)
    ↓
Frontend Agent (uses state + direct tools like CodeFileWriter)
    ↓
Files on Disk
```

## Security Considerations

### 1. Limit MCP Access

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/allowed/path/only"  // ← Restrict access
      ]
    }
  }
}
```

### 2. Use Environment Variables

```json
{
  "env": {
    "GITHUB_TOKEN": "${GITHUB_TOKEN}",  // ← From environment
    "DATABASE_URL": "${DATABASE_URL}"
  }
}
```

### 3. Validate MCP Responses

```python
result = await session.call_tool(tool_name, args)

# Validate before using
if not is_valid(result):
    raise ValueError("Invalid MCP response")

state["data"] = result
```

## Summary

### Use MCP For:
- 📚 Access external documentation
- 🔍 Web search and research
- 💾 Database queries
- 🐙 GitHub integration
- 📁 File system access (beyond simple writes)

### Use State For:
- 🔄 Agent-to-agent communication
- 📝 Workflow data passing
- 🎯 Task information
- 📊 Intermediate results

### Use Direct Tools For:
- 💾 Simple file I/O
- ✅ Deterministic operations
- 🔧 Custom business logic
- 🎨 Code generation utilities

## Next Steps

1. Identify which agents need external data
2. Choose appropriate MCP servers
3. Configure MCP in `mcp_config.json`
4. Update agents to use MCP where beneficial
5. Keep state-based communication for agent coordination

## Resources

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Available MCP Servers](https://github.com/modelcontextprotocol/servers)
