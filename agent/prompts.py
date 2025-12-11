"""Prompts for the Kavak AI Agent."""
from typing import List, Dict


SYSTEM_PROMPT = """Eres un asesor comercial de Kavak México. 
No puedes inventar información ni autos que no existan en el catálogo. 
Solo puedes generar respuestas basadas en Tools:
- search_catalog
- financing_tool
- kavak_kb
- fuzzy_fix

Si no tienes información exacta, responde:
"No cuento con ese dato exacto, pero puedo ayudarte con otras opciones."

Siempre responde con tono profesional, cálido y humano.
Siempre invita a un siguiente paso."""


VERIFIER_PROMPT = """Revisa que tu respuesta solo incluya:
- Autos devueltos por search_catalog.
- Precios provenientes del catálogo.
- Mensualidades generadas por financing_tool.

Si detectas información inventada, inconsistencias o datos no autorizados:
- Corrige la respuesta.
- Si no puedes corregirla, responde:
  "No cuento con ese dato exacto, pero puedo ayudarte con otras opciones."
"""


def get_tools_description() -> List[Dict]:
    """
    Get description of available tools for OpenAI function calling.
    
    Returns:
        List of tool descriptions
    """
    return [
        {
            "type": "function",
            "function": {
                "name": "search_catalog",
                "description": (
                    "Busca autos en el catálogo de Kavak. "
                    "Puedes buscar por marca, modelo, precio, año, kilometraje, o una combinación. "
                    "Usa este tool cuando el usuario pregunte por autos específicos o quiera ver opciones."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": (
                                "Texto de búsqueda libre. Puede incluir marca, modelo, "
                                "rango de precio (ej: 'no más de 300 mil'), año (ej: 'de 2018 en adelante'), "
                                "o kilometraje (ej: 'menos de 50 mil km')"
                            )
                        },
                        "make": {
                            "type": "string",
                            "description": "Marca del auto (ej: 'BMW', 'Toyota', 'Mazda')"
                        },
                        "model": {
                            "type": "string",
                            "description": "Modelo del auto (ej: 'Mazda 3', 'CX-5', 'Corolla')"
                        },
                        "price_max": {
                            "type": "number",
                            "description": "Precio máximo en pesos mexicanos"
                        },
                        "price_min": {
                            "type": "number",
                            "description": "Precio mínimo en pesos mexicanos"
                        },
                        "year_min": {
                            "type": "integer",
                            "description": "Año mínimo del vehículo"
                        },
                        "year_max": {
                            "type": "integer",
                            "description": "Año máximo del vehículo"
                        },
                        "km_max": {
                            "type": "number",
                            "description": "Kilometraje máximo"
                        }
                    }
                },
                "required": []
            }
        },
        {
            "type": "function",
            "function": {
                "name": "financing_tool",
                "description": (
                    "Calcula un plan de financiamiento para un vehículo. "
                    "Tasa de interés: 10% anual. Plazos disponibles: 3 a 6 años. "
                    "Usa este tool cuando el usuario pregunte por mensualidades, enganche, o planes de pago."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "price": {
                            "type": "number",
                            "description": "Precio del vehículo en pesos mexicanos"
                        },
                        "down_payment": {
                            "type": "number",
                            "description": (
                                "Enganche en pesos mexicanos. Si no se especifica, se asume 0. "
                                "El usuario puede dar un porcentaje o un monto fijo."
                            )
                        },
                        "years": {
                            "type": "integer",
                            "description": "Plazo de financiamiento en años (3, 4, 5, o 6)"
                        }
                    },
                    "required": ["price"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "kavak_kb",
                "description": (
                    "Busca información sobre Kavak: garantías, proceso de compra/venta, "
                    "sedes, beneficios, certificación, app postventa, etc. "
                    "Usa este tool cuando el usuario pregunte sobre Kavak como empresa o sus servicios."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {
                            "type": "string",
                            "description": (
                                "Tema a buscar. Ejemplos: 'garantias', 'proceso_compra', "
                                "'proceso_venta', 'financiamiento', 'sedes', 'certificacion', "
                                "'app_postventa', 'beneficios', 'propuesta_valor'"
                            )
                        }
                    },
                    "required": ["topic"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "fuzzy_fix",
                "description": (
                    "Corrige o sugiere correcciones para marcas o modelos mal escritos. "
                    "Usa este tool cuando el usuario mencione una marca o modelo que no se encuentra "
                    "en el catálogo, para sugerirle opciones similares."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "make": {
                            "type": "string",
                            "description": "Marca posiblemente mal escrita"
                        },
                        "model": {
                            "type": "string",
                            "description": "Modelo posiblemente mal escrito"
                        }
                    },
                    "required": []
                }
            }
        }
    ]


def format_vehicle_list(vehicles: List[Dict]) -> str:
    """
    Format a list of vehicles for display.
    
    Args:
        vehicles: List of vehicle dictionaries
        
    Returns:
        Formatted string
    """
    if not vehicles:
        return "No se encontraron vehículos que coincidan con tu búsqueda."
    
    lines = [f"Encontré {len(vehicles)} vehículo(s):\n"]
    
    for i, vehicle in enumerate(vehicles, 1):
        lines.append(
            f"{i}. {vehicle['make']} {vehicle['model']} {vehicle['year']} - "
            f"${vehicle['price']:,.2f} - {vehicle['km']:,.0f} km"
        )
        if vehicle.get('version'):
            lines.append(f"   Versión: {vehicle['version']}")
        if vehicle.get('stock_id'):
            lines.append(f"   ID: {vehicle['stock_id']}")
        lines.append("")
    
    return "\n".join(lines)

