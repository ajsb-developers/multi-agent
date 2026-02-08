"""Database agent implementation for Supabase schema design."""

import re
from datetime import datetime
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.base import BaseAgent
from src.graph.state import AgentState
from src.tools.file_writer import CodeFileWriter


class DatabaseAgent(BaseAgent):
    """Agent responsible for generating Supabase database schemas."""

    def __init__(
        self,
        model_name: str = "claude-3-5-sonnet-20241022",
        output_dir: str = "./output",
        write_files: bool = True,
    ):
        """Initialize the database agent.

        Args:
            model_name: Claude model to use
            output_dir: Directory to write generated projects
            write_files: Whether to automatically write files to disk
        """
        super().__init__(
            config_file="database.md",
            model_name=model_name,
            temperature=0.1,  # Very low temperature for precise schema generation
        )
        self.write_files = write_files
        if write_files:
            self.file_writer = CodeFileWriter(base_output_dir=output_dir)

    async def design(self, state: AgentState) -> AgentState:
        """Generate database schema based on requirements."""
        task = state["task"]
        research_data = state.get("research_data", "")

        # Build context from previous agent outputs
        context_parts = []
        if research_data:
            context_parts.append(f"Research findings:\n{research_data}")

        context = "\n\n".join(context_parts) if context_parts else "No additional context."

        prompt = f"""Task: {task}

{context}

Design a complete Supabase database schema using PostgreSQL.

Include:
1. SQL migration file with all table definitions
2. Proper column types and constraints
3. Foreign key relationships
4. Row Level Security (RLS) policies for all tables
5. Indexes for performance
6. Triggers for updated_at columns
7. Storage bucket configuration (if file uploads needed)
8. Seed data for testing (optional)
9. Setup instructions for Supabase
10. Entity Relationship Diagram (text format)

Requirements:
- Use UUID for primary keys
- Include created_at and updated_at timestamps
- Enable RLS on all tables
- Use proper naming conventions (snake_case)
- Add user_id foreign key for user-owned data
- Create appropriate indexes
- Document all tables and relationships

Ensure the schema is normalized and follows PostgreSQL/Supabase best practices."""

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=prompt),
        ]

        response = await self.llm.ainvoke(messages)

        state["database_schema"] = response.content
        state["messages"].append(response)

        # Write files to disk if enabled
        if self.write_files:
            # Generate project name
            project_name = state.get("project_name", "")
            if project_name:
                # Append -database to the project name
                db_project_name = f"{project_name}-database"
            else:
                db_project_name = self._generate_project_name(task)

            try:
                result = self.file_writer.write_project(
                    content=response.content,
                    project_name=db_project_name,
                    overwrite=True,
                )

                # Create README with setup instructions
                self.file_writer.create_readme(
                    project_path=result["output_path"],
                    content=response.content,
                    task_description=task,
                )

                state["database_output_path"] = result["output_path"]
                print(f"\n✅ Database files created in: {result['output_path']}")
                print(f"📁 Created {result.get('file_count', 0)} files")
            except Exception as e:
                print(f"\n⚠️  Warning: Could not write database files to disk: {e}")
                state["database_output_path"] = ""
        else:
            state["database_output_path"] = ""

        # Database agent typically runs first or early
        # Route to backend next
        state["next_agent"] = "backend"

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
            r'(?:create|build|make|develop)\s+(?:a\s+)?([a-z0-9-\s]+?)(?:\s+database|\s+schema|\s+with|\s+using|$)',
            r'([a-z0-9-\s]+?)(?:\s+database|\s+schema|\s+application)',
        ]

        for pattern in patterns:
            match = re.search(pattern, task.lower())
            if match:
                name = match.group(1).strip()
                # Clean up the name
                name = re.sub(r'[^\w\s-]', '', name)
                name = re.sub(r'[\s]+', '-', name)
                if len(name) > 3:
                    return f"{name[:50]}-database"

        # Fallback to timestamp
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"supabase-schema-{timestamp}"
