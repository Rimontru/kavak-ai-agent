"""Fuzzy matching utilities using RapidFuzz."""
from typing import List, Optional, Tuple
from rapidfuzz import fuzz, process


def find_best_match(
    query: str,
    choices: List[str],
    threshold: int = 70,
    scorer=fuzz.partial_ratio
) -> Optional[Tuple[str, int]]:
    """
    Find the best match for a query in a list of choices.
    
    Args:
        query: Query string to match
        choices: List of choices to search in
        threshold: Minimum similarity score (0-100)
        scorer: Scoring function from rapidfuzz
        
    Returns:
        Tuple of (matched_string, score) or None if below threshold
    """
    if not query or not choices:
        return None
    
    result = process.extractOne(
        query,
        choices,
        scorer=scorer,
        score_cutoff=threshold
    )
    
    if result:
        return (result[0], result[1])
    
    return None


def find_multiple_matches(
    query: str,
    choices: List[str],
    limit: int = 3,
    threshold: int = 60,
    scorer=fuzz.partial_ratio
) -> List[Tuple[str, int]]:
    """
    Find multiple matches for a query.
    
    Args:
        query: Query string to match
        choices: List of choices to search in
        limit: Maximum number of results
        threshold: Minimum similarity score (0-100)
        scorer: Scoring function from rapidfuzz
        
    Returns:
        List of tuples (matched_string, score)
    """
    if not query or not choices:
        return []
    
    results = process.extract(
        query,
        choices,
        scorer=scorer,
        limit=limit,
        score_cutoff=threshold
    )
    
    return [(result[0], result[2]) for result in results]


def suggest_corrections(
    query: str,
    choices: List[str],
    threshold: int = 70
) -> Optional[List[str]]:
    """
    Suggest corrections if match is below threshold.
    
    Args:
        query: Query string
        choices: List of valid choices
        threshold: Minimum similarity score
        
    Returns:
        List of suggested corrections or None
    """
    matches = find_multiple_matches(query, choices, limit=3, threshold=60)
    
    if not matches:
        return None
    
    # Filter by threshold
    suggestions = [match[0] for match in matches if match[1] >= threshold]
    
    if suggestions:
        return suggestions
    
    # Return top matches even if below threshold
    return [match[0] for match in matches[:3]]


def match_brand(query: str, valid_brands: List[str]) -> Optional[Tuple[str, int]]:
    """
    Match a brand name with fuzzy matching.
    
    Args:
        query: Brand query
        valid_brands: List of valid brand names
        
    Returns:
        Tuple of (matched_brand, score) or None
    """
    return find_best_match(query, valid_brands, threshold=70)


def match_model(query: str, valid_models: List[str]) -> Optional[Tuple[str, int]]:
    """
    Match a model name with fuzzy matching.
    
    Args:
        query: Model query
        valid_models: List of valid model names
        
    Returns:
        Tuple of (matched_model, score) or None
    """
    return find_best_match(query, valid_models, threshold=70)

