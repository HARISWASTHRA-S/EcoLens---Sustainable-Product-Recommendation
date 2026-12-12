#!/usr/bin/env python3
"""
Test the complete API response structure that would be returned to the frontend.
"""

import json
from environmental_profiles import (
    detect_product_category,
    calculate_category_environmental_score,
    get_impact_level_from_score,
    get_score_range_for_category,
)

# Simulate a product from Open Food Facts without environmental data
off_product = {
    "barcode": "3017620422003",
    "product_name": "Nutella",
    "brand": "Ferrero",
    "brands": "Ferrero",
    "categories": "spreads",
    "categories_tags": ["en:spreads"],
    "product_image": "https://example.com/nutella.jpg",
    "data_source": "open_food_facts",
    # No eco_rating, environmental_score, or detailed environmental data
}

# Simulate what _attach_category_environmental_fallback() returns
def simulate_attach_environmental(product):
    """Simulate the backend's environmental attachment logic"""
    category_key = detect_product_category(product)
    
    # Check for actual data (Nutella doesn't have OFF environmental data)
    has_actual = False
    
    if has_actual:
        return {
            "score": "A",  # Example grade
            "impact_level": "Low",
            "data_status": "PRODUCT_DATA",
        }
    
    # Calculate category-based estimate
    estimated_score = calculate_category_environmental_score(category_key)
    score_range = get_score_range_for_category(category_key)
    score_range_str = f"{score_range[0]}–{score_range[1]}" if score_range else None
    impact_level = get_impact_level_from_score(estimated_score)
    
    return {
        "score": estimated_score or "Estimated",
        "impact_level": impact_level,
        "carbon_info": "Approx. 1.5–2.5 kg CO₂e/kg",
        "recycling": "Depends on packaging material and local facilities",
        "packaging": "Typical glass jar",
        "packaging_material": "Glass with lid/components",
        "environmental_factors": ["Hazelnut cultivation", "Cocoa production", "Packaging", "Transportation"],
        "data_status": "CATEGORY_ESTIMATE",
        "greener_alternative": "Choose products with less packaging or bulk options",
        "alternative_reason": "Reducing packaging can help reduce environmental impact",
        "explanation": "Estimated category profile based on hazelnut spread category",
        "estimated_score": estimated_score,
        "score_range": score_range_str,
    }

# Build the response as the backend would
environmental = simulate_attach_environmental(off_product)
product_with_env = {**off_product, "environmental": environmental}

# This is what the Flask endpoint returns
api_response = {
    "found": True,
    "source": "open_food_facts",
    "product": product_with_env
}

print("=== Backend API Response (as sent to frontend) ===\n")
print(json.dumps(api_response, indent=2, default=str))

print("\n=== Frontend will access these fields ===\n")
print(f"environmental.score: {api_response['product']['environmental']['score']}")
print(f"environmental.impact_level: {api_response['product']['environmental']['impact_level']}")
print(f"environmental.estimated_score: {api_response['product']['environmental']['estimated_score']}")
print(f"environmental.score_range: {api_response['product']['environmental']['score_range']}")
print(f"environmental.data_status: {api_response['product']['environmental']['data_status']}")
print(f"environmental.carbon_info: {api_response['product']['environmental']['carbon_info']}")
print(f"environmental.packaging: {api_response['product']['environmental']['packaging']}")
print(f"environmental.packaging_material: {api_response['product']['environmental']['packaging_material']}")
print(f"environmental.recycling: {api_response['product']['environmental']['recycling']}")

print("\n=== ProductDetails.jsx will display ===\n")
env = api_response['product']['environmental']
if env['data_status'] == 'CATEGORY_ESTIMATE':
    print(f"✓ Environmental Score: {env.get('estimated_score', 'Estimated')}")
    print(f"✓ Score Range: {env.get('score_range', 'N/A')}")
    print(f"✓ Impact Level: {env.get('impact_level', 'Data unavailable')}")
    print(f"✓ Carbon Info: {env.get('carbon_info', 'Category estimate')}")
    print(f"✓ Packaging: {env.get('packaging', 'Data unavailable')}")
    print(f"✓ Status: {env['data_status']}")
