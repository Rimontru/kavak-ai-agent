"""Response verifier to prevent hallucinations."""
from typing import Any, Dict, List, Optional
from utils.logger import logger
from services.catalog import get_catalog_service


class ResponseVerifier:
    """Verifies agent responses to prevent hallucinations."""
    
    def __init__(self):
        """Initialize verifier."""
        self.catalog_service = get_catalog_service()
    
    def verify_response(
        self,
        response: str,
        tools_used: List[Dict],
        vehicles_found: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Verify that response doesn't contain hallucinated information.
        
        Args:
            response: Agent response text
            tools_used: List of tools that were used
            vehicles_found: List of vehicles found (if search_catalog was used)
            
        Returns:
            Verification result with 'valid' flag and 'issues' list
        """
        issues = []
        response_lower = response.lower()
        
        # Check if search_catalog was used
        search_used = any(tool.get("name") == "search_catalog" for tool in tools_used)
        
        # Check if financing_tool was used
        financing_used = any(tool.get("name") == "financing_tool" for tool in tools_used)
        
        # Extract vehicle mentions from response
        if search_used and vehicles_found:
            # Verify that mentioned vehicles exist in the found list
            vehicle_mentions = self._extract_vehicle_mentions(response)
            
            for mention in vehicle_mentions:
                if not self._vehicle_exists(mention, vehicles_found):
                    issues.append(
                        f"Vehicle mentioned but not in search results: {mention}"
                    )
            
            # Verify prices mentioned match catalog prices
            price_issues = self._verify_prices(response, vehicles_found)
            issues.extend(price_issues)
        
        # Verify financing calculations
        if financing_used:
            financing_issues = self._verify_financing(response, tools_used)
            issues.extend(financing_issues)
        
        # Check for common hallucination patterns
        hallucination_patterns = [
            "no tenemos ese modelo",
            "ese auto no está disponible",
            "no contamos con",
        ]
        
        # If response says something is not available but we didn't search, flag it
        if not search_used:
            for pattern in hallucination_patterns:
                if pattern in response_lower:
                    issues.append(
                        f"Response claims unavailability without searching catalog"
                    )
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "response": response
        }
    
    def _extract_vehicle_mentions(self, response: str) -> List[str]:
        """
        Extract vehicle mentions from response.
        
        Args:
            response: Response text
            
        Returns:
            List of vehicle mentions (make + model combinations)
        """
        # Simple extraction - look for common patterns
        # This is a basic implementation, could be improved with NLP
        mentions = []
        
        # Look for "Marca Modelo" patterns
        import re
        pattern = r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+([A-Z][a-z0-9-]+)"
        matches = re.findall(pattern, response)
        
        for match in matches:
            mentions.append(f"{match[0]} {match[1]}")
        
        return mentions
    
    def _vehicle_exists(self, mention: str, vehicles: List[Dict]) -> bool:
        """
        Check if a mentioned vehicle exists in the vehicles list.
        
        Args:
            mention: Vehicle mention (e.g., "BMW X3")
            vehicles: List of vehicle dictionaries
            
        Returns:
            True if vehicle exists
        """
        mention_lower = mention.lower()
        
        for vehicle in vehicles:
            make_model = f"{vehicle.get('make', '')} {vehicle.get('model', '')}".lower()
            if mention_lower in make_model or make_model in mention_lower:
                return True
        
        return False
    
    def _verify_prices(self, response: str, vehicles: List[Dict]) -> List[str]:
        """
        Verify that prices mentioned in response match catalog prices.
        
        Args:
            response: Response text
            vehicles: List of vehicles found
            
        Returns:
            List of price verification issues
        """
        issues = []
        import re
        
        # Extract price mentions
        price_pattern = r"\$?\s*(\d{1,3}(?:[,\s]\d{3})*(?:\.\d{2})?)"
        price_matches = re.findall(price_pattern, response)
        
        # Convert to float
        mentioned_prices = []
        for match in price_matches:
            try:
                price_str = match.replace(",", "").replace(" ", "")
                price = float(price_str)
                mentioned_prices.append(price)
            except ValueError:
                continue
        
        # Check if mentioned prices match any vehicle price (with tolerance)
        vehicle_prices = [v.get("price", 0) for v in vehicles]
        tolerance = 1000  # Allow $1000 tolerance
        
        for mentioned_price in mentioned_prices:
            matches = any(
                abs(mentioned_price - vp) <= tolerance
                for vp in vehicle_prices
            )
            if not matches and vehicle_prices:
                issues.append(
                    f"Price ${mentioned_price:,.2f} mentioned but doesn't match any vehicle price"
                )
        
        return issues
    
    def _verify_financing(self, response: str, tools_used: List[Dict]) -> List[str]:
        """
        Verify financing calculations mentioned in response.
        
        Args:
            response: Response text
            tools_used: List of tools used
            
        Returns:
            List of financing verification issues
        """
        issues = []
        
        # Find financing_tool result
        financing_tool = next(
            (tool for tool in tools_used if tool.get("name") == "financing_tool"),
            None
        )
        
        if not financing_tool or not financing_tool.get("result", {}).get("success"):
            return issues
        
        financing_data = financing_tool["result"].get("financing", {})
        expected_monthly = financing_data.get("monthly_payment", 0)
        
        # Extract monthly payment mentions from response
        import re
        monthly_pattern = r"(?:mensualidad|pago\s+mensual|cuota)\s*(?:de\s*)?\$?\s*(\d{1,3}(?:[,\s]\d{3})*(?:\.\d{2})?)"
        monthly_matches = re.findall(monthly_pattern, response.lower())
        
        for match in monthly_matches:
            try:
                mentioned = float(match.replace(",", "").replace(" ", ""))
                # Allow small tolerance for rounding
                if abs(mentioned - expected_monthly) > 10:
                    issues.append(
                        f"Monthly payment ${mentioned:,.2f} mentioned but calculated value is ${expected_monthly:,.2f}"
                    )
            except ValueError:
                continue
        
        return issues

