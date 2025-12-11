"""Intent classification for user messages."""
from typing import Dict, Optional
from utils.logger import logger


# Keywords for intent classification
INTENT_KEYWORDS = {
    "search_car": [
        "busco", "quiero", "necesito", "auto", "carro", "vehículo", "coche",
        "marca", "modelo", "precio", "año", "kilometraje", "km",
        "mazda", "toyota", "bmw", "honda", "nissan", "ford", "chevrolet",
        "recomendación", "opciones", "catálogo", "disponible"
    ],
    "financing": [
        "financiamiento", "mensualidad", "enganche", "crédito", "pago",
        "meses", "años", "plazo", "tasa", "interés", "cuota", "prestamo"
    ],
    "kavak_info": [
        "kavak", "garantía", "proceso", "sede", "ubicación", "beneficio",
        "certificación", "app", "postventa", "inspección", "venta", "compra",
        "como funciona", "que es", "información"
    ],
    "general": [
        "hola", "gracias", "adiós", "ayuda", "saludo", "buenos días",
        "buenas tardes", "buenas noches"
    ]
}


def classify_intent(message: str) -> str:
    """
    Classify user intent from message.
    
    Args:
        message: User message
        
    Returns:
        Intent string: 'search_car', 'financing', 'kavak_info', or 'general'
    """
    if not message:
        return "general"
    
    message_lower = message.lower()
    
    # Count keyword matches for each intent
    scores = {
        "search_car": 0,
        "financing": 0,
        "kavak_info": 0,
        "general": 0
    }
    
    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in message_lower:
                scores[intent] += 1
    
    # Get intent with highest score
    max_score = max(scores.values())
    
    if max_score == 0:
        return "general"
    
    # Return intent with highest score
    for intent, score in scores.items():
        if score == max_score:
            return intent
    
    return "general"


def get_intent_confidence(message: str, intent: str) -> float:
    """
    Get confidence score for an intent classification.
    
    Args:
        message: User message
        intent: Classified intent
        
    Returns:
        Confidence score between 0 and 1
    """
    if not message:
        return 0.0
    
    message_lower = message.lower()
    keywords = INTENT_KEYWORDS.get(intent, [])
    
    if not keywords:
        return 0.0
    
    matches = sum(1 for keyword in keywords if keyword in message_lower)
    total_keywords = len(keywords)
    
    # Normalize to 0-1 range
    confidence = min(matches / max(total_keywords, 1), 1.0)
    
    return confidence

