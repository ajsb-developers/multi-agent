# Architecture Pattern

This multi-agent system combines several established architecture patterns to create a scalable, maintainable, and extensible system.

## Primary Pattern: Blackboard Pattern with DAG Orchestration

The system uses a **Blackboard Pattern** (also known as Shared Data Space) orchestrated by a **Directed Acyclic Graph (DAG)**.

```
┌─────────────────────────────────────────────────────────────┐
│                    Blackboard (AgentState)                   │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ - task                                                 │  │
│  │ - research_data                                        │  │
│  │ - database_schema                                      │  │
│  │ - backend_code                                         │  │
│  │ - frontend_code                                        │  │
│  │ - messages                                             │  │
│  │ - output_paths                                         │  │
│  │ - next_agent                                           │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
         ↑           ↑           ↑           ↑
         │           │           │           │
    ┌────┴───┐  ┌───┴────┐  ┌───┴────┐  ┌──┴──────┐
    │Research│  │Database│  │Backend │  │Frontend │
    │ Agent  │  │ Agent  │  │ Agent  │  │ Agent   │
    └────────┘  └────────┘  └────────┘  └─────────┘
         └───────────┬───────────┬───────────┘
                     │
              ┌──────┴────────┐
              │   LangGraph   │
              │  Orchestrator │
              └───────────────┘
```

## Architecture Patterns Used

### 1. **Blackboard Pattern** (Primary)

**What it is**: A shared knowledge space where multiple specialized agents contribute and read information.

**In our system**:
- **Blackboard**: `AgentState` (TypedDict)
- **Knowledge Sources**: Specialized agents (Researcher, Database, Backend, Frontend)
- **Control Component**: LangGraph workflow manager

**Why it works**:
- Agents don't need to know about each other
- Easy to add new agents
- Centralized state management
- Clear data flow

```python
class AgentState(TypedDict):
    """The Blackboard - shared knowledge space"""
    messages: Annotated[list, add_messages]
    task: str
    research_data: str          # Written by Researcher
    database_schema: str        # Written by Database Agent
    backend_code: str           # Written by Backend Agent
    frontend_code: str          # Written by Frontend Agent
    next_agent: str             # Control flow
```

### 2. **Pipeline Pattern** (Sequential Processing)

**What it is**: Data flows through a series of processing stages, each adding value.

**In our system**:
```
Input Task → Researcher → Database → Backend → Frontend → Output
```

**Characteristics**:
- Each agent transforms/enriches the state
- Linear dependency chain
- Output of one agent is input to the next
- Clear separation of concerns

### 3. **Strategy Pattern** (Agent Specialization)

**What it is**: Each agent implements a specific strategy for its domain.

**In our system**:
```python
class BaseAgent:
    """Interface all agents implement"""
    def __init__(self, config_file, model_name, temperature):
        self.system_prompt = self._load_config(config_file)
        self.llm = ChatAnthropic(model=model_name, temperature=temperature)

# Concrete strategies
class ResearcherAgent(BaseAgent):
    """Strategy for research"""
    async def research(self, state: AgentState) -> AgentState:
        # Research-specific logic

class DatabaseAgent(BaseAgent):
    """Strategy for database design"""
    async def design(self, state: AgentState) -> AgentState:
        # Database-specific logic
```

**Benefits**:
- Easy to swap agent implementations
- Each agent is independent
- Add new strategies without modifying existing ones

### 4. **Ports and Adapters (Hexagonal Architecture)**

**What it is**: Separates core logic from external dependencies.

**In our system**:
```
┌─────────────────────────────────────┐
│          Agent (Core)                │
│  - Business Logic                    │
│  - LLM Interaction                   │
│  - State Management                  │
└─────────┬───────────────────────────┘
          │
    ┌─────┴─────────────────┐
    │                        │
┌───▼────────┐      ┌───────▼─────┐
│   Ports    │      │    Ports    │
│ (Tools)    │      │ (Config)    │
└───┬────────┘      └───────┬─────┘
    │                       │
┌───▼────────┐      ┌───────▼─────┐
│  Adapters  │      │  Adapters   │
│ FileWriter │      │ Markdown    │
│ Supabase   │      │ Config      │
└────────────┘      └─────────────┘
```

**Benefits**:
- Agents don't depend on specific tools
- Easy to mock for testing
- Can swap tools without changing agent logic

### 5. **Directed Acyclic Graph (DAG) Orchestration**

**What it is**: LangGraph orchestrates agents using a directed graph where nodes are agents and edges define flow.

**In our system**:
```python
workflow = StateGraph(AgentState)

# Nodes (agents)
workflow.add_node("researcher", researcher.research)
workflow.add_node("database", database.design)
workflow.add_node("backend", backend.develop)
workflow.add_node("frontend", frontend.develop)

# Edges (flow control)
workflow.add_conditional_edges(
    "researcher",
    lambda state: state["next_agent"],
    {"database": "database", "end": END}
)
```

**Characteristics**:
- Conditional routing based on state
- No cycles (acyclic)
- Clear entry and exit points
- Dynamic flow control

### 6. **Template Method Pattern** (Agent Execution)

**What it is**: Base class defines the skeleton, subclasses fill in details.

**In our system**:
```python
class BaseAgent:
    def __init__(self, config_file, model_name, temperature):
        """Template for initialization"""
        self.system_prompt = self._load_config(config_file)
        self.llm = ChatAnthropic(model=model_name, temperature=temperature)

    def _load_config(self, config_file: str) -> str:
        """Common config loading logic"""
        # Implementation

class FrontendAgent(BaseAgent):
    async def develop(self, state: AgentState) -> AgentState:
        """Specific implementation"""
        # Frontend-specific logic
```

### 7. **Dependency Injection** (Tool Configuration)

**What it is**: Dependencies are provided to agents rather than agents creating them.

**In our system**:
```python
class FrontendAgent(BaseAgent):
    def __init__(
        self,
        output_dir: str = "./output",     # ← Injected
        write_files: bool = True,         # ← Injected
    ):
        super().__init__(...)
        if write_files:
            self.file_writer = CodeFileWriter(base_output_dir=output_dir)
```

**Benefits**:
- Easy to configure agents
- Testable (inject mocks)
- Flexible (different configs for different workflows)

## Architecture Diagram

### High-Level View

```
┌──────────────────────────────────────────────────────────────┐
│                        User Request                           │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                   Workflow Orchestrator                       │
│                      (LangGraph)                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              State Graph (DAG)                        │   │
│  │  Start → Researcher → Database → Backend → Frontend  │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                  Blackboard (AgentState)                      │
│  - Shared state passed between all agents                    │
│  - Each agent reads from and writes to the blackboard        │
└────────────────────────┬─────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┬──────────────┐
         ▼               ▼               ▼              ▼
    ┌────────┐     ┌──────────┐    ┌─────────┐   ┌──────────┐
    │Research│     │ Database │    │ Backend │   │ Frontend │
    │ Agent  │     │  Agent   │    │  Agent  │   │  Agent   │
    └───┬────┘     └────┬─────┘    └────┬────┘   └────┬─────┘
        │               │               │             │
        │          ┌────┴────┐     ┌────┴────┐   ┌───┴─────┐
        │          │ Config  │     │ Config  │   │ Config  │
        │          │  (.md)  │     │  (.md)  │   │  (.md)  │
        │          └─────────┘     └─────────┘   └─────────┘
        │
        ▼
   ┌────────────────────────────────────────────────────────┐
   │                        Tools                            │
   │  - FileWriter  - Supabase Client  - Code Generators    │
   └────────────────────────────────────────────────────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │ File System  │
                  │  ./output/   │
                  └──────────────┘
```

### Component-Level View

```
┌─────────────────────────────────────────────────────────────┐
│                     Application Layer                        │
│  - Workflow Creation (create_fullstack_workflow)            │
│  - Configuration                                             │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                     Orchestration Layer                      │
│  - LangGraph StateGraph                                     │
│  - Conditional Edges                                         │
│  - Flow Control                                              │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                      Agent Layer                             │
│  - BaseAgent (Template)                                      │
│  - Specialized Agents (Strategy)                             │
│  - LLM Integration                                           │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                      Tools Layer                             │
│  - FileWriter (Port)                                         │
│  - Supabase Client (Port)                                    │
│  - Code Validators (Port)                                    │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                  Infrastructure Layer                        │
│  - File System                                               │
│  - External APIs                                             │
│  - Anthropic API                                             │
└─────────────────────────────────────────────────────────────┘
```

## Comparison with Other Patterns

### vs. Actor Model
- **Actor Model**: Each agent is an isolated actor with its own message queue
- **Our System**: Agents share state through blackboard, synchronous execution
- **Why Different**: We need sequential processing with shared context

### vs. Microservices
- **Microservices**: Independent services communicating via network
- **Our System**: In-process agents sharing memory
- **Why Different**: Tighter integration, faster communication, simpler deployment

### vs. Event-Driven Architecture
- **Event-Driven**: Agents react to events asynchronously
- **Our System**: Sequential pipeline with explicit flow control
- **Why Different**: We need deterministic ordering and state consistency

### vs. Agent Swarm
- **Agent Swarm**: Many agents working in parallel on sub-problems
- **Our System**: Sequential pipeline with specialized agents
- **Why Different**: Our problem domain benefits from sequential refinement

## Pattern Benefits

### Blackboard Pattern Benefits
✅ **Loose Coupling**: Agents don't know about each other
✅ **Extensibility**: Easy to add new agents
✅ **Transparency**: All data visible in state
✅ **Testability**: Can test agents independently

### Pipeline Pattern Benefits
✅ **Clear Flow**: Easy to understand data transformation
✅ **Incremental**: Each stage adds value
✅ **Debuggable**: Can inspect state after each agent
✅ **Composable**: Can create different pipelines

### DAG Orchestration Benefits
✅ **Flexible Routing**: Conditional paths based on state
✅ **Parallel Execution**: Can run independent agents in parallel (future)
✅ **Error Handling**: Can add error recovery paths
✅ **Visualization**: Graph structure is self-documenting

## Anti-Patterns Avoided

### ❌ God Object
- **Avoided By**: Each agent has single responsibility
- **Instead**: Specialized agents with clear boundaries

### ❌ Tight Coupling
- **Avoided By**: Agents only couple to AgentState interface
- **Instead**: Loose coupling via shared state

### ❌ Spaghetti Code
- **Avoided By**: Clear flow through graph structure
- **Instead**: Well-defined edges and nodes

### ❌ Hardcoded Dependencies
- **Avoided By**: Dependency injection of tools and config
- **Instead**: Configurable agents with injected dependencies

## When to Use This Architecture

### ✅ Good For:
- Sequential processing pipelines
- Multi-stage transformations
- Code generation workflows
- Document processing
- Data enrichment pipelines

### ⚠️ Less Suitable For:
- Highly parallel workloads (use actor model)
- Real-time reactive systems (use event-driven)
- Distributed systems (use microservices)
- Autonomous agent swarms

## Extending the Architecture

### Adding Parallel Execution
```python
# Future: Add parallel branches in DAG
workflow.add_node("backend", backend.develop)
workflow.add_node("frontend", frontend.develop)

# Both can run in parallel
workflow.add_conditional_edges(
    "database",
    lambda state: ["backend", "frontend"],  # Fork
    {
        "backend": "backend",
        "frontend": "frontend"
    }
)
```

### Adding Feedback Loops
```python
# Add validation agent that can send back to previous agent
workflow.add_conditional_edges(
    "validator",
    lambda state: state["next_agent"],
    {
        "backend": "backend",  # Loop back if validation fails
        "end": END             # Continue if validation passes
    }
)
```

### Adding Human-in-the-Loop
```python
# Add approval node
workflow.add_node("human_approval", await_human_approval)
workflow.add_conditional_edges(
    "human_approval",
    lambda state: state["approved"],
    {
        "continue": "frontend",
        "revise": "backend"
    }
)
```

## Summary

Our multi-agent system uses:

1. **Blackboard Pattern** - Shared state coordination
2. **Pipeline Pattern** - Sequential processing
3. **Strategy Pattern** - Agent specialization
4. **Hexagonal Architecture** - Tool abstraction
5. **DAG Orchestration** - Flow control
6. **Template Method** - Agent base class
7. **Dependency Injection** - Configuration

This combination provides:
- ✅ Clear separation of concerns
- ✅ Easy to extend and modify
- ✅ Testable and maintainable
- ✅ Flexible workflow control
- ✅ Scalable architecture

## References

- **Blackboard Pattern**: Buschmann et al., "Pattern-Oriented Software Architecture"
- **Pipeline Pattern**: Hohpe & Woolf, "Enterprise Integration Patterns"
- **Hexagonal Architecture**: Alistair Cockburn, "Hexagonal Architecture"
- **DAG**: LangGraph documentation
