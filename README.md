# Kavak AI Agent

AI commercial agent for Kavak Mexico that simulates the behavior of a sales advisor. The bot is available through a Python API and integrates with WhatsApp via Twilio.

## Features

- **Responses about Kavak's value proposition**: Accurate information about warranties, purchase/sale process, locations, and benefits
- **Intelligent car search**: Catalog search with fuzzy matching to handle spelling errors
- **Financing calculation**: Financing plans with 10% annual rate and 3 to 6 year terms
- **Hallucination reduction**: Verification system that ensures only information from catalog and KB is used
- **WhatsApp integration**: Connected to WhatsApp via Twilio Sandbox

## Project Structure

```
kavak_ai_agent/
├── api/                 # FastAPI API
│   ├── main.py         # Main application
│   └── routes/         # Endpoints
├── agent/              # Agent core
│   ├── kavak_agent.py # Main orchestrator
│   ├── prompts.py     # System prompts
│   ├── intent_classifier.py
│   ├── tool_dispatcher.py
│   ├── verifier.py
│   └── context.py
├── services/           # Services
│   ├── catalog.py     # Catalog service
│   ├── financing.py   # Financing calculation
│   └── knowledge_base.py # Kavak KB
├── utils/             # Utilities
│   ├── fuzzy.py       # Fuzzy matching
│   ├── text.py        # Text processing
│   └── logger.py      # Logging
├── integrations/       # Integrations
│   └── twilio.py      # Twilio client
├── tests/             # Tests
│   ├── unit/
│   ├── integration/
│   └── regression/
├── data/              # Data
│   └── catalog.csv    # Car catalog
└── docs/              # Documentation
```

## Quick Start

### Prerequisites

- Python 3.9 or higher
- OpenAI account with API key
- Twilio account (for WhatsApp Sandbox)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/Rimontru/kavak-ai-agent
cd kavak_ai_agent
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. Run the server:
```bash
uvicorn api.main:app --reload
```

The API will be available at `http://localhost:8000`

## Twilio Configuration

1. Create account at [Twilio](https://www.twilio.com/)
2. Configure WhatsApp Sandbox following Twilio instructions
3. Get:
   - Account SID
   - Auth Token
   - WhatsApp Sandbox Number
4. Configure webhook URL in Twilio pointing to your public server:
   - For local development, use [ngrok](https://ngrok.com/) or similar
   - URL: `https://your-domain.com/webhook/twilio/whatsapp`

## Usage

### Chat Endpoint (for testing)

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I'm looking for a Toyota car",
    "user_id": "test_user"
  }'
```

### Webhook Endpoint (Twilio)

The webhook is configured in Twilio and automatically receives messages when a user sends a message to WhatsApp.

## Tests

Run unit tests:
```bash
pytest tests/unit/
```

Run integration tests:
```bash
pytest tests/integration/
```

Run all tests:
```bash
pytest
```

## Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Roadmap](docs/ROADMAP.md)
- [API Documentation](docs/API.md)
- [Prompts Documentation](docs/PROMPTS.md)

## Diagrams

- [Architecture](diagrams/architecture.md)
- [Agent Flow](diagrams/agent_flow.md)

## License

This project is part of a recruitment exercise for AI Engineer at Kavak.
