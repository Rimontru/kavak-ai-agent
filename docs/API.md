# API Documentation

Complete documentation of the Kavak AI Agent API endpoints.

## Base URL

```
http://localhost:8000
```

## Endpoints

### Health Check

**GET** `/health`

Checks the service status.

**Response:**
```json
{
  "status": "healthy",
  "service": "kavak_ai_agent"
}
```

**Status Codes:**
- `200 OK`: Service working correctly

---

### Root

**GET** `/`

Basic service information.

**Response:**
```json
{
  "message": "Kavak AI Agent API",
  "version": "1.0.0",
  "status": "running"
}
```

---

### Chat Endpoint

**POST** `/chat`

Endpoint to send messages to the bot directly (without WhatsApp). Useful for testing.

**Request Body:**
```json
{
  "message": "I'm looking for a Toyota car",
  "user_id": "user123",
  "conversation_id": "optional_conversation_id"
}
```

**Parameters:**
- `message` (string, required): User message
- `user_id` (string, required): Unique user identifier
- `conversation_id` (string, optional): Conversation ID (uses user_id if not provided)

**Response:**
```json
{
  "response": "I found several Toyota cars available...",
  "intent": "search_car",
  "conversation_id": "user123",
  "tools_used": ["search_catalog"]
}
```

**Status Codes:**
- `200 OK`: Message processed successfully
- `500 Internal Server Error`: Error processing the message

**Example with curl:**
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What warranties do you offer?",
    "user_id": "test_user"
  }'
```

---

### Twilio WhatsApp Webhook

**POST** `/webhook/twilio/whatsapp`

Endpoint that receives WhatsApp messages through Twilio. This endpoint is automatically called by Twilio when a user sends a message.

**Request (Form Data from Twilio):**
- `From`: Sender phone number (with `whatsapp:` prefix)
- `Body`: Message content
- `MessageSid`: Unique message ID

**Headers:**
- `X-Twilio-Signature`: Twilio signature for validation

**Response:**
TwiML XML (empty, since we use asynchronous messaging):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response></Response>
```

**Status Codes:**
- `200 OK`: Message received and processed
- `403 Forbidden`: Invalid Twilio signature

**Note**: The response to the user is sent asynchronously using the Twilio API.

---

## Supported Intents

The bot classifies messages into the following intents:

1. **search_car**: Car search
   - Examples: "I'm looking for a car", "I want a Toyota", "what cars do you have?"

2. **financing**: Financing inquiries
   - Examples: "what's the monthly payment?", "I want financing", "what down payment do I need?"

3. **kavak_info**: Information about Kavak
   - Examples: "what is Kavak?", "where are the locations?", "what warranties do you offer?"

4. **general**: General conversation
   - Examples: "hello", "thank you", "goodbye"

## Available Tools

The bot uses the following tools to respond:

### search_catalog

Searches for cars in the catalog.

**Parameters:**
- `query` (string, optional): Free text search
- `make` (string, optional): Brand
- `model` (string, optional): Model
- `price_min` (number, optional): Minimum price
- `price_max` (number, optional): Maximum price
- `year_min` (integer, optional): Minimum year
- `year_max` (integer, optional): Maximum year
- `km_max` (number, optional): Maximum mileage

### financing_tool

Calculates financing plans.

**Parameters:**
- `price` (number, required): Vehicle price
- `down_payment` (number, optional): Down payment (default: 0)
- `years` (integer, optional): Term in years, 3-6 (default: 5)

### kavak_kb

Searches for information about Kavak.

**Parameters:**
- `topic` (string, required): Topic to search (garantias, proceso_compra, sedes, etc.)

### fuzzy_fix

Suggests corrections for misspelled brands/models.

**Parameters:**
- `make` (string, optional): Possibly misspelled brand
- `model` (string, optional): Possibly misspelled model

## Usage Examples

### Example 1: Car Search

**Request:**
```json
{
  "message": "I'm looking for a 2018 or newer Mazda 3, no more than 300 thousand pesos",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "response": "Found 3 vehicle(s):\n\n1. Mazda Mazda 3 2018 - $238,999.00 - 54,435 km\n   Version: 2.0 SEDAN I TA\n   ID: 315464\n\n...",
  "intent": "search_car",
  "conversation_id": "user123",
  "tools_used": ["search_catalog"]
}
```

### Example 2: Financing Inquiry

**Request:**
```json
{
  "message": "What would be the monthly payment for a 500 thousand peso car with 100 thousand down payment for 5 years?",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "response": "For a $500,000 vehicle with $100,000 down payment for 5 years:\n\nFinancing Plan:\n- Monthly payment: $8,XXX.XX\n- Total to pay: $XXX,XXX.XX\n...",
  "intent": "financing",
  "conversation_id": "user123",
  "tools_used": ["financing_tool"]
}
```

### Example 3: Information about Kavak

**Request:**
```json
{
  "message": "What warranties do you offer?",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "response": "Kavak offers a 3-month warranty on all cars, with the possibility of extending it to 1 year with Kavak Total...",
  "intent": "kavak_info",
  "conversation_id": "user123",
  "tools_used": ["kavak_kb"]
}
```

## Error Handling

### Error 500

If an internal error occurs, the response will be:

```json
{
  "detail": "Error message"
}
```

The bot will always try to return a friendly response to the user, even in case of error.

## Rate Limiting

Currently there is no rate limiting implemented. In production it's recommended:
- Rate limiting by IP
- Rate limiting by user_id
- Specific limits for Twilio webhooks

## Authentication

Currently the API does not require authentication. In production it's recommended:
- API keys for the `/chat` endpoint
- Twilio signature validation for webhooks (already implemented)
