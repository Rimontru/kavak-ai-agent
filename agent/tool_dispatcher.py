"""Tool dispatcher for executing agent tools."""
from typing import Dict, Any, Optional, List
from utils.logger import logger
from services.catalog import get_catalog_service
from services.financing import calculate_financing
from services.knowledge_base import search_kb
from utils.fuzzy import suggest_corrections


class ToolDispatcher:
    """Dispatches and executes tools for the agent."""
    
    def __init__(self):
        """Initialize tool dispatcher."""
        self.catalog_service = get_catalog_service()
    
    def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a tool by name.
        
        Args:
            tool_name: Name of the tool to execute
            **kwargs: Tool-specific arguments
            
        Returns:
            Tool execution result
        """
        try:
            if tool_name == "search_catalog":
                return self._search_catalog(**kwargs)
            elif tool_name == "financing_tool":
                return self._financing_tool(**kwargs)
            elif tool_name == "kavak_kb":
                return self._kavak_kb(**kwargs)
            elif tool_name == "fuzzy_fix":
                return self._fuzzy_fix(**kwargs)
            else:
                logger.warning(f"Unknown tool: {tool_name}")
                return {
                    "error": f"Unknown tool: {tool_name}",
                    "success": False
                }
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}", exc_info=True)
            return {
                "error": str(e),
                "success": False
            }
    
    def _search_catalog(
        self,
        query: Optional[str] = None,
        make: Optional[str] = None,
        model: Optional[str] = None,
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        year_min: Optional[int] = None,
        year_max: Optional[int] = None,
        km_max: Optional[float] = None
    ) -> Dict[str, Any]:
        """Execute search_catalog tool."""
        vehicles = self.catalog_service.search(
            query=query,
            make=make,
            model=model,
            price_min=price_min,
            price_max=price_max,
            year_min=year_min,
            year_max=year_max,
            km_max=km_max,
            limit=5
        )
        
        return {
            "success": True,
            "vehicles": vehicles,
            "count": len(vehicles)
        }
    
    def _financing_tool(
        self,
        price: float,
        down_payment: float = 0.0,
        years: int = 5
    ) -> Dict[str, Any]:
        """Execute financing_tool."""
        try:
            result = calculate_financing(
                price=price,
                down_payment=down_payment,
                years=years
            )
            return {
                "success": True,
                "financing": result
            }
        except ValueError as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _kavak_kb(self, topic: str) -> Dict[str, Any]:
        """Execute kavak_kb tool."""
        content = search_kb(topic)
        
        if content:
            return {
                "success": True,
                "content": content,
                "topic": topic
            }
        else:
            return {
                "success": False,
                "error": f"Topic '{topic}' not found in knowledge base",
                "available_topics": [
                    "propuesta_valor", "garantias", "proceso_compra",
                    "proceso_venta", "financiamiento", "sedes",
                    "certificacion", "app_postventa", "beneficios"
                ]
            }
    
    def _fuzzy_fix(
        self,
        make: Optional[str] = None,
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute fuzzy_fix tool."""
        result = {
            "success": True,
            "suggestions": {}
        }
        
        if make:
            valid_makes = self.catalog_service.get_all_makes()
            suggestions = suggest_corrections(make, valid_makes, threshold=60)
            if suggestions:
                result["suggestions"]["make"] = suggestions
        
        if model:
            valid_models = self.catalog_service.get_all_models(make=make)
            suggestions = suggest_corrections(model, valid_models, threshold=60)
            if suggestions:
                result["suggestions"]["model"] = suggestions
        
        if not result["suggestions"]:
            result["success"] = False
            result["error"] = "No suggestions found"
        
        return result

