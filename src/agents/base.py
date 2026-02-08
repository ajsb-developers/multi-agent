"""Base agent class with configuration loading."""

import os
from pathlib import Path
from typing import Optional

from langchain_anthropic import ChatAnthropic


class BaseAgent:
    """Base class for agents with markdown configuration support."""

    def __init__(
        self,
        config_file: str,
        model_name: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0,
    ):
        """Initialize agent with configuration from markdown file.

        Args:
            config_file: Path to markdown configuration file (relative to agents/configs/)
            model_name: Claude model to use
            temperature: Sampling temperature
        """
        self.llm = ChatAnthropic(model=model_name, temperature=temperature)
        self.system_prompt = self._load_config(config_file)

    def _load_config(self, config_file: str) -> str:
        """Load agent configuration from markdown file.

        Args:
            config_file: Filename of the config (e.g., 'researcher.md')

        Returns:
            Content of the markdown file as the system prompt
        """
        config_path = Path(__file__).parent / "configs" / config_file

        if not config_path.exists():
            raise FileNotFoundError(
                f"Agent configuration file not found: {config_path}"
            )

        with open(config_path, "r") as f:
            return f.read()

    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent."""
        return self.system_prompt
