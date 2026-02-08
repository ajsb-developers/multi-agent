"""Frontend agent implementation for React/Vite development."""

import re
from datetime import datetime
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.base import BaseAgent
from src.graph.state import AgentState
from src.tools.file_writer import CodeFileWriter


class FrontendAgent(BaseAgent):
    """Agent responsible for generating React/Vite frontend code."""

    def __init__(
        self,
        model_name: str = "claude-3-5-sonnet-20241022",
        output_dir: str = "./output",
        write_files: bool = True,
    ):
        """Initialize the frontend agent.

        Args:
            model_name: Claude model to use
            output_dir: Directory to write generated projects
            write_files: Whether to automatically write files to disk
        """
        super().__init__(
            config_file="frontend.md",
            model_name=model_name,
            temperature=0.3,  # Lower temperature for more consistent code generation
        )
        self.write_files = write_files
        if write_files:
            self.file_writer = CodeFileWriter(base_output_dir=output_dir)

    async def develop(self, state: AgentState) -> AgentState:
        """Generate frontend code based on requirements."""
        task = state["task"]
        research_data = state.get("research_data", "")
        content = state.get("final_output", "")

        # Build context from previous agent outputs
        context_parts = []
        if research_data:
            context_parts.append(f"Research findings:\n{research_data}")
        if content:
            context_parts.append(f"Content requirements:\n{content}")

        context = "\n\n".join(context_parts) if context_parts else "No additional context."

        prompt = f"""Task: {task}

{context}

Generate a complete React + Vite frontend implementation. Include:
1. Component code (React functional components)
2. Vite configuration
3. Package.json with dependencies
4. Any necessary styles or utility files
5. Setup instructions

Ensure the code follows best practices and is production-ready."""

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=prompt),
        ]

        response = await self.llm.ainvoke(messages)

        state["frontend_code"] = response.content
        state["messages"].append(response)

        # Write files to disk if enabled
        if self.write_files:
            # Generate project name from task or use timestamp
            project_name = state.get("project_name", "")
            if not project_name:
                # Extract project name from task or use timestamp
                project_name = self._generate_project_name(task)
                state["project_name"] = project_name

            try:
                result = self.file_writer.write_project(
                    content=response.content,
                    project_name=project_name,
                    overwrite=True,
                )

                # Also create README with setup instructions
                self.file_writer.create_readme(
                    project_path=result["output_path"],
                    content=response.content,
                    task_description=task,
                )

                state["output_path"] = result["output_path"]
                print(f"\n✅ Files created in: {result['output_path']}")
                print(f"📁 Created {result.get('file_count', 0)} files")
            except Exception as e:
                print(f"\n⚠️  Warning: Could not write files to disk: {e}")
                state["output_path"] = ""
        else:
            state["output_path"] = ""

        state["next_agent"] = "end"

        return state

    def _generate_project_name(self, task: str) -> str:
        """Generate a project name from the task description.

        Args:
            task: Task description

        Returns:
            Sanitized project name
        """
        # Try to extract a meaningful name from the task
        # Look for words like "create", "build", "make" followed by project name
        patterns = [
            r'(?:create|build|make|develop)\s+(?:a\s+)?([a-z0-9-\s]+?)(?:\s+app|\s+application|\s+with|\s+using|$)',
            r'([a-z0-9-\s]+?)(?:\s+app|\s+application|\s+dashboard|\s+interface)',
        ]

        for pattern in patterns:
            match = re.search(pattern, task.lower())
            if match:
                name = match.group(1).strip()
                # Clean up the name
                name = re.sub(r'[^\w\s-]', '', name)
                name = re.sub(r'[\s]+', '-', name)
                if len(name) > 3:  # Only use if it's meaningful
                    return name[:50]  # Limit length

        # Fallback to timestamp
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"react-app-{timestamp}"
