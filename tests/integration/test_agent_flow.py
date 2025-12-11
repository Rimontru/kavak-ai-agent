"""Integration tests for agent flow."""
import pytest
import os
from unittest.mock import Mock, patch
from agent.kavak_agent import KavakAgent


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client."""
    with patch("agent.kavak_agent.OpenAI") as mock:
        yield mock


@pytest.fixture
def agent(mock_openai_client):
    """Create agent with mocked OpenAI."""
    # Set a dummy API key for testing
    os.environ["OPENAI_API_KEY"] = "test-key"
    return KavakAgent(api_key="test-key")


def test_agent_initialization(agent):
    """Test agent initialization."""
    assert agent is not None
    assert agent.tool_dispatcher is not None
    assert agent.verifier is not None


def test_process_message_basic(agent):
    """Test basic message processing."""
    # Mock OpenAI response
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message = Mock()
    mock_response.choices[0].message.content = "Hola, ¿en qué puedo ayudarte?"
    mock_response.choices[0].message.tool_calls = None
    
    agent.client.chat.completions.create = Mock(return_value=mock_response)
    
    result = agent.process_message(
        user_message="Hola",
        user_id="test_user"
    )
    
    assert "response" in result
    assert result["response"] == "Hola, ¿en qué puedo ayudarte?"


def test_process_message_with_tool_call(agent):
    """Test message processing with tool call."""
    # Mock first response with tool call
    mock_tool_response = Mock()
    mock_tool_response.choices = [Mock()]
    mock_tool_response.choices[0].message = Mock()
    mock_tool_response.choices[0].message.content = None
    mock_tool_response.choices[0].message.tool_calls = [
        Mock(
            id="call_123",
            function=Mock(
                name="kavak_kb",
                arguments='{"topic": "garantias"}'
            )
        )
    ]
    
    # Mock final response
    mock_final_response = Mock()
    mock_final_response.choices = [Mock()]
    mock_final_response.choices[0].message = Mock()
    mock_final_response.choices[0].message.content = "Kavak ofrece garantía de 3 meses..."
    
    # Mock tool result response
    mock_tool_result_response = Mock()
    mock_tool_result_response.choices = [Mock()]
    mock_tool_result_response.choices[0].message = Mock()
    mock_tool_result_response.choices[0].message.content = "Kavak ofrece garantía de 3 meses..."
    
    agent.client.chat.completions.create = Mock(
        side_effect=[mock_tool_response, mock_tool_result_response]
    )
    
    result = agent.process_message(
        user_message="Qué garantías ofrecen?",
        user_id="test_user"
    )
    
    assert "response" in result
    assert "tools_used" in result

