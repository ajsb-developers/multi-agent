"""Example tools that can be used by agents via LLM function calling."""

from langchain_core.tools import tool


@tool
def search_documentation(query: str) -> str:
    """Search documentation for React, Vite, or web development topics.

    Args:
        query: The search query

    Returns:
        Documentation results
    """
    # Implementation would go here
    return f"Documentation results for: {query}"


@tool
def validate_package_name(package_name: str) -> dict:
    """Check if an npm package name is valid and available.

    Args:
        package_name: The npm package name to validate

    Returns:
        Dict with validation results
    """
    # Implementation would go here
    return {
        "valid": True,
        "available": True,
        "package_name": package_name
    }


@tool
def fetch_api_data(endpoint: str) -> str:
    """Fetch data from an API endpoint.

    Args:
        endpoint: The API endpoint URL

    Returns:
        API response data
    """
    # Implementation would go here
    return f"Data from {endpoint}"
