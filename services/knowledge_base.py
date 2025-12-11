"""Knowledge base for Kavak information."""
from typing import Dict, List, Optional
from utils.logger import logger


# Knowledge base structure with Kavak information
KAVAK_KB: Dict[str, Dict[str, str]] = {
    "propuesta_valor": {
        "title": "Propuesta de Valor de Kavak",
        "content": (
            "Kavak México es una plataforma líder en compra y venta de autos usados "
            "a los mejores precios del mercado. Ofrecemos autos 100% certificados que "
            "pasan por una inspección integral, garantía de 3 meses (extensible a 1 año), "
            "periodo de prueba de 7 días o 300 km, y planes de financiamiento flexibles. "
            "Todo el proceso se puede realizar de forma digital sin necesidad de visitar un centro."
        )
    },
    "garantias": {
        "title": "Garantías y Periodo de Prueba",
        "content": (
            "Kavak ofrece garantía de 3 meses en todos los autos, con posibilidad de "
            "extenderla a 1 año con Kavak Total. Además, tienes un periodo de prueba de "
            "7 días o 300 km. Si el auto no te convence, puedes devolverlo y te ayudamos "
            "a encontrar el auto de tus sueños."
        )
    },
    "proceso_compra": {
        "title": "Proceso de Compra",
        "content": (
            "El proceso de compra en Kavak es simple y digital: "
            "1. Explora nuestro catálogo en línea en kavak.com "
            "2. Selecciona el auto que te interese y haz clic en 'Me interesa' "
            "3. Agenda una cita por videollamada para ver el auto en detalle "
            "4. Puedes proceder al pago directamente o agendar una reserva a domicilio "
            "5. Todo el papeleo se realiza de forma digital, sin salir de casa"
        )
    },
    "proceso_venta": {
        "title": "Proceso de Venta",
        "content": (
            "Para vender tu auto con Kavak: "
            "1. Cotiza tu auto en 2 minutos en nuestra plataforma "
            "2. Programa una inspección "
            "3. Si tu vehículo cumple con nuestros estándares de calidad, recibes una oferta "
            "4. Tienes tres opciones: depósito inmediato, pago en 30 días, o pago ahora "
            "5. También puedes usar tu auto como enganche para comprar otro vehículo"
        )
    },
    "financiamiento": {
        "title": "Planes de Financiamiento",
        "content": (
            "Kavak ofrece planes de pago a meses adaptados a tus necesidades: "
            "1. Solicita tu plan de pagos en menos de 2 minutos "
            "2. Completa tus datos y valídalos "
            "3. Realiza el primer pago y domicilia los pagos mensuales "
            "4. Agenda la entrega, firma el contrato y recibe las llaves "
            "Puedes usar tu auto actual como enganche para el nuevo vehículo."
        )
    },
    "sedes": {
        "title": "Sedes de Kavak en México",
        "content": (
            "Kavak cuenta con 15 sedes y 13 centros de inspección cubriendo casi todo el territorio nacional. "
            "Principales ciudades con sedes: "
            "- Ciudad de México (múltiples ubicaciones: Plaza Fortuna, Patio Santa Fe, Tlalnepantla, "
            "El Rosario Town Center, Cosmopol, Antara Fashion Hall, Artz Pedregal) "
            "- Monterrey (Punto Valle, Nuevo Sur) "
            "- Guadalajara (Midtown, Punto Sur) "
            "- Puebla (Explanada, Las Torres) "
            "- Querétaro (Puerta la Victoria) "
            "- Cuernavaca (Forum Cuernavaca) "
            "Horarios típicos: Lunes a Domingo de 9:00 a.m. a 6:00 p.m."
        )
    },
    "certificacion": {
        "title": "Autos 100% Certificados",
        "content": (
            "Todos los autos que salen al mercado a través de Kavak pasan por una evaluación integral "
            "antes de ser comprados. El proceso de inspección integral incluye evaluación del diseño "
            "exterior, interior y del motor. Esto asegura la calidad del sello Kavak en todos los "
            "vehículos de la cartera de la marca."
        )
    },
    "app_postventa": {
        "title": "Aplicación Postventa",
        "content": (
            "Kavak ofrece una aplicación móvil donde cada cliente puede acceder a toda la información "
            "detallada de su vehículo: información sobre servicios y garantías, mantenimiento del vehículo, "
            "y un canal de comunicación con el equipo de Kavak. "
            "Funcionalidades: aplicar garantía, ampliar garantía a Kavak Total, agendar servicios de "
            "mantenimiento (básico, media y larga vida), consultar y solicitar trámites, cotizar tu auto, "
            "y consultar nuestro catálogo."
        )
    },
    "beneficios": {
        "title": "Beneficios de Comprar o Vender con Kavak",
        "content": (
            "Beneficios principales: "
            "- Mejores precios del mercado para comprar y vender "
            "- Autos 100% certificados con inspección integral "
            "- Puedes ofrecer tu vehículo como medio de pago "
            "- Plan de pago a meses flexible "
            "- Todo el papeleo se puede realizar de forma digital "
            "- Periodo de prueba de 7 días o 300 km "
            "- Garantía de 3 meses (extensible a 1 año) "
            "- Aplicación postventa para gestionar tu auto"
        )
    }
}


def search_kb(topic: str) -> Optional[str]:
    """
    Search for information in the knowledge base.
    
    Args:
        topic: Topic to search for (e.g., "garantias", "proceso_compra", "sedes")
        
    Returns:
        Content string or None if not found
    """
    topic_lower = topic.lower().strip()
    
    # Direct match
    if topic_lower in KAVAK_KB:
        entry = KAVAK_KB[topic_lower]
        return f"{entry['title']}\n\n{entry['content']}"
    
    # Fuzzy search in keys
    matching_keys = []
    for key in KAVAK_KB.keys():
        if topic_lower in key or key in topic_lower:
            matching_keys.append(key)
    
    if matching_keys:
        # Return the first match
        entry = KAVAK_KB[matching_keys[0]]
        return f"{entry['title']}\n\n{entry['content']}"
    
    # Search in content
    for key, entry in KAVAK_KB.items():
        if topic_lower in entry['content'].lower() or topic_lower in entry['title'].lower():
            return f"{entry['title']}\n\n{entry['content']}"
    
    logger.warning(f"Topic '{topic}' not found in knowledge base")
    return None


def get_all_topics() -> List[str]:
    """
    Get list of all available topics.
    
    Returns:
        List of topic keys
    """
    return list(KAVAK_KB.keys())


def get_kb_entry(topic: str) -> Optional[Dict[str, str]]:
    """
    Get a specific KB entry.
    
    Args:
        topic: Topic key
        
    Returns:
        Entry dictionary or None
    """
    return KAVAK_KB.get(topic.lower().strip())

