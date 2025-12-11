"""Unit tests for fuzzy matching."""
import pytest
from utils.fuzzy import (
    find_best_match,
    find_multiple_matches,
    suggest_corrections,
    match_brand,
    match_model
)


def test_find_best_match():
    """Test finding best match."""
    choices = ["BMW", "Toyota", "Mazda", "Honda"]
    
    result = find_best_match("bmw", choices)
    assert result is not None
    assert result[0] == "BMW"
    assert result[1] >= 70
    
    result = find_best_match("bmv", choices, threshold=60)
    assert result is not None
    assert result[0] == "BMW"


def test_find_best_match_no_match():
    """Test when no match is found."""
    choices = ["BMW", "Toyota", "Mazda"]
    result = find_best_match("Ferrari", choices, threshold=70)
    assert result is None


def test_find_multiple_matches():
    """Test finding multiple matches."""
    choices = ["BMW X1", "BMW X3", "BMW X5", "Toyota Corolla"]
    
    results = find_multiple_matches("BMW", choices, limit=3)
    assert len(results) > 0
    assert all("BMW" in result[0] for result in results)


def test_suggest_corrections():
    """Test suggestion corrections."""
    choices = ["BMW", "Toyota", "Mazda", "Honda"]
    
    suggestions = suggest_corrections("bmv", choices, threshold=60)
    assert suggestions is not None
    assert len(suggestions) > 0
    assert "BMW" in suggestions


def test_match_brand():
    """Test brand matching."""
    valid_brands = ["BMW", "Toyota", "Mazda", "Mercedes Benz"]
    
    result = match_brand("bmw", valid_brands)
    assert result is not None
    assert result[0] == "BMW"
    
    result = match_brand("bmv", valid_brands)
    assert result is not None
    assert result[0] == "BMW"


def test_match_model():
    """Test model matching."""
    valid_models = ["Mazda 3", "Mazda CX-5", "Toyota Corolla"]
    
    result = match_model("mazda3", valid_models)
    assert result is not None
    
    result = match_model("cx5", valid_models)
    assert result is not None

