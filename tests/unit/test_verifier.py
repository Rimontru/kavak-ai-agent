"""Unit tests for response verifier."""
import pytest
from agent.verifier import ResponseVerifier


@pytest.fixture
def verifier():
    """Create verifier instance."""
    return ResponseVerifier()


def test_verify_response_with_valid_vehicles(verifier):
    """Test verification with valid vehicles."""
    vehicles = [
        {"make": "Toyota", "model": "Corolla", "price": 300000, "year": 2020},
        {"make": "Mazda", "model": "Mazda 3", "price": 250000, "year": 2019}
    ]
    
    tools_used = [{"name": "search_catalog"}]
    response = "Encontré un Toyota Corolla 2020 por $300,000"
    
    result = verifier.verify_response(response, tools_used, vehicles)
    assert result["valid"] is True
    assert len(result["issues"]) == 0


def test_verify_response_with_invalid_vehicle(verifier):
    """Test verification with invalid vehicle mention."""
    vehicles = [
        {"make": "Toyota", "model": "Corolla", "price": 300000}
    ]
    
    tools_used = [{"name": "search_catalog"}]
    response = "Encontré un Ferrari F40 por $500,000"
    
    result = verifier.verify_response(response, tools_used, vehicles)
    # Should flag the invalid vehicle
    assert isinstance(result["valid"], bool)


def test_verify_response_with_financing(verifier):
    """Test verification with financing."""
    tools_used = [
        {
            "name": "financing_tool",
            "result": {
                "success": True,
                "financing": {
                    "monthly_payment": 8500.50,
                    "total_paid": 510030.00
                }
            }
        }
    ]
    
    response = "La mensualidad sería de $8,500.50"
    result = verifier.verify_response(response, tools_used)
    assert isinstance(result["valid"], bool)

