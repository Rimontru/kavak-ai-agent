"""Unit tests for intent classifier."""
import pytest
from agent.intent_classifier import classify_intent, get_intent_confidence


def test_classify_intent_search_car():
    """Test classification of search_car intent."""
    assert classify_intent("busco un auto Toyota") == "search_car"
    assert classify_intent("quiero ver opciones de Mazda") == "search_car"
    assert classify_intent("necesito un vehículo") == "search_car"
    assert classify_intent("qué autos tienen disponibles?") == "search_car"


def test_classify_intent_financing():
    """Test classification of financing intent."""
    assert classify_intent("cuánto sería la mensualidad?") == "financing"
    assert classify_intent("quiero información sobre financiamiento") == "financing"
    assert classify_intent("qué enganche necesito?") == "financing"


def test_classify_intent_kavak_info():
    """Test classification of kavak_info intent."""
    assert classify_intent("qué es Kavak?") == "kavak_info"
    assert classify_intent("dónde están las sedes?") == "kavak_info"
    assert classify_intent("cuál es el proceso de compra?") == "kavak_info"
    assert classify_intent("qué garantías ofrecen?") == "kavak_info"


def test_classify_intent_general():
    """Test classification of general intent."""
    assert classify_intent("hola") == "general"
    assert classify_intent("gracias") == "general"
    assert classify_intent("") == "general"
    assert classify_intent("buenos días") == "general"


def test_get_intent_confidence():
    """Test intent confidence calculation."""
    message = "busco un auto Toyota"
    confidence = get_intent_confidence(message, "search_car")
    assert 0 <= confidence <= 1
    
    confidence = get_intent_confidence(message, "financing")
    assert confidence < get_intent_confidence(message, "search_car")

