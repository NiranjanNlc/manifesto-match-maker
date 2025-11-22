# Manifesto Matchmaker - Architecture & Flow Diagram

## 🏗️ High-Level Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        A[Manifesti.py<br/>Main Script]
    end
    
    subgraph "Agent Layer"
        B[ManifestoAgent<br/>Orchestrator]
        C[Conversation History]
        D[User Context<br/>priorities, concerns]
    end
    
    subgraph "AI Providers"
        E1[AIClient<br/>Gemini]
        E2[PerplexityClient<br/>Perplexity/Sonar]
        E3[Planning Module<br/>Query Strategy]
    end
    
    subgraph "Tool Registry"
        F[ToolRegistry]
        G1[SearchManifestoTool]
        G2[ComputeMatchScoreTool]
        G3[ComparePartiesTool]
        G4[ValidateAnswerQualityTool]
    end
    
    subgraph "Data Layer"
        H[DatabaseProvider<br/>SQLite Connection]
        I1[ManifestoRepository<br/>manifestos table]
        I2[LogRepository<br/>logs table]
    end
    
    A -->|Initialize| B
    B -->|Uses| C
    B -->|Stores| D
    B -->|Selects Provider| E1
    B -->|Selects Provider| E2
    E1 -.->|Optional Planning| E3
    E2 -.->|Optional Planning| E3
    B -->|Registers| F
    F -->|Contains| G1
    F -->|Contains| G2
    F -->|Contains| G3
    F -->|Contains| G4
    G1 -->|Queries| I1
    G2 -->|Queries| I1
    G3 -->|Queries| I1
    G4 -->|Calls| E1
    G4 -->|Calls| E2
    B -->|Logs Traces| I2
    I1 -->|Uses| H
    I2 -->|Uses| H
```

## 🔄 Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent as ManifestoAgent
    participant AIClient as AI Provider<br/>(Gemini/Perplexity)
    participant Registry as ToolRegistry
    participant Tools as Tool (search/compute/compare)
    participant DB as Database/Repositories
    participant Logger as LogRepository

    User->>Agent: process_query("What does RSP say about governance?")
    
    Agent->>Agent: Add query to conversation_history
    
    alt Enable Planning (long query)
        Agent->>AIClient: plan_query_strategy()
        AIClient-->>Agent: {reasoning, steps}
    end
    
    Agent->>Agent: Build system_prompt<br/>(with context + history)
    
    Agent->>AIClient: send_message(prompt, tools)
    
    loop Tool Calling Loop (up to 12 iterations)
        AIClient->>AIClient: Analyze query
        
        alt AI decides to use tool
            AIClient->>Registry: function_call(tool_name, args)
            Registry->>Tools: execute(args)
            Tools->>DB: Query manifestos/logs
            DB-->>Tools: Results
            Tools-->>Registry: Tool result
            Registry-->>AIClient: Function response
        else AI has final answer
            AIClient-->>Agent: Final text response
        end
    end
    
    Agent->>Agent: Add response to conversation_history
    Agent->>Logger: _log_agent_trace(query, functions, response)
    Logger->>DB: Store trace
    
    Agent-->>User: Return answer + context_note
```

## 🛠️ Tool Execution Details

```mermaid
graph LR
    subgraph "Tool Types"
        T1[SearchManifestoTool<br/>Search by party & category]
        T2[ComputeMatchScoreTool<br/>Calculate compatibility score]
        T3[ComparePartiesTool<br/>Compare 2+ parties]
        T4[ValidateAnswerQualityTool<br/>Self-validate responses]
    end
    
    subgraph "Tool Base"
        TB[Tool Base Class<br/>name, description, schema]
    end
    
    subgraph "Schema Adapters"
        S1[Gemini Schema<br/>genai.protos format]
        S2[OpenAI Schema<br/>function calling format]
    end
    
    T1 --> TB
    T2 --> TB
    T3 --> TB
    T4 --> TB
    
    TB --> S1
    TB --> S2
```

## 📊 Data Flow in Database Layer

```mermaid
graph TD
    subgraph "Database Layer"
        DP[DatabaseProvider<br/>manifesto_mvp.db]
    end
    
    subgraph "Repositories"
        MR[ManifestoRepository]
        LR[LogRepository]
    end
    
    subgraph "Operations"
        M1[insert_manifesto]
        M2[search_by_party_category]
        M3[get_all_parties]
        M4[compute_match_score]
        L1[log_event]
        L2[get_recent_logs]
    end
    
    DP --> MR
    DP --> LR
    
    MR --> M1
    MR --> M2
    MR --> M3
    MR --> M4
    
    LR --> L1
    LR --> L2
```

## 🔀 AI Provider Selection Flow

```mermaid
flowchart TD
    Start([Start: Initialize ManifestoAgent])
    
    CheckEnv{Check Environment<br/>Variables}
    
    UsePPLX[Use PerplexityClient<br/>OpenAI-compatible API]
    UseGemini[Use AIClient<br/>Gemini API]
    
    InitAgent[Initialize Agent with:<br/>- Conversation History<br/>- User Context<br/>- Tool Registry<br/>- Repositories]
    
    Ready([Agent Ready for Queries])
    
    Start --> CheckEnv
    CheckEnv -->|PPLX_API_KEY set| UsePPLX
    CheckEnv -->|GOOGLE_API_KEY set| UseGemini
    
    UsePPLX --> InitAgent
    UseGemini --> InitAgent
    
    InitAgent --> Ready
```

## 🎯 Complete User Query Journey

```mermaid
flowchart TD
    Start([User asks question])
    
    UpdateContext[User context updated:<br/>priorities, concerns]
    
    ProcessQuery[Agent.process_query called]
    
    AddHistory[Add to conversation_history]
    
    PlanCheck{Query > 10 words?}
    
    MakePlan[AI creates execution plan]
    
    BuildPrompt[Build system_prompt with:<br/>- User context<br/>- Conversation history<br/>- Tool descriptions<br/>- Rules]
    
    SendToAI[Send prompt to AI provider]
    
    AIDecision{AI Response Type?}
    
    FunctionCall[AI calls function:<br/>search/compute/compare/validate]
    
    ExecuteTool[Tool executes:<br/>Query database<br/>Run calculations]
    
    ReturnResult[Return result to AI]
    
    FinalAnswer[AI generates final text response]
    
    LogTrace[Log agent trace to database:<br/>- Query<br/>- Functions called<br/>- Response preview]
    
    ReturnUser[Return answer to user]
    
    End([End])
    
    Start --> UpdateContext
    UpdateContext --> ProcessQuery
    ProcessQuery --> AddHistory
    AddHistory --> PlanCheck
    
    PlanCheck -->|Yes| MakePlan
    PlanCheck -->|No| BuildPrompt
    MakePlan --> BuildPrompt
    
    BuildPrompt --> SendToAI
    SendToAI --> AIDecision
    
    AIDecision -->|Function Call| FunctionCall
    AIDecision -->|Text Response| FinalAnswer
    
    FunctionCall --> ExecuteTool
    ExecuteTool --> ReturnResult
    ReturnResult --> AIDecision
    
    FinalAnswer --> LogTrace
    LogTrace --> ReturnUser
    ReturnUser --> End
```

## 📁 Project Structure

```
manifesto-match-maker/
│
├── Manifesti.py                    # Main entry point
├── manifesto_mvp.db                # SQLite database
├── requirements.txt                # Python dependencies
│
└── agentic/                        # Core package
    ├── config.py                   # Config & schema bootstrap
    ├── db.py                       # Database provider
    │
    ├── agent/
    │   └── manifesto_agent.py      # Main orchestrator
    │
    ├── ai/
    │   ├── client.py               # Gemini adapter
    │   └── perplexity_client.py    # Perplexity adapter
    │
    ├── repositories/
    │   ├── manifesto_repository.py # Manifesto CRUD
    │   └── log_repository.py       # Logging operations
    │
    └── tools/
        ├── base.py                 # Tool interface
        ├── registry.py             # Tool management
        ├── search_manifesto.py     # Search tool
        ├── compute_match_score.py  # Scoring tool
        ├── compare_parties.py      # Comparison tool
        └── validate_answer_quality.py # Validation tool
```

## 🎬 Example Execution Trace

### Query: "Which party best matches my priorities?"

```mermaid
sequenceDiagram
    autonumber
    
    participant U as User
    participant A as Agent
    participant AI as Perplexity AI
    participant T1 as ComputeMatchScoreTool
    participant T2 as ComparePartiesTool
    participant DB as Database
    
    U->>A: "Which party matches my priorities?"
    A->>A: Load context: {economy:5, governance:5, ...}
    A->>AI: Prompt + User Context + Tools
    AI->>T1: compute_match_score(user_priorities)
    T1->>DB: Query all manifestos
    DB-->>T1: All party policies
    T1->>T1: Calculate scores:<br/>RSP: 8.5, NC: 7.2, UML: 6.8
    T1-->>AI: Scores JSON
    AI->>T2: compare_parties([RSP, NC])
    T2->>DB: Query RSP & NC policies
    DB-->>T2: Policy details
    T2-->>AI: Comparison result
    AI->>AI: Generate answer
    AI-->>A: "Based on your priorities...<br/>RSP scores 8.5..."
    A->>DB: Log trace
    A-->>U: Final answer
```

## 🔑 Key Components Explained

### 1. **ManifestoAgent** (Orchestrator)
- Manages conversation state and user context
- Selects AI provider (Gemini or Perplexity)
- Coordinates tool execution
- Logs all interactions

### 2. **AI Clients** (AIClient / PerplexityClient)
- Handle communication with LLM providers
- Support function calling / tool use
- Provide planning and evaluation capabilities
- Fallback handling for tool-calling issues

### 3. **Tool Registry**
- Maintains available tools
- Converts tool schemas for different AI providers (Gemini format vs OpenAI format)
- Routes function calls to appropriate tools
- Returns execution results

### 4. **Tools** (SearchManifestoTool, ComputeMatchScoreTool, etc.)
- Encapsulate specific capabilities
- Define parameters schema
- Execute business logic
- Access database through repositories

### 5. **Repositories** (ManifestoRepository, LogRepository)
- Abstract database operations
- Provide clean data access interface
- Handle CRUD operations
- Manage queries and logging

### 6. **Database** (SQLite)
- Stores party manifestos
- Records agent execution traces
- Maintains conversation logs
- Auto-creates schema on startup

---

## 💡 Key Concepts

### Context Preservation
The agent maintains:
- **Conversation History**: Last 5 exchanges for continuity
- **User Context**: Priorities, concerns, preferences
- **Execution Traces**: All tool calls and responses

### Multi-Provider Support
- **Gemini**: Uses native Gemini function calling
- **Perplexity**: Uses OpenAI-compatible function calling
- Automatic fallback if tool calling not supported

### Tool Calling Loop
1. AI receives query + available tools
2. AI decides to call tool or respond
3. If tool called: execute → return result → repeat
4. If response: return final answer
5. Maximum 12 iterations to prevent infinite loops

### Planning (Optional)
For complex queries (>10 words):
- AI creates execution strategy
- Identifies required tools
- Plans information gathering steps
- Synthesizes final approach

