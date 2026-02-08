"""Example agent showing how to configure LLM-callable tools.

This demonstrates how to give an agent access to tools that Claude
can decide when to call via function calling.
"""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from src.agents.base import BaseAgent
from src.graph.state import AgentState


# Define tools that the agent can use
@tool
def search_npm_package(package_name: str) -> dict:
    """Search for information about an npm package.

    Args:
        package_name: The npm package name to search for

    Returns:
        Package information
    """
    # In a real implementation, this would call the npm registry API
    return {
        "name": package_name,
        "description": f"Information about {package_name}",
        "latest_version": "1.0.0",
        "weekly_downloads": 10000
    }


@tool
def check_browser_compatibility(feature: str) -> dict:
    """Check browser compatibility for a web feature.

    Args:
        feature: The web feature or API to check

    Returns:
        Browser compatibility information
    """
    # In a real implementation, this would query caniuse.com or MDN
    return {
        "feature": feature,
        "chrome": "supported",
        "firefox": "supported",
        "safari": "partial",
        "edge": "supported"
    }


class AgentWithTools(BaseAgent):
    """Example agent that uses LLM-callable tools."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(
            config_file="researcher.md",  # Reusing researcher config for demo
            model_name=model_name,
            temperature=0.3,
        )

        # 🎯 CONFIGURE TOOLS HERE - Bind tools to the LLM
        self.tools = [search_npm_package, check_browser_compatibility]

        # Bind tools to the LLM so Claude can call them
        self.llm_with_tools = self.llm.bind_tools(self.tools)

    async def execute(self, state: AgentState) -> AgentState:
        """Execute the agent with tool access."""
        task = state["task"]

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(
                content=f"""Research the following task: {task}

You have access to tools to help with your research. Use them when needed."""
            ),
        ]

        # Use the LLM with tools bound
        response = await self.llm_with_tools.ainvoke(messages)

        # Check if Claude wants to use tools
        if response.tool_calls:
            print(f"\n🔧 Claude wants to use {len(response.tool_calls)} tool(s)")

            # Execute each tool call
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                print(f"   - Calling {tool_name} with {tool_args}")

                # Find and execute the tool
                for tool in self.tools:
                    if tool.name == tool_name:
                        result = tool.invoke(tool_args)
                        print(f"   - Result: {result}")

        state["research_data"] = response.content
        state["messages"].append(response)
        state["next_agent"] = "end"

        return state


# Alternative: Configure tools at the workflow level
class ResearcherWithConfigurableTools(BaseAgent):
    """Agent that accepts tools as a parameter."""

    def __init__(
        self,
        tools: list = None,
        model_name: str = "claude-3-5-sonnet-20241022"
    ):
        super().__init__(
            config_file="researcher.md",
            model_name=model_name,
            temperature=0.3,
        )

        # 🎯 CONFIGURE TOOLS VIA PARAMETER
        self.tools = tools or []

        if self.tools:
            self.llm_with_tools = self.llm.bind_tools(self.tools)
        else:
            self.llm_with_tools = self.llm

    async def research(self, state: AgentState) -> AgentState:
        """Execute research with optional tools."""
        task = state["task"]

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Research the following task: {task}"),
        ]

        response = await self.llm_with_tools.ainvoke(messages)

        state["research_data"] = response.content
        state["messages"].append(response)
        state["next_agent"] = "writer"

        return state
