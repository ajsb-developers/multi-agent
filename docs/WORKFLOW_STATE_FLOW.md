# Workflow State Flow - How Agents Consume State

## Overview

This document explains exactly how the multi-agent workflow consumes and processes state data.

**Short Answer:**
- The workflow receives **ALL state at once** (entire dictionary)
- Agents receive **ALL state** but read **piecemeal** (only what they need)
- State **accumulates** as it flows through agents

---

## 📦 Step-by-Step Execution

### 1. Initial State is Passed (fullstack_workflow_example.py:81)

```python
# Line 81 - The ENTIRE state dictionary is passed
result = await workflow.ainvoke(initial_state)
```

**At this moment, the workflow receives:**

```python
{
    "messages": [],
    "task": "Create a full-stack task management web application...",
    "research_data": "",           # Empty - will be filled
    "database_schema": "",          # Empty - will be filled
    "backend_code": "",             # Empty - will be filled
    "frontend_code": "",            # Empty - will be filled
    "output_path": "",              # Empty - will be filled
    "database_output_path": "",     # Empty - will be filled
    "backend_output_path": "",      # Empty - will be filled
    "project_name": "task-manager",
    "next_agent": "researcher"      # Starting point
}
```

**The workflow stores this entire dictionary in memory.**

---

### 2. Researcher Agent Receives Entire State

**File:** `src/agents/researcher.py:19-34`

```python
async def research(self, state: AgentState) -> AgentState:
    """Execute research on the given task."""
    # LINE 21 - But only READS what it needs
    task = state["task"]  # Reads "task"

    messages = [
        SystemMessage(content=self.system_prompt),
        HumanMessage(content=f"Research the following task: {task}"),
    ]

    response = await self.llm.ainvoke(messages)

    # WRITES to state
    state["research_data"] = response.content  # Fills research_data
    state["messages"].append(response)          # Adds to messages
    state["next_agent"] = "writer"             # Sets routing

    # Returns ENTIRE modified state
    return state
```

**What the researcher can access:**
- ✅ Reads: `state["task"]`
- ✅ Writes: `state["research_data"]`, `state["messages"]`, `state["next_agent"]`
- ✅ Could read (but doesn't): `state["project_name"]`, `state["database_schema"]`, etc.

**State after Researcher:**
```python
{
    "task": "Create task app...",
    "research_data": "# Architecture Analysis\nMonolith pattern...",  # ✅ FILLED
    "database_schema": "",          # Still empty
    "backend_code": "",             # Still empty
    "frontend_code": "",            # Still empty
    "project_name": "task-manager",
    "next_agent": "writer",         # ✅ UPDATED
    "messages": [...]               # ✅ UPDATED
}
```

---

### 3. Database Agent Receives Updated State

**File:** `src/agents/database.py:39-68`

```python
async def design(self, state: AgentState) -> AgentState:
    """Generate database schema based on requirements."""
    # READS multiple fields
    task = state["task"]                          # Line 39
    research_data = state.get("research_data", "") # Line 40

    # Build context from previous agent outputs
    context_parts = []
    if research_data:
        context_parts.append(f"Research findings:\n{research_data}")

    context = "\n\n".join(context_parts)

    prompt = f"""Task: {task}

{context}

Design a complete Supabase database schema using PostgreSQL.
...
"""

    response = await self.llm.ainvoke(messages)

    # WRITES new data
    state["database_schema"] = response.content
    state["database_output_path"] = result["output_path"]
    state["next_agent"] = "backend"

    return state
```

**What database agent accesses:**
- ✅ Reads: `state["task"]`, `state["research_data"]`
- ✅ Writes: `state["database_schema"]`, `state["database_output_path"]`, `state["next_agent"]`

**State after Database:**
```python
{
    "task": "Create task app...",
    "research_data": "Architecture: Monolith...",
    "database_schema": "CREATE TABLE tasks...",  # ✅ FILLED
    "backend_code": "",                          # Still empty
    "frontend_code": "",                         # Still empty
    "database_output_path": "output/...",        # ✅ FILLED
    "project_name": "task-manager",
    "next_agent": "backend",                     # ✅ UPDATED
    "messages": [...]
}
```

---

### 4. Backend Agent Receives Even More Data

**File:** `src/agents/backend.py:40-64`

```python
async def develop(self, state: AgentState) -> AgentState:
    """Generate backend code based on requirements."""
    # READS even more fields (cumulative context)
    task = state["task"]                          # Line 42
    research_data = state.get("research_data", "") # Line 43
    database_schema = state.get("database_schema", "") # Line 44

    # Build context from previous agent outputs
    context_parts = []
    if research_data:
        context_parts.append(f"Research findings:\n{research_data}")
    if database_schema:
        context_parts.append(f"Database schema:\n{database_schema}")

    context = "\n\n".join(context_parts)

    # Framework-specific instructions
    framework_instruction = {
        "express": "Use Node.js with Express and TypeScript",
        "fastapi": "Use Python with FastAPI",
    }.get(self.framework, "Use Node.js with Express and TypeScript")

    prompt = f"""Task: {task}

{context}

Generate a complete backend API implementation. {framework_instruction}.
...
"""

    response = await self.llm.ainvoke(messages)

    # WRITES new data
    state["backend_code"] = response.content
    state["backend_output_path"] = result["output_path"]
    state["next_agent"] = "frontend"

    return state
```

**What backend agent accesses:**
- ✅ Reads: `state["task"]`, `state["research_data"]`, `state["database_schema"]`
- ✅ Writes: `state["backend_code"]`, `state["backend_output_path"]`, `state["next_agent"]`

**State after Backend:**
```python
{
    "task": "Create task app...",
    "research_data": "Architecture: Monolith...",
    "database_schema": "CREATE TABLE tasks...",
    "backend_code": "import express...",         # ✅ FILLED
    "frontend_code": "",                         # Still empty
    "database_output_path": "output/...",
    "backend_output_path": "output/...",         # ✅ FILLED
    "project_name": "task-manager",
    "next_agent": "frontend",                    # ✅ UPDATED
    "messages": [...]
}
```

---

### 5. Frontend Agent Has Access to Everything

**File:** `src/agents/frontend.py:38-62`

```python
async def develop(self, state: AgentState) -> AgentState:
    """Generate frontend code based on requirements."""
    # READS what it needs
    task = state["task"]                       # Line 39
    research_data = state.get("research_data", "") # Line 40
    content = state.get("final_output", "")    # Line 41

    # Could also read (if it wanted):
    # database_schema = state.get("database_schema", "")
    # backend_code = state.get("backend_code", "")
    # project_name = state.get("project_name", "")

    # Build context from previous agent outputs
    context_parts = []
    if research_data:
        context_parts.append(f"Research findings:\n{research_data}")
    if content:
        context_parts.append(f"Content requirements:\n{content}")

    context = "\n\n".join(context_parts)

    prompt = f"""Task: {task}

{context}

Generate a complete React + Vite frontend implementation.
...
"""

    response = await self.llm.ainvoke(messages)

    # WRITES final data
    state["frontend_code"] = response.content
    state["output_path"] = result["output_path"]
    state["next_agent"] = "end"

    return state
```

**What frontend agent accesses:**
- ✅ Reads: `state["task"]`, `state["research_data"]`, `state["final_output"]`
- ✅ Writes: `state["frontend_code"]`, `state["output_path"]`, `state["next_agent"]`

**State after Frontend (FINAL):**
```python
{
    "task": "Create task app...",
    "research_data": "Architecture: Monolith...",
    "database_schema": "CREATE TABLE tasks...",
    "backend_code": "import express...",
    "frontend_code": "import React...",          # ✅ FILLED
    "output_path": "output/task-manager",        # ✅ FILLED
    "database_output_path": "output/...",
    "backend_output_path": "output/...",
    "project_name": "task-manager",
    "next_agent": "end",                         # ✅ WORKFLOW ENDS
    "messages": [...]
}
```

---

## 📊 Complete State Flow Visualization

```python
# === AT START (fullstack_workflow_example.py:81) ===
workflow.ainvoke({
    "task": "Create task app...",
    "research_data": "",           # Empty
    "database_schema": "",         # Empty
    "backend_code": "",            # Empty
    "frontend_code": "",           # Empty
    "project_name": "task-manager",
    "next_agent": "researcher"
})

# ↓ Workflow stores ENTIRE state in memory
# ↓ Passes ENTIRE state to first agent

# ========================================
# RESEARCHER AGENT
# ========================================
researcher.research(state)  # Receives ALL fields
    Reads:  state["task"]
    Writes: state["research_data"] = "Architecture: Monolith..."
           state["next_agent"] = "writer"
    Returns: state  # ENTIRE state with updates

# ↓ Workflow updates its state
# ↓ Passes ENTIRE updated state to next agent

# ========================================
# DATABASE AGENT
# ========================================
database.design(state)  # Receives ALL fields (including research_data)
    Reads:  state["task"]
           state["research_data"]  # ← Uses researcher's output!
    Writes: state["database_schema"] = "CREATE TABLE..."
           state["database_output_path"] = "output/..."
           state["next_agent"] = "backend"
    Returns: state  # ENTIRE state with updates

# ↓ Workflow updates its state
# ↓ Passes ENTIRE updated state to next agent

# ========================================
# BACKEND AGENT
# ========================================
backend.develop(state)  # Receives ALL fields
    Reads:  state["task"]
           state["research_data"]   # ← Uses researcher's output!
           state["database_schema"] # ← Uses database's output!
    Writes: state["backend_code"] = "express server..."
           state["backend_output_path"] = "output/..."
           state["next_agent"] = "frontend"
    Returns: state  # ENTIRE state with updates

# ↓ Workflow updates its state
# ↓ Passes ENTIRE updated state to next agent

# ========================================
# FRONTEND AGENT
# ========================================
frontend.develop(state)  # Receives ALL fields
    Reads:  state["task"]
           state["research_data"]  # ← Uses researcher's output!
           # Could read database_schema and backend_code if needed
    Writes: state["frontend_code"] = "React app..."
           state["output_path"] = "output/..."
           state["next_agent"] = "end"
    Returns: state  # ENTIRE state with all updates

# ↓ Workflow detects "end"
# ↓ Returns ENTIRE final state

# ========================================
# BACK TO fullstack_workflow_example.py:81
# ========================================
result = {  # ENTIRE final state
    "task": "Create task app...",
    "research_data": "Architecture: Monolith...",
    "database_schema": "CREATE TABLE...",
    "backend_code": "express server...",
    "frontend_code": "React app...",
    "output_path": "output/task-manager",
    "database_output_path": "output/task-manager-database",
    "backend_output_path": "output/task-manager-backend",
    "project_name": "task-manager",
    "next_agent": "end",
    "messages": [...]
}
```

---

## 🎯 Key Points

### 1. All State is Passed At Once

```python
# Line 81 - Entire dictionary passed
result = await workflow.ainvoke(initial_state)
```

The workflow receives the **entire state dictionary** in one call.

---

### 2. Each Agent Gets the ENTIRE State

```python
# Every agent receives full state as parameter
async def research(self, state: AgentState) -> AgentState:
    # state contains ALL fields, not just what it needs
```

Each agent function signature receives `state: AgentState` which is the **complete dictionary**.

---

### 3. Agents Read Piecemeal (Only What They Need)

```python
# Researcher only reads "task"
task = state["task"]

# Database reads "task" + "research_data"
task = state["task"]
research_data = state["research_data"]

# Backend reads "task" + "research_data" + "database_schema"
task = state["task"]
research_data = state["research_data"]
database_schema = state["database_schema"]
```

Agents have access to everything but choose to read only what's relevant.

---

### 4. State Accumulates as It Flows

```
Initial:           {task, research_data="", database_schema="", ...}
                   ↓
After Researcher:  {task, research_data="✅", database_schema="", ...}
                   ↓
After Database:    {task, research_data="✅", database_schema="✅", ...}
                   ↓
After Backend:     {task, research_data="✅", database_schema="✅", backend_code="✅", ...}
                   ↓
After Frontend:    {task, research_data="✅", database_schema="✅", backend_code="✅", frontend_code="✅"}
```

Each agent fills in more fields, building on previous work.

---

## 💡 Why This Design?

### Benefits

1. **Shared Context** - Later agents can see all previous work
   ```python
   # Backend can read both research_data AND database_schema
   research_data = state["research_data"]
   database_schema = state["database_schema"]
   ```

2. **Flexibility** - Agents can read any field they need
   ```python
   # Frontend could read backend_code if it wanted to parse API endpoints
   backend_code = state.get("backend_code", "")
   ```

3. **Simplicity** - Just pass one dictionary around
   ```python
   # No need to track what each agent needs
   # Just pass the whole state
   ```

4. **Transparency** - Easy to inspect state at any point
   ```python
   # After any agent completes, you can inspect full state
   print(state["research_data"])
   print(state["database_schema"])
   ```

5. **Composability** - Can add new agents that read from any previous agent
   ```python
   # New "TestingAgent" could read:
   # - research_data
   # - database_schema
   # - backend_code
   # - frontend_code
   # All available in the same state object
   ```

---

## 🔍 Where State is Defined

**State Definition:** `src/graph/state.py`

```python
class AgentState(TypedDict):
    """State for the multi-agent system."""

    messages: Annotated[list, add_messages]
    task: str
    research_data: str
    final_output: str
    database_schema: str
    backend_code: str
    frontend_code: str
    output_path: str
    database_output_path: str
    backend_output_path: str
    project_name: str
    next_agent: str
```

This defines **all possible fields** that can exist in the state.

---

## 📋 Summary

**Question:** When does workflow consume state?
**Answer:** All at once (line 81 of fullstack_workflow_example.py)

**Question:** Do agents read all fields?
**Answer:** No - they receive all but read piecemeal (only what they need)

**Question:** How does data flow between agents?
**Answer:** Through the shared state dictionary that accumulates data

**Flow:**
```
fullstack_workflow_example.py
  ↓ Passes entire initial_state dictionary
workflow.ainvoke(initial_state)
  ↓ Stores entire state
  ↓ Passes entire state to each agent
Agent 1 → reads some fields, writes some fields → returns entire state
  ↓ Workflow updates its copy
Agent 2 → reads different fields, writes new fields → returns entire state
  ↓ Workflow updates its copy
Agent 3 → reads even more fields, writes more fields → returns entire state
  ↓ Continues...
  ↓ Returns entire final state
result = {all accumulated data}
```

---

## 🔗 Related Files

- **Workflow Definition:** `src/graph/workflow.py`
- **State Definition:** `src/graph/state.py`
- **Example Script:** `examples/fullstack_workflow_example.py`
- **Agent Implementations:**
  - `src/agents/researcher.py`
  - `src/agents/database.py`
  - `src/agents/backend.py`
  - `src/agents/frontend.py`

---

## 🎓 Key Takeaway

The multi-agent workflow uses a **shared blackboard pattern** where:
- All state is passed to every agent
- Agents read what they need and write what they produce
- State accumulates incrementally as it flows through the pipeline
- Later agents can leverage outputs from all previous agents

This design provides maximum flexibility while maintaining simplicity.
