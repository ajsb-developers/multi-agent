## Full-Stack Development with Multi-Agent System

Generate complete full-stack web applications with Database (Supabase), Backend API, and Frontend (React) using coordinated AI agents.

## Overview

The full-stack workflow orchestrates four specialized agents:

1. **Researcher Agent**: Analyzes requirements and gathers technical information
2. **Database Agent**: Designs Supabase schema with RLS policies
3. **Backend Agent**: Generates API code (Express/Node.js or FastAPI/Python)
4. **Frontend Agent**: Creates React/Vite application

## Quick Start

```bash
python examples/fullstack_workflow_example.py
```

This generates a complete task management application with authentication, CRUD operations, and a modern UI.

## Workflow Architecture

```
User Task
    ↓
Researcher Agent (analyzes requirements)
    ↓
Database Agent (designs Supabase schema)
    ↓
Backend Agent (generates API code)
    ↓
Frontend Agent (creates React UI)
    ↓
Three Project Directories Created:
- ./output/project-name-database/
- ./output/project-name-backend/
- ./output/project-name-frontend/
```

## Usage

### Basic Usage

```python
from src.graph.workflow import create_fullstack_workflow

# Create the workflow
workflow = create_fullstack_workflow(
    output_dir="./output",
    write_files=True,
    backend_framework="express"  # or "fastapi"
)

# Define your task
initial_state = {
    "messages": [],
    "task": "Create a blog platform with user auth, posts, and comments",
    "research_data": "",
    "final_output": "",
    "database_schema": "",
    "backend_code": "",
    "frontend_code": "",
    "output_path": "",
    "database_output_path": "",
    "backend_output_path": "",
    "project_name": "blog-platform",
    "next_agent": "researcher",
}

# Run the workflow
result = await workflow.ainvoke(initial_state)

# Access generated code
print(f"Database: {result['database_output_path']}")
print(f"Backend: {result['backend_output_path']}")
print(f"Frontend: {result['output_path']}")
```

### Configuration Options

```python
workflow = create_fullstack_workflow(
    output_dir="./my-projects",        # Where to create projects
    write_files=True,                  # Auto-create files
    backend_framework="express"        # "express" or "fastapi"
)
```

## Generated Project Structure

```
output/
├── project-name-database/
│   ├── migration.sql              # Supabase migration
│   ├── schema-docs.md             # Schema documentation
│   └── README.md                  # Setup instructions
│
├── project-name-backend/
│   ├── src/
│   │   ├── routes/                # API routes
│   │   ├── controllers/           # Business logic
│   │   ├── middleware/            # Auth, validation
│   │   ├── services/              # Supabase integration
│   │   └── server.ts              # Server setup
│   ├── package.json               # Dependencies
│   ├── tsconfig.json              # TypeScript config
│   ├── .env.example               # Environment template
│   └── README.md                  # Setup instructions
│
└── project-name-frontend/
    ├── src/
    │   ├── components/            # React components
    │   ├── pages/                 # Page components
    │   ├── hooks/                 # Custom hooks
    │   ├── lib/                   # Supabase client
    │   ├── App.jsx                # Main app
    │   └── main.jsx               # Entry point
    ├── package.json               # Dependencies
    ├── vite.config.js             # Vite config
    ├── .env.example               # Environment template
    └── README.md                  # Setup instructions
```

## Stack Details

### Database (Supabase)
- **Platform**: Supabase (PostgreSQL)
- **Auth**: Supabase Auth (JWT)
- **Security**: Row Level Security (RLS)
- **Storage**: Supabase Storage (for files)
- **Realtime**: Optional real-time subscriptions

### Backend Options

#### Option 1: Node.js + Express (Default)
```python
workflow = create_fullstack_workflow(backend_framework="express")
```

**Stack**:
- Runtime: Node.js 18+
- Framework: Express.js
- Language: TypeScript
- Database: @supabase/supabase-js
- Validation: Zod
- Auth: Supabase Auth

#### Option 2: Python + FastAPI
```python
workflow = create_fullstack_workflow(backend_framework="fastapi")
```

**Stack**:
- Runtime: Python 3.10+
- Framework: FastAPI
- Database: supabase-py
- Validation: Pydantic
- Auth: Supabase Auth

### Frontend
- **Framework**: React 18+
- **Build Tool**: Vite
- **Language**: JavaScript/TypeScript
- **Styling**: CSS Modules / Tailwind CSS
- **Database**: @supabase/supabase-js
- **Router**: React Router (when needed)

## Setup Instructions

### 1. Create Supabase Project

```bash
# Go to https://supabase.com
# Create a new project
# Note your:
# - Project URL
# - Anon (public) key
# - Service (secret) key
```

### 2. Run Database Migration

```bash
cd output/project-name-database

# Copy the migration.sql content
# Go to Supabase Dashboard → SQL Editor
# Paste and execute the migration
```

### 3. Setup Backend

#### Express (Node.js)
```bash
cd output/project-name-backend

# Copy environment file
cp .env.example .env

# Edit .env with your Supabase credentials
SUPABASE_URL=your_project_url
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_key

# Install dependencies
npm install

# Start development server
npm run dev

# Backend will run on http://localhost:3000
```

#### FastAPI (Python)
```bash
cd output/project-name-backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Copy environment file
cp .env.example .env

# Edit .env with your credentials

# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn app.main:app --reload

# Backend will run on http://localhost:8000
```

### 4. Setup Frontend

```bash
cd output/project-name-frontend

# Copy environment file
cp .env.example .env

# Edit .env
VITE_SUPABASE_URL=your_project_url
VITE_SUPABASE_ANON_KEY=your_anon_key
VITE_API_URL=http://localhost:3000  # or :8000 for FastAPI

# Install dependencies
npm install

# Start development server
npm run dev

# Frontend will run on http://localhost:5173
```

## Example Use Cases

### 1. Task Management App
```python
task = "Create a task manager with user auth, tasks CRUD, and status filtering"
```

**Generated**:
- User authentication (signup/login)
- Tasks table with user ownership
- CRUD API endpoints
- React UI with task list and forms

### 2. Blog Platform
```python
task = "Build a blog with posts, comments, and user profiles"
```

**Generated**:
- Users and profiles tables
- Posts and comments with relationships
- Blog API with pagination
- React frontend with post editor

### 3. E-commerce Store
```python
task = "Create an online store with products, cart, and checkout"
```

**Generated**:
- Products, cart, orders tables
- Shopping cart API
- Product listing and cart UI
- Checkout flow (integration ready)

### 4. Social Media App
```python
task = "Build a social network with posts, follows, and feed"
```

**Generated**:
- Users, posts, follows tables
- Social feed API
- Timeline and profile UI
- Follow/unfollow functionality

## Features Included

### Authentication & Authorization
- User signup and login via Supabase Auth
- JWT token validation
- Row Level Security (RLS) policies
- Protected API routes
- Auth context in frontend

### CRUD Operations
- Create, Read, Update, Delete for all resources
- Proper HTTP methods (GET, POST, PUT, DELETE)
- Input validation on backend
- Error handling

### Security
- SQL injection protection (Supabase parameterized queries)
- XSS protection (React sanitization)
- CSRF protection
- CORS configuration
- Environment variables for secrets
- RLS policies in database

### Best Practices
- TypeScript/Type hints
- Error handling
- Input validation
- Async/await patterns
- Component composition
- Separation of concerns

## Customization

### Custom Project Name
```python
initial_state = {
    "project_name": "my-awesome-app",
    # ...
}
# Generates:
# - my-awesome-app-database/
# - my-awesome-app-backend/
# - my-awesome-app-frontend/
```

### Backend Framework
```python
# Use Express (Node.js + TypeScript)
workflow = create_fullstack_workflow(backend_framework="express")

# Use FastAPI (Python)
workflow = create_fullstack_workflow(backend_framework="fastapi")
```

### Output Directory
```python
workflow = create_fullstack_workflow(output_dir="./projects")
```

### Disable File Writing
```python
workflow = create_fullstack_workflow(write_files=False)
# Returns code as text only
```

## Agent Details

### Database Agent
**Configuration**: `src/agents/configs/database.md`

**Generates**:
- SQL migration files
- Table schemas with proper types
- Foreign key relationships
- RLS policies for security
- Indexes for performance
- Triggers (e.g., updated_at)
- Storage bucket configuration
- Seed data (optional)

**Output**: `./output/project-name-database/`

### Backend Agent
**Configuration**: `src/agents/configs/backend.md`

**Generates**:
- Express or FastAPI server setup
- API routes (RESTful)
- Controllers/Services
- Supabase integration
- Authentication middleware
- Input validation
- Error handling
- TypeScript types / Pydantic models

**Output**: `./output/project-name-backend/`

### Frontend Agent
**Configuration**: `src/agents/configs/frontend.md`

**Generates**:
- React components
- Vite configuration
- Supabase client setup
- Authentication flow
- API integration
- Routing (if needed)
- Form handling
- Responsive UI

**Output**: `./output/project-name-frontend/`

## Troubleshooting

### Backend won't start
- Check .env file has correct Supabase credentials
- Ensure dependencies are installed
- Check port 3000 (Express) or 8000 (FastAPI) is available

### Frontend can't connect to backend
- Check VITE_API_URL in frontend .env
- Ensure backend is running
- Check CORS configuration in backend

### Database errors
- Verify migration ran successfully in Supabase
- Check RLS policies are enabled
- Ensure auth is configured

### Authentication not working
- Verify Supabase URL and keys are correct
- Check auth middleware in backend
- Ensure frontend is sending tokens

## Advanced Configuration

### Add MCP for External Data
```python
# See docs/MCP_INTEGRATION.md
# Add MCP to researcher for external context
from src.agents.researcher_with_mcp import ResearcherWithMCP

researcher = ResearcherWithMCP(mcp_servers=mcp_config)
```

### Custom Agent Configuration
Edit agent markdown files:
- `src/agents/configs/database.md`
- `src/agents/configs/backend.md`
- `src/agents/configs/frontend.md`

### Add Custom Tools
```python
# See docs/CONFIGURING_TOOLS.md
from src.tools.my_tool import MyTool

class CustomBackendAgent(BackendAgent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.my_tool = MyTool()
```

## Production Deployment

### Database
- Supabase is production-ready
- Enable connection pooling
- Set up backups
- Configure auth email templates

### Backend
- Use production environment variables
- Enable HTTPS only
- Set up proper CORS
- Add rate limiting
- Use process manager (PM2/supervisor)
- Deploy to: Vercel, Railway, Render, AWS, etc.

### Frontend
- Build for production: `npm run build`
- Deploy static files to: Vercel, Netlify, Cloudflare Pages
- Configure environment variables
- Enable HTTPS

## Examples

See `examples/` directory:
- `fullstack_workflow_example.py` - Complete full-stack workflow
- `frontend_workflow_example.py` - Frontend only
- `frontend_agent_example.py` - Direct agent usage

## Related Documentation

- [Agent Configuration Pattern](./AGENT_CONFIG_PATTERN.md)
- [Frontend Agent](./FRONTEND_AGENT.md)
- [Configuring Tools](./CONFIGURING_TOOLS.md)
- [MCP Integration](./MCP_INTEGRATION.md)
- [Quick Reference](./QUICK_REFERENCE.md)

## Getting Help

- Check generated README.md files in each project
- Review agent configuration files
- See examples for common patterns
- Customize agents via markdown config files
