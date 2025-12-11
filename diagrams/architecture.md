# Architecture Diagram

## High-Level Architecture

```mermaid
flowchart TD
    User[WhatsApp User] --> Twilio[Twilio WhatsApp Sandbox]
    Twilio --> Webhook[Webhook Endpoint /webhook/twilio/whatsapp]
    Webhook --> API[FastAPI Application]
    API --> Agent[KavakAgent Orchestrator]
    
    Agent --> IntentClassifier[Intent Classifier]
    Agent --> LLM[OpenAI LLM API]
    Agent --> ToolDispatcher[Tool Dispatcher]
    Agent --> Verifier[Response Verifier]
    Agent --> ContextManager[Context Manager]
    
    ToolDispatcher --> CatalogService[Catalog Service]
    ToolDispatcher --> FinancingService[Financing Service]
    ToolDispatcher --> KBService[Knowledge Base Service]
    
    CatalogService --> CSV[Catalog CSV]
    KBService --> KBData[Kavak KB Data]
    
    LLM --> Tools[Function Calling Tools]
    Tools --> ToolDispatcher
    
    Verifier --> CatalogService
    
    Agent --> Response[Response Generation]
    Response --> Twilio
    Twilio --> User
    
    API --> ChatEndpoint[Chat Endpoint /chat]
    ChatEndpoint --> Agent
```

## Main Components

### 1. Entry Layer

- **Twilio WhatsApp Sandbox**: Receives WhatsApp messages and forwards them via webhook
- **Webhook Endpoint**: FastAPI endpoint that receives Twilio requests
- **Chat Endpoint**: Alternative endpoint for direct testing (without WhatsApp)

### 2. API Layer

- **FastAPI Application**: Main application that handles routing and middleware
- **CORS Middleware**: Allows requests from different origins
- **Error Handling**: Centralized error handling

### 3. Agent Layer

- **KavakAgent**: Main orchestrator that coordinates the entire flow
- **Intent Classifier**: Classifies user intent
- **Context Manager**: Manages conversation history
- **Tool Dispatcher**: Executes tools according to intent
- **Response Verifier**: Validates responses to prevent hallucinations

### 4. Services Layer

- **Catalog Service**: Vehicle search and filtering
- **Financing Service**: Financing plan calculation
- **Knowledge Base Service**: Information about Kavak

### 5. Utilities Layer

- **Fuzzy Matching**: Correction of misspelled brands/models
- **Text Processing**: Normalization and information extraction
- **Logging**: Structured logging system

## Data Flow

### Incoming Message Flow

1. User sends message via WhatsApp
2. Twilio receives the message and calls the webhook
3. Webhook endpoint validates Twilio signature
4. Message and user number are extracted
5. Passed to KavakAgent for processing
6. Agent generates a response
7. Response is sent back to Twilio
8. Twilio delivers the response to the user

### Agent Processing Flow

1. **Intent Classification**: Determines what the user wants
2. **Context Building**: Gets conversation history
3. **LLM Call**: Sends message and context to OpenAI
4. **Tool Execution**: If LLM requests tools, they are executed
5. **Response Generation**: LLM generates final response
6. **Verification**: Validates that the response has no hallucinations
7. **Regeneration (if necessary)**: If there are issues, regenerates
8. **Storage**: Saves to context for future interactions

## External Integrations

### OpenAI API

- **Model**: GPT-4o-mini (configurable)
- **Function Calling**: To execute tools
- **Temperature**: 0.7 (balance between creativity and consistency)

### Twilio API

- **WhatsApp Sandbox**: For development and testing
- **Webhook Validation**: Signature validation for security
- **Async Messaging**: Asynchronous message sending

## Storage

### In Memory (Current)

- **Context Manager**: Stores conversation history in memory
- **Catalog Service**: Loads CSV into memory on startup

### Future (Production)

- **Redis**: For context persistence
- **PostgreSQL**: For logs and analytics
- **Vector Store**: For RAG (FAISS, Qdrant, etc.)

## Security

### Webhook Validation

- Twilio signature validation using `RequestValidator`
- Prevents malicious requests

### Sensitive Data Handling

- Full phone numbers are not stored in logs
- Environment variables for credentials
- Input sanitization

## Scalability

### Horizontal Scaling

- Stateless design allows multiple instances
- Context manager can be migrated to Redis
- Load balancer to distribute load

### Future Optimizations

- Cache for frequent responses
- Batch message processing
- Connection pooling for external APIs
