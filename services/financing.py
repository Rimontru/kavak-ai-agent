"""Financing calculation service."""
import math
from typing import Dict, Optional
from utils.logger import logger


# Constants
ANNUAL_INTEREST_RATE = 0.10  # 10% annual
MIN_YEARS = 3
MAX_YEARS = 6


def calculate_financing(
    price: float,
    down_payment: float = 0.0,
    years: int = 5
) -> Dict[str, float]:
    """
    Calculate financing plan for a vehicle.
    
    Args:
        price: Vehicle price
        down_payment: Down payment amount
        years: Financing period in years (3-6)
        
    Returns:
        Dictionary with financing details:
        - monthly_payment: Monthly payment amount
        - total_paid: Total amount paid over the period
        - interest_paid: Total interest paid
        - financed_amount: Amount being financed
        - down_payment: Down payment amount
        - years: Financing period
        - months: Financing period in months
        
    Raises:
        ValueError: If years is not between 3 and 6, or if down_payment >= price
    """
    # Validate years
    if years < MIN_YEARS or years > MAX_YEARS:
        raise ValueError(
            f"Financing period must be between {MIN_YEARS} and {MAX_YEARS} years"
        )
    
    # Validate down payment
    if down_payment < 0:
        raise ValueError("Down payment cannot be negative")
    
    if down_payment >= price:
        raise ValueError("Down payment must be less than vehicle price")
    
    # Calculate financed amount
    financed_amount = price - down_payment
    
    if financed_amount <= 0:
        raise ValueError("Financed amount must be greater than 0")
    
    # Convert annual rate to monthly rate
    monthly_rate = ANNUAL_INTEREST_RATE / 12
    
    # Number of months
    months = years * 12
    
    # Calculate monthly payment using annuity formula
    # M = P * [r(1+r)^n] / [(1+r)^n - 1]
    if monthly_rate == 0:
        monthly_payment = financed_amount / months
    else:
        numerator = monthly_rate * ((1 + monthly_rate) ** months)
        denominator = ((1 + monthly_rate) ** months) - 1
        monthly_payment = financed_amount * (numerator / denominator)
    
    # Round to 2 decimal places
    monthly_payment = round(monthly_payment, 2)
    
    # Calculate total paid
    total_paid = (monthly_payment * months) + down_payment
    
    # Calculate total interest
    interest_paid = total_paid - price
    
    return {
        "monthly_payment": monthly_payment,
        "total_paid": round(total_paid, 2),
        "interest_paid": round(interest_paid, 2),
        "financed_amount": round(financed_amount, 2),
        "down_payment": round(down_payment, 2),
        "years": years,
        "months": months,
        "annual_rate": ANNUAL_INTEREST_RATE,
        "price": round(price, 2)
    }


def calculate_down_payment_percentage(
    price: float,
    down_payment: float
) -> float:
    """
    Calculate down payment as percentage of price.
    
    Args:
        price: Vehicle price
        down_payment: Down payment amount
        
    Returns:
        Down payment percentage
    """
    if price <= 0:
        return 0.0
    return round((down_payment / price) * 100, 2)


def format_financing_summary(financing_data: Dict[str, float]) -> str:
    """
    Format financing data as a human-readable summary.
    
    Args:
        financing_data: Output from calculate_financing
        
    Returns:
        Formatted string summary
    """
    return (
        f"Plan de Financiamiento:\n"
        f"- Precio del vehículo: ${financing_data['price']:,.2f}\n"
        f"- Enganche: ${financing_data['down_payment']:,.2f}\n"
        f"- Monto financiado: ${financing_data['financed_amount']:,.2f}\n"
        f"- Plazo: {financing_data['years']} años ({financing_data['months']} meses)\n"
        f"- Tasa de interés: {financing_data['annual_rate']*100:.1f}% anual\n"
        f"- Mensualidad: ${financing_data['monthly_payment']:,.2f}\n"
        f"- Total a pagar: ${financing_data['total_paid']:,.2f}\n"
        f"- Intereses totales: ${financing_data['interest_paid']:,.2f}"
    )

