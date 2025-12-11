"""Integration tests for webhook endpoint."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
import os

# Set test environment variables
os.environ["OPENAI_API_KEY"] = "test-key"
os.environ["TWILIO_ACCOUNT_SID"] = "test-sid"
os.environ["TWILIO_AUTH_TOKEN"] = "test-token"
os.environ["TWILIO_PHONE_NUMBER"] = "whatsapp:+1234567890"

from api.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_health_endpoint(client):
    """Test health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


@patch("api.routes.webhook.get_agent")
@patch("integrations.twilio.send_whatsapp_message")
def test_webhook_endpoint(mock_send, mock_get_agent, client):
    """Test webhook endpoint."""
    # Mock agent
    mock_agent = Mock()
    mock_agent.process_message = Mock(return_value={
        "response": "Hola, ¿en qué puedo ayudarte?",
        "intent": "general",
        "tools_used": []
    })
    mock_get_agent.return_value = mock_agent
    
    # Mock Twilio message sending
    mock_send.return_value = True
    
    # Simulate Twilio webhook request
    response = client.post(
        "/webhook/twilio/whatsapp",
        data={
            "From": "whatsapp:+1234567890",
            "Body": "Hola",
            "MessageSid": "test_sid"
        },
        headers={"X-Twilio-Signature": "test-signature"}
    )
    
    # Should return 200 with TwiML
    assert response.status_code == 200
    assert "<?xml" in response.text


def test_chat_endpoint(client):
    """Test chat endpoint."""
    with patch("api.routes.chat.get_agent") as mock_get_agent:
        mock_agent = Mock()
        mock_agent.process_message = Mock(return_value={
            "response": "Hola, ¿en qué puedo ayudarte?",
            "intent": "general",
            "tools_used": [],
            "conversation_id": "test_user"
        })
        mock_get_agent.return_value = mock_agent
        
        response = client.post(
            "/chat",
            json={
                "message": "Hola",
                "user_id": "test_user"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert data["response"] == "Hola, ¿en qué puedo ayudarte?"

