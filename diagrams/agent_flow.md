# Agent Flow

## Main Flow Diagram

```mermaid
flowchart TD
    Start[User sends message] --> Receive[Receive message]
    Receive --> GetContext[Get/Create context]
    GetContext --> ClassifyIntent[Classify intent]
    
    ClassifyIntent -->|search_car| SearchFlow[Search flow]
    ClassifyIntent -->|financing| FinanceFlow[Financing flow]
    ClassifyIntent -->|kavak_info| InfoFlow[Information flow]
    ClassifyIntent -->|general| GeneralFlow[General flow]
    
    SearchFlow --> CallLLM1[LLM with search_catalog tool]
    FinanceFlow --> CallLLM2[LLM with financing_tool]
    InfoFlow --> CallLLM3[LLM with kavak_kb tool]
    GeneralFlow --> CallLLM4[LLM without tools]
    
    CallLLM1 --> CheckTools{Tool calls?}
    CallLLM2 --> CheckTools
    CallLLM3 --> CheckTools
    CallLLM4 --> CheckTools
    
    CheckTools -->|Yes| ExecuteTools[Execute tools]
    ExecuteTools --> FormatResults[Format results]
    FormatResults --> CallLLMFinal[LLM with results]
    CallLLMFinal --> GenerateResponse[Generate response]
    
    CheckTools -->|No| GenerateResponse
    
    GenerateResponse --> Verify[Verify response]
    Verify --> Valid{Valid?}
    
    Valid -->|No| Regenerate[Regenerate with feedback]
    Regenerate --> Verify
    
    Valid -->|Yes| SaveContext[Save to context]
    SaveContext --> SendResponse[Send response]
    SendResponse --> End[End]
```

## Detailed Flow by Intent

### 1. Car Search Flow (search_car)

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant LLM
    participant Catalog
    participant Fuzzy
    
    User->>Agent: "I'm looking for a bmv x3"
    Agent->>Agent: Classify: search_car
    Agent->>LLM: Message + context
    LLM->>Agent: Tool call: search_catalog(make="bmv", model="x3")
    Agent->>Catalog: Search(make="bmv", model="x3")
    Catalog-->>Agent: No results
    Agent->>LLM: Result: no matches
    LLM->>Agent: Tool call: fuzzy_fix(make="bmv")
    Agent->>Fuzzy: Suggest correction("bmv")
    Fuzzy-->>Agent: Suggestions: ["BMW"]
    Agent->>LLM: Result: suggestion "BMW"
    LLM->>Agent: Tool call: search_catalog(make="BMW", model="X3")
    Agent->>Catalog: Search(make="BMW", model="X3")
    Catalog-->>Agent: Vehicles found
    Agent->>LLM: Result: vehicle list
    LLM->>Agent: Final response
    Agent->>Agent: Verify response
    Agent->>User: "I found several BMW X3 available..."
```

### 2. Financing Flow (financing)

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant LLM
    participant Financing
    
    User->>Agent: "Monthly payment for 500k with 100k down payment for 5 years"
    Agent->>Agent: Classify: financing
    Agent->>LLM: Message + context
    LLM->>Agent: Tool call: financing_tool(price=500000, down_payment=100000, years=5)
    Agent->>Financing: Calculate(500000, 100000, 5)
    Financing-->>Agent: {monthly_payment: 8500.50, total: 510030, ...}
    Agent->>LLM: Result: financing data
    LLM->>Agent: Final response
    Agent->>Agent: Verify mentioned monthly payment
    Agent->>User: "The monthly payment would be $8,500.50..."
```

### 3. Kavak Information Flow (kavak_info)

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant LLM
    participant KB
    
    User->>Agent: "What warranties do you offer?"
    Agent->>Agent: Classify: kavak_info
    Agent->>LLM: Message + context
    LLM->>Agent: Tool call: kavak_kb(topic="garantias")
    Agent->>KB: Search("garantias")
    KB-->>Agent: "Kavak offers a 3-month warranty..."
    Agent->>LLM: Result: KB information
    LLM->>Agent: Final response
    Agent->>Agent: Verify no information was invented
    Agent->>User: "Kavak offers a 3-month warranty..."
```

## Verification Flow

```mermaid
flowchart TD
    Start[Generated response] --> Extract[Extract mentions]
    Extract --> CheckVehicles{Does it mention vehicles?}
    CheckVehicles -->|Yes| VerifyVehicles[Verify in catalog]
    CheckVehicles -->|No| CheckPrices{Does it mention prices?}
    
    VerifyVehicles --> ValidVehicles{Valid?}
    ValidVehicles -->|No| AddIssue[Add issue]
    ValidVehicles -->|Yes| CheckPrices
    
    CheckPrices -->|Yes| VerifyPrices[Verify in catalog]
    CheckPrices -->|No| CheckFinancing{Does it mention monthly payments?}
    
    VerifyPrices --> ValidPrices{Do they match?}
    ValidPrices -->|No| AddIssue
    ValidPrices -->|Yes| CheckFinancing
    
    CheckFinancing -->|Yes| VerifyFinancing[Verify in financing_tool]
    CheckFinancing -->|No| FinalCheck{Are there issues?}
    
    VerifyFinancing --> ValidFinancing{Does it match?}
    ValidFinancing -->|No| AddIssue
    ValidFinancing -->|Yes| FinalCheck
    
    FinalCheck -->|Yes| Regenerate[Regenerate with feedback]
    FinalCheck -->|No| Accept[Accept response]
    
    Regenerate --> Start
    Accept --> End[Valid response]
```

## Error Handling

```mermaid
flowchart TD
    Start[Process message] --> Try[Attempt processing]
    Try --> Error{Error?}
    Error -->|No| Success[Success]
    Error -->|Yes| LogError[Log error]
    LogError --> CheckType{Error type}
    
    CheckType -->|API Error| APIError[OpenAI/Twilio error]
    CheckType -->|Tool Error| ToolError[Tool error]
    CheckType -->|Validation Error| ValidationError[Validation error]
    CheckType -->|Unknown| UnknownError[Unknown error]
    
    APIError --> FriendlyMsg[Friendly message to user]
    ToolError --> FriendlyMsg
    ValidationError --> FriendlyMsg
    UnknownError --> FriendlyMsg
    
    FriendlyMsg --> End[Send error response]
    Success --> End
```

## Conversation States

```mermaid
stateDiagram-v2
    [*] --> NewConversation: User sends first message
    NewConversation --> Processing: Message received
    Processing --> Classifying: Classify intent
    Classifying --> ToolExecution: Execute tools
    ToolExecution --> Generating: Generate response
    Generating --> Verifying: Verify response
    Verifying --> Valid: Valid response
    Verifying --> Regenerating: Invalid response
    Regenerating --> Generating
    Valid --> Waiting: Send response
    Waiting --> Processing: New message
    Waiting --> Timeout: No activity 30 min
    Timeout --> [*]: Clear context
```

## Agent Decisions

### When to use each Tool

```mermaid
flowchart TD
    Intent[Intent detected] --> Search{search_car?}
    Search -->|Yes| UseSearch[Use search_catalog]
    
    Intent --> Finance{financing?}
    Finance -->|Yes| UseFinance[Use financing_tool]
    
    Intent --> Info{kavak_info?}
    Info -->|Yes| UseKB[Use kavak_kb]
    
    Intent --> General{general?}
    General -->|Yes| NoTools[Don't use tools, direct response]
    
    UseSearch --> FuzzyCheck{No results found?}
    FuzzyCheck -->|Yes| UseFuzzy[Use fuzzy_fix]
    FuzzyCheck -->|No| Continue[Continue]
    UseFuzzy --> Continue
    UseFinance --> Continue
    UseKB --> Continue
    NoTools --> Continue
    Continue --> Generate[Generate response]
```
