"""Text processing utilities."""
import re
import unicodedata
from typing import Dict, List, Optional


# Common brand/model aliases and corrections
BRAND_ALIASES: Dict[str, str] = {
    "bmw": "BMW",
    "bmv": "BMW",
    "mercedes": "Mercedes Benz",
    "mercedes benz": "Mercedes Benz",
    "mercedes-benz": "Mercedes Benz",
    "mb": "Mercedes Benz",
    "vw": "Volkswagen",
    "volkswagen": "Volkswagen",
    "toyota": "Toyota",
    "honda": "Honda",
    "nissan": "Nissan",
    "mazda": "Mazda",
    "ford": "Ford",
    "chevrolet": "Chevrolet",
    "kia": "KIA",
    "kia motors": "KIA",
    "renault": "Renault",
    "dodge": "Dodge",
    "jeep": "Jeep",
    "land rover": "Land Rover",
    "mini": "Mini",
    "infiniti": "Infiniti",
    "lincoln": "Lincoln",
    "volvo": "Volvo",
    "audi": "Audi",
    "peugeot": "Peugeot",
    "suzuki": "Suzuki",
    "seat": "Seat",
    "fiat": "Fiat",
    "mg": "MG",
    "jac": "JAC",
}

MODEL_ALIASES: Dict[str, str] = {
    "mazda3": "Mazda 3",
    "mazda 3": "Mazda 3",
    "cx-5": "CX-5",
    "cx5": "CX-5",
    "cx-9": "CX-9",
    "cx9": "CX-9",
    "serie 1": "Serie 1",
    "serie 2": "Serie 2",
    "serie 3": "Serie 3",
    "serie 7": "Serie 7",
    "x1": "X1",
    "x3": "X3",
    "x5": "X5",
    "clase a": "Clase A",
    "clase c": "Clase C",
    "clase cla": "Clase CLA",
}


def normalize_text(text: str) -> str:
    """
    Normalize text for matching: lowercase, remove accents, remove special chars.
    
    Args:
        text: Input text
        
    Returns:
        Normalized text
    """
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower().strip()
    
    # Remove accents
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    
    # Remove special characters except spaces and alphanumeric
    text = re.sub(r"[^a-z0-9\s]", "", text)
    
    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)
    
    return text.strip()


def normalize_brand(brand: str) -> str:
    """
    Normalize brand name using aliases.
    
    Args:
        brand: Brand name
        
    Returns:
        Normalized brand name
    """
    if not brand:
        return ""
    
    normalized = normalize_text(brand)
    return BRAND_ALIASES.get(normalized, brand.title())


def normalize_model(model: str) -> str:
    """
    Normalize model name using aliases.
    
    Args:
        model: Model name
        
    Returns:
        Normalized model name
    """
    if not model:
        return ""
    
    normalized = normalize_text(model)
    return MODEL_ALIASES.get(normalized, model.title())


def extract_price_range(text: str) -> Optional[tuple]:
    """
    Extract price range from text.
    
    Examples:
        "no más de 300 mil" -> (0, 300000)
        "entre 200 y 400 mil" -> (200000, 400000)
        "más de 500 mil" -> (500000, None)
    
    Args:
        text: Input text
        
    Returns:
        Tuple of (min_price, max_price) or None
    """
    if not text:
        return None
    
    text = normalize_text(text)
    
    # Pattern for "no más de X" or "máximo X"
    max_pattern = r"(?:no\s+m[aá]s\s+de|m[aá]ximo|hasta|menos\s+de)\s+(\d+)\s*(?:mil|k|000)?"
    max_match = re.search(max_pattern, text)
    
    # Pattern for "más de X" or "mínimo X"
    min_pattern = r"(?:m[aá]s\s+de|m[ií]nimo|desde|al\s+menos)\s+(\d+)\s*(?:mil|k|000)?"
    min_match = re.search(min_pattern, text)
    
    # Pattern for "entre X y Y"
    range_pattern = r"entre\s+(\d+)\s*(?:mil|k|000)?\s+y\s+(\d+)\s*(?:mil|k|000)?"
    range_match = re.search(range_pattern, text)
    
    min_price = None
    max_price = None
    
    if range_match:
        min_val = int(range_match.group(1))
        max_val = int(range_match.group(2))
        # Convert to full price if "mil" is mentioned
        if "mil" in text or "k" in text:
            min_price = min_val * 1000
            max_price = max_val * 1000
        else:
            min_price = min_val
            max_price = max_val
    else:
        if max_match:
            val = int(max_match.group(1))
            max_price = val * 1000 if "mil" in text or "k" in text else val
        
        if min_match:
            val = int(min_match.group(1))
            min_price = val * 1000 if "mil" in text or "k" in text else val
    
    if min_price is None and max_price is None:
        return None
    
    return (min_price, max_price)


def extract_year_range(text: str) -> Optional[tuple]:
    """
    Extract year range from text.
    
    Examples:
        "de 2018 en adelante" -> (2018, None)
        "entre 2015 y 2020" -> (2015, 2020)
        "no más antiguo que 2017" -> (2017, None)
    
    Args:
        text: Input text
        
    Returns:
        Tuple of (min_year, max_year) or None
    """
    if not text:
        return None
    
    text = normalize_text(text)
    
    # Pattern for year ranges
    year_pattern = r"\b(19|20)\d{2}\b"
    years = [int(match.group()) for match in re.finditer(year_pattern, text)]
    
    if not years:
        return None
    
    min_year = min(years)
    max_year = max(years)
    
    # Check for "en adelante" or "o más nuevo"
    if re.search(r"(?:en\s+adelante|o\s+m[aá]s\s+nuevo|desde)", text):
        return (min_year, None)
    
    # If multiple years, assume range
    if len(years) > 1:
        return (min_year, max_year)
    
    # Single year
    return (min_year, None)


def extract_km_range(text: str) -> Optional[tuple]:
    """
    Extract kilometer range from text.
    
    Args:
        text: Input text
        
    Returns:
        Tuple of (min_km, max_km) or None
    """
    if not text:
        return None
    
    text = normalize_text(text)
    
    # Pattern for km mentions
    km_pattern = r"(\d+)\s*(?:mil\s+)?km"
    km_matches = re.findall(km_pattern, text)
    
    if not km_matches:
        return None
    
    km_values = []
    for match in km_matches:
        val = int(match)
        # If "mil km" is mentioned, multiply by 1000
        if "mil" in text:
            val *= 1000
        km_values.append(val)
    
    if not km_values:
        return None
    
    min_km = min(km_values)
    max_km = max(km_values)
    
    # Check for "no más de X km"
    if re.search(r"no\s+m[aá]s\s+de", text):
        return (None, max_km)
    
    return (min_km, max_km)

