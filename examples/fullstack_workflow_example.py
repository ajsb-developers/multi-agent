"""Example: Full-stack web application development workflow.

This example demonstrates a complete multi-agent workflow for building
a full-stack web application with:
1. Researcher: Analyzes requirements
2. Database: Designs Supabase schema
3. Backend: Generates API code (Express/FastAPI)
4. Frontend: Generates React/Vite code
"""

import asyncio
import os
from dotenv import load_dotenv

from src.graph.workflow import create_fullstack_workflow
from src.graph.state import AgentState

load_dotenv()


async def main():
    """Run the full-stack development workflow."""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found in environment variables.")
        print("Please set it in your .env file or export it in your shell.")
        return

    # Create the full-stack workflow
    # backend_framework options: "express" (Node.js) or "fastapi" (Python)
    workflow = create_fullstack_workflow(
        output_dir="./output",
        write_files=True,
        backend_framework="express"  # or "fastapi"
    )

    # Define the task - create a full-stack task management application
    initial_state: AgentState = {
        "messages": [],
        "task": """Create a full-stack task management web application with:

Features:
- User authentication (signup, login, logout)
- Create, read, update, delete tasks
- Mark tasks as complete/incomplete
- Filter tasks by status
- User profile management

Requirements:
- Frontend: React with Vite, modern UI, responsive design
- Backend: RESTful API with proper authentication
- Database: Supabase with proper schema and RLS policies
- Security: Row-level security, JWT authentication via Supabase Auth
- Validation: Input validation on both frontend and backend

The app should be production-ready with proper error handling.""",
        "research_data": "",
        "final_output": "",
        "database_schema": "",
        "backend_code": "",
        "frontend_code": "",
        "output_path": "",
        "database_output_path": "",
        "backend_output_path": "",
        "project_name": "task-manager",  # Custom project name
        "next_agent": "researcher",
    }

    print("=" * 80)
    print("FULL-STACK DEVELOPMENT WORKFLOW")
    print("=" * 80)
    print(f"\nProject: {initial_state['project_name']}")
    print(f"\nTask: {initial_state['task'][:200]}...")
    print("\nStarting multi-agent workflow...")
    print("-" * 80)

    # Execute the workflow
    print("\n🔍 Phase 1: Research & Analysis")
    print("   Analyzing requirements and gathering technical information...")

    result = await workflow.ainvoke(initial_state)

    # Display results
    print("\n\n" + "=" * 80)
    print("WORKFLOW COMPLETE")
    print("=" * 80)

    print("\n📊 RESEARCH FINDINGS")
    print("-" * 80)
    research = result.get("research_data", "")
    print(research[:500] + "..." if len(research) > 500 else research)

    print("\n\n💾 DATABASE SCHEMA")
    print("-" * 80)
    db_schema = result.get("database_schema", "")
    # Show first part of schema
    schema_preview = db_schema[:800] if db_schema else "No schema generated"
    print(schema_preview + ("..." if len(db_schema) > 800 else ""))

    print("\n\n⚙️  BACKEND API")
    print("-" * 80)
    backend = result.get("backend_code", "")
    backend_preview = backend[:600] if backend else "No backend code generated"
    print(backend_preview + ("..." if len(backend) > 600 else ""))

    print("\n\n💻 FRONTEND CODE")
    print("-" * 80)
    frontend = result.get("frontend_code", "")
    frontend_preview = frontend[:600] if frontend else "No frontend code generated"
    print(frontend_preview + ("..." if len(frontend) > 600 else ""))

    # Show output paths
    print("\n\n📂 PROJECT LOCATIONS")
    print("-" * 80)

    db_path = result.get("database_output_path", "")
    backend_path = result.get("backend_output_path", "")
    frontend_path = result.get("output_path", "")

    if db_path:
        print(f"\n📁 Database: {db_path}")
        print("   - Contains SQL migrations and schema documentation")
        print("   - Run migrations in Supabase SQL Editor")

    if backend_path:
        print(f"\n📁 Backend: {backend_path}")
        print("   - Contains API server code")
        print(f"   - To run:")
        print(f"     cd {backend_path}")
        print("     npm install  # or: pip install -r requirements.txt")
        print("     npm run dev  # or: uvicorn app.main:app --reload")

    if frontend_path:
        print(f"\n📁 Frontend: {frontend_path}")
        print("   - Contains React/Vite application")
        print(f"   - To run:")
        print(f"     cd {frontend_path}")
        print("     npm install")
        print("     npm run dev")

    print("\n\n🚀 NEXT STEPS")
    print("-" * 80)
    print("""
1. Set up Supabase:
   - Create a project at https://supabase.com
   - Run the database migration SQL
   - Note your project URL and anon key

2. Configure Backend:
   - Copy .env.example to .env in backend directory
   - Add Supabase credentials
   - Install dependencies and start server

3. Configure Frontend:
   - Copy .env.example to .env in frontend directory
   - Add backend API URL and Supabase credentials
   - Install dependencies and start dev server

4. Test the application:
   - Open frontend in browser (usually http://localhost:5173)
   - Sign up for a new account
   - Start creating tasks!
    """)

    print("=" * 80)
    print("Full-stack application generated successfully!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
