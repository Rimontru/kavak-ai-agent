"""Catalog service for vehicle search."""
import pandas as pd
import os
from typing import Dict, List, Optional, Tuple
from utils.logger import logger
from utils.fuzzy import find_best_match, match_brand, match_model
from utils.text import normalize_brand, normalize_model, extract_price_range, extract_year_range, extract_km_range


class CatalogService:
    """Service for searching and filtering vehicles in the catalog."""
    
    def __init__(self, csv_path: Optional[str] = None):
        """
        Initialize catalog service.
        
        Args:
            csv_path: Path to catalog CSV file. Defaults to data/catalog.csv
        """
        if csv_path is None:
            # Default path relative to project root
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            csv_path = os.path.join(base_dir, "data", "catalog.csv")
        
        self.csv_path = csv_path
        self.df: Optional[pd.DataFrame] = None
        self._load_catalog()
    
    def _load_catalog(self):
        """Load catalog from CSV file."""
        try:
            self.df = pd.read_csv(self.csv_path)
            logger.info(f"Loaded catalog with {len(self.df)} vehicles from {self.csv_path}")
        except FileNotFoundError:
            logger.error(f"Catalog file not found: {self.csv_path}")
            self.df = pd.DataFrame()
        except Exception as e:
            logger.error(f"Error loading catalog: {e}")
            self.df = pd.DataFrame()
    
    def search(
        self,
        query: Optional[str] = None,
        make: Optional[str] = None,
        model: Optional[str] = None,
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        year_min: Optional[int] = None,
        year_max: Optional[int] = None,
        km_max: Optional[float] = None,
        limit: int = 5
    ) -> List[Dict]:
        """
        Search vehicles in catalog with various filters.
        
        Args:
            query: Free text query (will extract filters from it)
            make: Brand name
            model: Model name
            price_min: Minimum price
            price_max: Maximum price
            year_min: Minimum year
            year_max: Maximum year
            km_max: Maximum kilometers
            limit: Maximum number of results
            
        Returns:
            List of vehicle dictionaries
        """
        if self.df is None or self.df.empty:
            logger.warning("Catalog is empty")
            return []
        
        df = self.df.copy()
        
        # Extract filters from query if provided
        if query:
            # Extract price range
            price_range = extract_price_range(query)
            if price_range:
                if price_range[0] is not None and price_min is None:
                    price_min = price_range[0]
                if price_range[1] is not None and price_max is None:
                    price_max = price_range[1]
            
            # Extract year range
            year_range = extract_year_range(query)
            if year_range:
                if year_range[0] is not None and year_min is None:
                    year_min = year_range[0]
                if year_range[1] is not None and year_max is None:
                    year_max = year_range[1]
            
            # Extract km range
            km_range = extract_km_range(query)
            if km_range:
                if km_range[1] is not None and km_max is None:
                    km_max = km_range[1]
        
        # Apply filters
        if price_min is not None:
            df = df[df['price'] >= price_min]
        
        if price_max is not None:
            df = df[df['price'] <= price_max]
        
        if year_min is not None:
            df = df[df['year'] >= year_min]
        
        if year_max is not None:
            df = df[df['year'] <= year_max]
        
        if km_max is not None:
            df = df[df['km'] <= km_max]
        
        # Filter by make (with fuzzy matching)
        if make:
            normalized_make = normalize_brand(make)
            # Try exact match first
            make_matches = df[df['make'].str.lower() == normalized_make.lower()]
            if make_matches.empty:
                # Try fuzzy match
                unique_makes = df['make'].unique().tolist()
                match_result = match_brand(normalized_make, unique_makes)
                if match_result:
                    matched_make = match_result[0]
                    df = df[df['make'] == matched_make]
                else:
                    logger.warning(f"Make '{make}' not found in catalog")
                    return []
            else:
                df = make_matches
        
        # Filter by model (with fuzzy matching)
        if model:
            normalized_model = normalize_model(model)
            # Try exact match first
            model_matches = df[df['model'].str.lower() == normalized_model.lower()]
            if model_matches.empty:
                # Try fuzzy match
                unique_models = df['model'].unique().tolist()
                match_result = match_model(normalized_model, unique_models)
                if match_result:
                    matched_model = match_result[0]
                    df = df[df['model'] == matched_model]
                else:
                    logger.warning(f"Model '{model}' not found in catalog")
                    return []
            else:
                df = model_matches
        
        # Rank by relevance (prefer newer, lower km, closer to price_max if provided)
        if not df.empty:
            # Calculate a simple relevance score
            df['relevance_score'] = 0.0
            
            # Prefer newer years
            if 'year' in df.columns:
                max_year = df['year'].max()
                df['relevance_score'] += (df['year'] / max_year) * 0.3
            
            # Prefer lower km
            if 'km' in df.columns:
                max_km = df['km'].max()
                if max_km > 0:
                    df['relevance_score'] += (1 - df['km'] / max_km) * 0.3
            
            # Prefer prices closer to max if provided
            if price_max:
                df['relevance_score'] += (1 - abs(df['price'] - price_max) / price_max) * 0.4
            else:
                # Just normalize price
                max_price = df['price'].max()
                if max_price > 0:
                    df['relevance_score'] += (1 - df['price'] / max_price) * 0.4
            
            # Sort by relevance
            df = df.sort_values('relevance_score', ascending=False)
        
        # Limit results
        df = df.head(limit)
        
        # Convert to list of dictionaries
        results = []
        for _, row in df.iterrows():
            vehicle = {
                'stock_id': int(row['stock_id']) if pd.notna(row['stock_id']) else None,
                'make': str(row['make']) if pd.notna(row['make']) else '',
                'model': str(row['model']) if pd.notna(row['model']) else '',
                'year': int(row['year']) if pd.notna(row['year']) else None,
                'version': str(row['version']) if pd.notna(row['version']) else '',
                'price': float(row['price']) if pd.notna(row['price']) else 0.0,
                'km': float(row['km']) if pd.notna(row['km']) else 0.0,
                'bluetooth': str(row['bluetooth']) if pd.notna(row['bluetooth']) else '',
                'car_play': str(row['car_play']) if pd.notna(row['car_play']) else '',
                'largo': float(row['largo']) if pd.notna(row['largo']) else None,
                'ancho': float(row['ancho']) if pd.notna(row['ancho']) else None,
                'altura': float(row['altura']) if pd.notna(row['altura']) else None,
            }
            results.append(vehicle)
        
        return results
    
    def get_vehicle_by_stock_id(self, stock_id: int) -> Optional[Dict]:
        """
        Get a specific vehicle by stock ID.
        
        Args:
            stock_id: Stock ID
            
        Returns:
            Vehicle dictionary or None
        """
        if self.df is None or self.df.empty:
            return None
        
        matches = self.df[self.df['stock_id'] == stock_id]
        if matches.empty:
            return None
        
        row = matches.iloc[0]
        return {
            'stock_id': int(row['stock_id']),
            'make': str(row['make']),
            'model': str(row['model']),
            'year': int(row['year']),
            'version': str(row['version']),
            'price': float(row['price']),
            'km': float(row['km']),
            'bluetooth': str(row['bluetooth']),
            'car_play': str(row['car_play']),
            'largo': float(row['largo']) if pd.notna(row['largo']) else None,
            'ancho': float(row['ancho']) if pd.notna(row['ancho']) else None,
            'altura': float(row['altura']) if pd.notna(row['altura']) else None,
        }
    
    def get_all_makes(self) -> List[str]:
        """Get list of all unique makes in catalog."""
        if self.df is None or self.df.empty:
            return []
        return sorted(self.df['make'].unique().tolist())
    
    def get_all_models(self, make: Optional[str] = None) -> List[str]:
        """
        Get list of unique models, optionally filtered by make.
        
        Args:
            make: Optional make filter
            
        Returns:
            List of model names
        """
        if self.df is None or self.df.empty:
            return []
        
        df = self.df
        if make:
            normalized_make = normalize_brand(make)
            df = df[df['make'].str.lower() == normalized_make.lower()]
        
        return sorted(df['model'].unique().tolist())


# Global instance
_catalog_service: Optional[CatalogService] = None


def get_catalog_service() -> CatalogService:
    """Get or create global catalog service instance."""
    global _catalog_service
    if _catalog_service is None:
        _catalog_service = CatalogService()
    return _catalog_service

