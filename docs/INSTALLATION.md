# Installation Guide

This guide will help you install and configure the Kavak AI Agent bot.

## System Requirements

- Python 3.9 or higher
- pip (Python package manager)
- Git (optional, for cloning the repository)
- OpenAI account with API key
- Twilio account (for WhatsApp integration)

## Local Installation

### 1. Clone or Download the Project

If you have access to the Git repository:
```bash
git clone https://github.com/Rimontru/kavak-ai-agent
cd kavak_ai_agent
```

Or download and extract the source code into a folder.

### 2. Create Virtual Environment

It's recommended to use a virtual environment to isolate dependencies:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example file and edit it with your credentials:

```bash
cp .env.example .env
```

Edit the `.env` file with a text editor:

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-api-key-here

# Twilio Configuration
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=whatsapp:+14155238886

# Webhook URL (configure after exposing the server)
WEBHOOK_URL=https://your-domain.com/webhook/twilio/whatsapp

# Application Configuration
LOG_LEVEL=INFO
ENVIRONMENT=development
```

### 5. Verify the Catalog

Make sure the `data/catalog.csv` file exists. If it doesn't, copy it from `docs/sample_caso_ai_engineer.csv`:

```bash
cp docs/sample_caso_ai_engineer.csv data/catalog.csv
```

### 6. Run the Server

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

The server will be available at `http://localhost:8000`

### 7. Verify Installation

Open your browser and visit:
- `http://localhost:8000/health` - Should return `{"status": "healthy"}`
- `http://localhost:8000/docs` - Interactive API documentation

## Docker Installation

### 1. Build the Image

```bash
docker build -t kavak-ai-agent .
```

### 2. Run the Container

```bash
docker run -d \
  --name kavak-ai-agent \
  -p 8000:8000 \
  --env-file .env \
  kavak-ai-agent
```

### 3. View Logs

```bash
docker logs -f kavak-ai-agent
```

## Twilio WhatsApp Sandbox Configuration

### 1. Create Twilio Account

1. Go to [twilio.com](https://www.twilio.com/)
2. Create a free account
3. Verify your phone number

### 2. Configure WhatsApp Sandbox

1. In the Twilio dashboard, go to "Messaging" > "Try it out" > "Send a WhatsApp message"
2. Follow the instructions to join the Sandbox
3. Send the activation code to the Twilio number

### 3. Get Credentials

In the Twilio dashboard, you'll find:
- **Account SID**: On the main page
- **Auth Token**: On the main page (click to reveal)
- **WhatsApp Sandbox Number**: In the WhatsApp Sandbox section

### 4. Configure Webhook

For local development, you need to expose your server:

1. **Using ngrok:**
```bash
ngrok http 8000
```
Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)

2. **In Twilio Console:**
- Go to "Messaging" > "Settings" > "WhatsApp Sandbox Settings"
- In "When a message comes in", enter: `https://your-ngrok-url.com/webhook/twilio/whatsapp`
- Save the changes

### 5. Test the Integration

Send a WhatsApp message to the Twilio Sandbox number. You should receive a response from the bot.

## Troubleshooting

### Error: "OpenAI API key is required"

- Verify that the `.env` file exists and contains `OPENAI_API_KEY`
- Make sure the `.env` file is in the project root directory

### Error: "Catalog file not found"

- Verify that `data/catalog.csv` exists
- If it doesn't exist, copy it from `docs/sample_caso_ai_engineer.csv`

### Error connecting to Twilio

- Verify that the credentials in `.env` are correct
- Make sure the webhook URL is publicly accessible
- Check the server logs for more details

### Bot doesn't respond on WhatsApp

- Verify that the webhook is configured correctly in Twilio
- Check that the server is running and accessible
- Check the server logs for errors

## Next Steps

Once installed, check:
- [Roadmap](ROADMAP.md) to see the development plan
- [API Documentation](API.md) for endpoint details
- [Prompts Documentation](PROMPTS.md) to understand how the agent works
