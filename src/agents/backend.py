"""Backend agent implementation for API/webservice development."""

import re
from datetime import datetime
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.base import BaseAgent
from src.graph.state import AgentState
from src.tools.file_writer import CodeFileWriter


class BackendAgent(BaseAgent):
    """Agent responsible for generating backend API code."""

    def __init__(
        self,
        model_name: str = "claude-opus-4-5-20251101",
        output_dir: str = "./output",
        write_files: bool = True,
        framework: str = "express",  # express, fastapi
    ):
        """Initialize the backend agent.

        Args:
            model_name: Claude model to use
            output_dir: Directory to write generated projects
            write_files: Whether to automatically write files to disk
            framework: Backend framework (express, fastapi)
        """
        super().__init__(
            config_file="backend.md",
            model_name=model_name,
            temperature=0.2,  # Low temperature for consistent code generation
        )
        self.write_files = write_files
        self.framework = framework.lower()
        if write_files:
            self.file_writer = CodeFileWriter(base_output_dir=output_dir)

    async def develop(self, state: AgentState) -> AgentState:
        """Generate backend code based on requirements."""
        task = state["task"]
        research_data = state.get("research_data", "")
        database_schema = state.get("database_schema", "")

        # Build context from previous agent outputs
        context_parts = []
        if research_data:
            context_parts.append(f"Research findings:\n{research_data}")
        if database_schema:
            context_parts.append(f"Database schema:\n{database_schema}")

        context = "\n\n".join(context_parts) if context_parts else "No additional context."

        # Framework-specific instructions
        framework_instruction = {
            "express": "Use Node.js with Express and TypeScript",
            "fastapi": "Use Python with FastAPI",
        }.get(self.framework, "Use Node.js with Express and TypeScript")

        prompt = f"""Task: {task}

{context}

Generate a complete backend API implementation. {framework_instruction}.

Include:
1. Server setup and configuration
2. API routes with CRUD operations
3. Supabase integration
4. Authentication middleware
5. Input validation
6. Error handling
7. Configuration files (package.json/requirements.txt, .env.example)
8. Setup and deployment instructions

Structure the backend with:
- Clear separation of concerns (routes, controllers, services)
- Proper TypeScript types or Python type hints
- Security best practices
- RESTful API design

Ensure the code is production-ready and follows best practices."""

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=prompt),
        ]

        response = await self.llm.ainvoke(messages)

        state["backend_code"] = response.content
        state["messages"].append(response)

        # Write files to disk if enabled
        if self.write_files:
            # Generate project name
            project_name = state.get("project_name", "")
            if project_name:
                # Append -backend to the project name
                backend_project_name = f"{project_name}-backend"
            else:
                backend_project_name = self._generate_project_name(task)

            try:
                result = self.file_writer.write_project(
                    content=response.content,
                    project_name=backend_project_name,
                    overwrite=True,
                )

                # Create README with setup instructions
                self.file_writer.create_readme(
                    project_path=result["output_path"],
                    content=response.content,
                    task_description=task,
                )

                state["backend_output_path"] = result["output_path"]
                print(f"\n✅ Backend files created in: {result['output_path']}")
                print(f"📁 Created {result.get('file_count', 0)} files")
            except Exception as e:
                print(f"\n⚠️  Warning: Could not write backend files to disk: {e}")
                state["backend_output_path"] = ""
        else:
            state["backend_output_path"] = ""

        state["next_agent"] = "frontend"

        return state

    def _generate_project_name(self, task: str) -> str:
        """Generate a project name from the task description.

        Args:
            task: Task description

        Returns:
            Sanitized project name
        """
        # Try to extract a meaningful name from the task
        patterns = [
            r'(?:create|build|make|develop)\s+(?:a\s+)?([a-z0-9-\s]+?)(?:\s+api|\s+backend|\s+service|\s+with|\s+using|$)',
            r'([a-z0-9-\s]+?)(?:\s+api|\s+backend|\s+service|\s+application)',
        ]

        for pattern in patterns:
            match = re.search(pattern, task.lower())
            if match:
                name = match.group(1).strip()
                # Clean up the name
                name = re.sub(r'[^\w\s-]', '', name)
                name = re.sub(r'[\s]+', '-', name)
                if len(name) > 3:
                    return f"{name[:50]}-backend"

        # Fallback to timestamp
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"api-backend-{timestamp}"
