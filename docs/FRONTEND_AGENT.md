# Frontend Agent - React + Vite Development

The Frontend Agent is a specialized agent for generating modern React applications using Vite as the build tool.

## Overview

The Frontend Agent:
- Generates production-ready React components
- Uses Vite for fast development and optimized builds
- Follows React best practices and modern patterns
- Creates responsive, accessible user interfaces
- **Automatically creates project files on disk** (in `./output/` directory)
- Provides complete project setup including configuration files

## File Creation

**By default, the Frontend Agent automatically writes generated code to disk.**

- **Output Directory**: `./output/` (configurable)
- **Project Structure**: Automatically parses generated code and creates proper file structure
- **Project Naming**: Uses task description or custom name from state
- **README**: Automatically generates README.md with setup instructions

Example output location:
```
./output/task-dashboard/
├── src/
│   ├── components/
│   │   └── TaskList.jsx
│   ├── App.jsx
│   └── main.jsx
├── package.json
├── vite.config.js
├── index.html
└── README.md
```

To customize the output directory:
```python
workflow = create_frontend_workflow(output_dir="./my-projects")
```

To disable file writing (text output only):
```python
workflow = create_frontend_workflow(write_files=False)
```

## Configuration

The agent's behavior is configured via `src/agents/configs/frontend.md`, which includes:
- React best practices and patterns
- Vite configuration guidelines
- Code style conventions
- Component structure standards
- Performance and accessibility guidelines

## Usage

### Option 1: Full Workflow (Recommended)

Use the complete frontend development workflow that includes research, specification, and code generation:

```python
from src.graph.workflow import create_frontend_workflow

workflow = create_frontend_workflow(output_dir="./output")

initial_state = {
    "messages": [],
    "task": "Create a responsive task dashboard with React and Vite",
    "research_data": "",
    "final_output": "",
    "frontend_code": "",
    "output_path": "",
    "project_name": "task-dashboard",  # Optional: custom project name
    "next_agent": "researcher",
}

result = await workflow.ainvoke(initial_state)

# Access results
frontend_code = result["frontend_code"]  # Generated code as text
output_path = result["output_path"]      # Where files were created

print(f"Project created at: {output_path}")
```

**Workflow Steps:**
1. **Researcher Agent**: Analyzes requirements and gathers technical information
2. **Writer Agent**: Creates specifications and documentation
3. **Frontend Agent**: Generates React/Vite implementation

### Option 2: Direct Agent Usage

Use the Frontend Agent directly for quick code generation:

```python
from src.agents.frontend import FrontendAgent

# With file writing (default)
frontend_agent = FrontendAgent(output_dir="./output", write_files=True)

# Or without file writing (text output only)
# frontend_agent = FrontendAgent(write_files=False)

state = {
    "messages": [],
    "task": "Create a counter component with increment/decrement buttons",
    "research_data": "",
    "final_output": "",
    "frontend_code": "",
    "output_path": "",
    "project_name": "counter-app",
    "next_agent": "frontend",
}

result = await frontend_agent.develop(state)

frontend_code = result["frontend_code"]  # Generated code
output_path = result["output_path"]      # Project directory

# Run the project
# cd {output_path}
# npm install
# npm run dev
```

## Examples

### Example 1: Complete Workflow

Run the full frontend development workflow:

```bash
python examples/frontend_workflow_example.py
```

This example demonstrates a complete workflow for building a task management dashboard.

### Example 2: Direct Agent Usage

Use the frontend agent directly:

```bash
python examples/frontend_agent_example.py
```

This example shows how to generate a simple counter component.

## Generated Output

The Frontend Agent generates:

### 1. Component Files
- React functional components with hooks
- Proper imports and exports
- JSDoc comments for complex logic
- Clear prop interfaces

### 2. Configuration Files
- `vite.config.js` - Vite configuration
- `package.json` - Dependencies and scripts
- `.env.example` - Environment variables template

### 3. Style Files
- CSS or CSS Modules
- Component-specific styles
- Responsive design patterns

### 4. Documentation
- Setup instructions
- Component usage examples
- Environment variable requirements
- Notable dependencies

## Tech Stack

**Core:**
- React 18+ (functional components + hooks)
- Vite (build tool and dev server)

**Recommended Libraries:**
- React Router (routing)
- Axios or Fetch (API calls)
- Tailwind CSS or CSS Modules (styling)
- React Query (data fetching, optional)

## Code Style

### Component Naming
- **Components**: PascalCase (`UserProfile`, `TaskList`)
- **Functions**: camelCase (`handleClick`, `fetchData`)
- **Constants**: UPPER_SNAKE_CASE (`API_URL`, `MAX_ITEMS`)

### Component Structure
```jsx
import React, { useState, useEffect } from 'react';
import './ComponentName.css';

const ComponentName = ({ prop1, prop2 }) => {
  const [state, setState] = useState(initialValue);

  useEffect(() => {
    // Side effects
  }, [dependencies]);

  const handleAction = () => {
    // Event handler
  };

  return (
    <div className="component-name">
      {/* JSX content */}
    </div>
  );
};

export default ComponentName;
```

## Best Practices

### Performance
- Use `React.memo()` for expensive components
- Implement `useCallback` and `useMemo` appropriately
- Lazy load components when needed
- Optimize images and assets

### Accessibility
- Use semantic HTML elements
- Include ARIA labels where needed
- Ensure keyboard navigation
- Maintain proper color contrast

### State Management
- `useState` for local state
- `useContext` for shared state
- `useReducer` for complex state logic
- Consider Redux/Zustand for global state

### Code Quality
- Keep components under 200 lines
- Single responsibility principle
- Extract reusable logic into custom hooks
- Write self-documenting code

## Customization

### Modifying Agent Behavior

Edit `src/agents/configs/frontend.md` to customize:
- Framework preferences
- Styling approach
- State management patterns
- Component structure
- Code generation style

### Adjusting Temperature

The Frontend Agent uses `temperature=0.3` for consistent code generation. Adjust in `src/agents/frontend.py`:

```python
def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
    super().__init__(
        config_file="frontend.md",
        model_name=model_name,
        temperature=0.3,  # Lower = more consistent, Higher = more creative
    )
```

## Project Structure

Generated projects typically follow this structure:

```
project/
├── public/              # Static assets
├── src/
│   ├── components/      # React components
│   │   ├── ComponentName/
│   │   │   ├── ComponentName.jsx
│   │   │   └── ComponentName.css
│   │   └── ...
│   ├── hooks/          # Custom hooks
│   ├── utils/          # Utility functions
│   ├── styles/         # Global styles
│   ├── App.jsx         # Main app component
│   └── main.jsx        # Entry point
├── vite.config.js      # Vite configuration
├── package.json        # Dependencies
└── index.html          # HTML entry point
```

## Integration with Other Agents

### Researcher → Frontend
The Frontend Agent uses research data to understand:
- Technical requirements
- User needs
- Performance considerations
- Browser compatibility

### Writer → Frontend
The Frontend Agent uses specifications to:
- Implement required features
- Follow design guidelines
- Create proper documentation
- Structure components appropriately

## Common Use Cases

### 1. Dashboard Applications
```python
task = "Create an analytics dashboard with charts and data tables"
```

### 2. Form-Heavy Applications
```python
task = "Build a multi-step user registration form with validation"
```

### 3. E-commerce Interfaces
```python
task = "Create a product listing page with filters and sorting"
```

### 4. Admin Panels
```python
task = "Build an admin panel with user management and settings"
```

### 5. Landing Pages
```python
task = "Create a modern landing page with hero section and features"
```

## Troubleshooting

### Issue: Generated code doesn't match requirements
**Solution**: Provide more detailed task descriptions or include research data

### Issue: Dependencies are outdated
**Solution**: Edit `src/agents/configs/frontend.md` to specify version requirements

### Issue: Code style doesn't match project conventions
**Solution**: Update the code style section in the agent configuration

### Issue: Missing TypeScript support
**Solution**: Add TypeScript requirements to the task description or agent config

## Next Steps

1. **Run Examples**: Try the provided examples to see the agent in action
2. **Customize Config**: Edit `src/agents/configs/frontend.md` for your needs
3. **Integrate Workflow**: Use `create_frontend_workflow()` for complete development
4. **Extend Functionality**: Add custom tools or modify the agent implementation

## Resources

- [React Documentation](https://react.dev)
- [Vite Documentation](https://vitejs.dev)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Agent Configuration Pattern](./AGENT_CONFIG_PATTERN.md)
