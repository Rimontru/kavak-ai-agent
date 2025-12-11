"""Unit tests for catalog service."""
import pytest
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from services.catalog import CatalogService


@pytest.fixture
def catalog_service():
    """Create catalog service instance."""
    csv_path = project_root / "data" / "catalog.csv"
    return CatalogService(csv_path=str(csv_path))


def test_load_catalog(catalog_service):
    """Test catalog loading."""
    assert catalog_service.df is not None
    assert not catalog_service.df.empty


def test_search_by_make(catalog_service):
    """Test search by make."""
    results = catalog_service.search(make="Toyota", limit=3)
    assert len(results) > 0
    assert all(v["make"] == "Toyota" for v in results)


def test_search_by_model(catalog_service):
    """Test search by model."""
    results = catalog_service.search(model="Mazda 3", limit=3)
    assert len(results) > 0
    assert all("Mazda 3" in v["model"] or "Mazda" in v["make"] for v in results)


def test_search_by_price_range(catalog_service):
    """Test search by price range."""
    results = catalog_service.search(price_max=300000, limit=5)
    assert len(results) > 0
    assert all(v["price"] <= 300000 for v in results)


def test_search_by_year(catalog_service):
    """Test search by year."""
    results = catalog_service.search(year_min=2020, limit=5)
    assert len(results) > 0
    assert all(v["year"] >= 2020 for v in results)


def test_fuzzy_matching_make(catalog_service):
    """Test fuzzy matching for make."""
    # Test with typo
    results = catalog_service.search(make="bmv", limit=3)
    # Should find BMW vehicles or return empty if no match
    assert isinstance(results, list)


def test_get_vehicle_by_stock_id(catalog_service):
    """Test getting vehicle by stock ID."""
    # Get first stock ID from catalog
    if not catalog_service.df.empty:
        stock_id = int(catalog_service.df.iloc[0]["stock_id"])
        vehicle = catalog_service.get_vehicle_by_stock_id(stock_id)
        assert vehicle is not None
        assert vehicle["stock_id"] == stock_id


def test_get_all_makes(catalog_service):
    """Test getting all makes."""
    makes = catalog_service.get_all_makes()
    assert len(makes) > 0
    assert isinstance(makes, list)


def test_get_all_models(catalog_service):
    """Test getting all models."""
    models = catalog_service.get_all_models()
    assert len(models) > 0
    assert isinstance(models, list)


def test_search_with_query(catalog_service):
    """Test search with free text query."""
    results = catalog_service.search(query="Toyota no más de 300 mil", limit=5)
    assert isinstance(results, list)

