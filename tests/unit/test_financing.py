"""Unit tests for financing service."""
import pytest
from services.financing import (
    calculate_financing,
    calculate_down_payment_percentage,
    format_financing_summary
)


def test_calculate_financing_basic():
    """Test basic financing calculation."""
    result = calculate_financing(price=500000, down_payment=100000, years=5)
    
    assert result["price"] == 500000
    assert result["down_payment"] == 100000
    assert result["financed_amount"] == 400000
    assert result["years"] == 5
    assert result["months"] == 60
    assert result["annual_rate"] == 0.10
    assert result["monthly_payment"] > 0
    assert result["total_paid"] > result["price"]
    assert result["interest_paid"] > 0


def test_calculate_financing_no_down_payment():
    """Test financing with no down payment."""
    result = calculate_financing(price=500000, down_payment=0, years=4)
    
    assert result["down_payment"] == 0
    assert result["financed_amount"] == 500000
    assert result["years"] == 4
    assert result["months"] == 48


def test_calculate_financing_invalid_years():
    """Test financing with invalid years."""
    with pytest.raises(ValueError):
        calculate_financing(price=500000, years=2)  # Too low
    
    with pytest.raises(ValueError):
        calculate_financing(price=500000, years=7)  # Too high


def test_calculate_financing_invalid_down_payment():
    """Test financing with invalid down payment."""
    with pytest.raises(ValueError):
        calculate_financing(price=500000, down_payment=-1000)  # Negative
    
    with pytest.raises(ValueError):
        calculate_financing(price=500000, down_payment=500000)  # Equal to price
    
    with pytest.raises(ValueError):
        calculate_financing(price=500000, down_payment=600000)  # Greater than price


def test_calculate_financing_different_years():
    """Test financing with different year options."""
    price = 500000
    down_payment = 100000
    
    for years in [3, 4, 5, 6]:
        result = calculate_financing(price=price, down_payment=down_payment, years=years)
        assert result["years"] == years
        assert result["months"] == years * 12
        
        # Longer terms should have lower monthly payments
        if years > 3:
            result_prev = calculate_financing(price=price, down_payment=down_payment, years=years-1)
            assert result["monthly_payment"] < result_prev["monthly_payment"]


def test_calculate_down_payment_percentage():
    """Test down payment percentage calculation."""
    percentage = calculate_down_payment_percentage(price=500000, down_payment=100000)
    assert percentage == 20.0
    
    percentage = calculate_down_payment_percentage(price=500000, down_payment=0)
    assert percentage == 0.0


def test_format_financing_summary():
    """Test financing summary formatting."""
    result = calculate_financing(price=500000, down_payment=100000, years=5)
    summary = format_financing_summary(result)
    
    assert "Plan de Financiamiento" in summary
    assert "$500,000.00" in summary or "500000" in summary
    assert "5 años" in summary or "60 meses" in summary

