"""File writer tool for saving generated code to disk."""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple


class CodeFileWriter:
    """Utility for parsing and writing generated code to disk."""

    def __init__(self, base_output_dir: str = "./output"):
        """Initialize the file writer.

        Args:
            base_output_dir: Base directory for output projects
        """
        self.base_output_dir = Path(base_output_dir)
        self.base_output_dir.mkdir(exist_ok=True)

    def parse_code_blocks(self, content: str) -> List[Tuple[str, str]]:
        """Parse markdown content for code blocks with file paths.

        Looks for patterns like:
        - **path/to/file.ext**
        - `path/to/file.ext`
        - # File: path/to/file.ext
        followed by a code block

        Args:
            content: Markdown content with code blocks

        Returns:
            List of (file_path, code_content) tuples
        """
        files = []

        # Pattern 1: **path/to/file.ext** followed by code block
        pattern1 = r'\*\*([^*]+\.[a-zA-Z]+)\*\*\s*\n```[\w]*\n(.*?)```'
        matches1 = re.findall(pattern1, content, re.DOTALL)
        files.extend(matches1)

        # Pattern 2: `path/to/file.ext` followed by code block
        pattern2 = r'`([^`]+\.[a-zA-Z]+)`\s*\n```[\w]*\n(.*?)```'
        matches2 = re.findall(pattern2, content, re.DOTALL)
        files.extend(matches2)

        # Pattern 3: # File: path/to/file.ext or ### path/to/file.ext
        pattern3 = r'#{1,3}\s*(?:File:\s*)?([^\n]+\.[a-zA-Z]+)\s*\n```[\w]*\n(.*?)```'
        matches3 = re.findall(pattern3, content, re.DOTALL)
        files.extend(matches3)

        # Pattern 4: File: path or Filename: path
        pattern4 = r'(?:File(?:name)?:\s*)([^\n]+\.[a-zA-Z]+)\s*\n```[\w]*\n(.*?)```'
        matches4 = re.findall(pattern4, content, re.DOTALL)
        files.extend(matches4)

        # Clean up file paths and deduplicate
        cleaned_files = []
        seen_paths = set()

        for file_path, code in files:
            # Clean the file path
            file_path = file_path.strip()
            file_path = file_path.replace('`', '')
            file_path = file_path.replace('*', '')

            # Skip if we've already seen this path
            if file_path in seen_paths:
                continue

            seen_paths.add(file_path)
            cleaned_files.append((file_path, code.strip()))

        return cleaned_files

    def write_project(
        self, content: str, project_name: str, overwrite: bool = False
    ) -> Dict[str, str]:
        """Parse content and write files to a project directory.

        Args:
            content: Generated code content with markdown formatting
            project_name: Name of the project directory
            overwrite: Whether to overwrite existing project

        Returns:
            Dict with 'output_path' and 'files_created' keys

        Raises:
            FileExistsError: If project exists and overwrite=False
        """
        project_path = self.base_output_dir / project_name

        # Check if project exists
        if project_path.exists() and not overwrite:
            raise FileExistsError(
                f"Project '{project_name}' already exists at {project_path}. "
                "Use overwrite=True to replace it."
            )

        # Create project directory
        project_path.mkdir(parents=True, exist_ok=True)

        # Parse code blocks
        files = self.parse_code_blocks(content)

        if not files:
            # If no structured files found, create a single output file
            output_file = project_path / "generated_code.txt"
            output_file.write_text(content)
            return {
                "output_path": str(project_path),
                "files_created": [str(output_file)],
                "message": "No structured code blocks found. Saved as text file.",
            }

        # Write each file
        created_files = []
        for file_path, code in files:
            # Create full path
            full_path = project_path / file_path

            # Create parent directories if needed
            full_path.parent.mkdir(parents=True, exist_ok=True)

            # Write file
            full_path.write_text(code)
            created_files.append(str(full_path.relative_to(project_path)))

        return {
            "output_path": str(project_path),
            "files_created": created_files,
            "file_count": len(created_files),
        }

    def create_readme(
        self, project_path: str, content: str, task_description: str = ""
    ) -> str:
        """Create a README.md file in the project with setup instructions.

        Args:
            project_path: Path to the project directory
            content: Generated content that may contain setup instructions
            task_description: Original task description

        Returns:
            Path to created README
        """
        readme_path = Path(project_path) / "README.md"

        # Try to extract setup instructions from content
        setup_match = re.search(
            r'##?\s*Setup(?:\s+Instructions)?:?\s*\n(.*?)(?=\n##|\Z)',
            content,
            re.DOTALL | re.IGNORECASE,
        )

        readme_content = f"# Generated React + Vite Project\n\n"

        if task_description:
            readme_content += f"## Task\n\n{task_description}\n\n"

        if setup_match:
            readme_content += f"## Setup Instructions\n\n{setup_match.group(1).strip()}\n\n"
        else:
            readme_content += """## Setup Instructions

1. Install dependencies:
   ```bash
   npm install
   ```

2. Run development server:
   ```bash
   npm run dev
   ```

3. Build for production:
   ```bash
   npm run build
   ```

"""

        readme_content += f"\n---\n\n*Generated by Multi-Agent System*\n"

        readme_path.write_text(readme_content)
        return str(readme_path)
