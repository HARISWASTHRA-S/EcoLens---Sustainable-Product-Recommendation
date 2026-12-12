#!/usr/bin/env python3
"""
Test script to verify the environmental score calculation flow.
This simulates what happens when a barcode is looked up.
"""

# Mock the necessary components
class MockProduct:
    def __init__(self, name, category_key):
        self.barcode = "3017620422003"
        self.product_name = name
        self.category_key = category_key
        self.environmental_data = {}

# Import key functions
from environmental_profiles import (
    detect_product_category,
    calculate_category_environmental_score,
    get_impact_level_from_score,
    get_score_range_for_category,
)

# Test 1: Category detection for Nutella
print("\n=== Test 1: Category Detection ===")
nutella_record = {
    "barcode": "3017620422003",
    "product_name": "Nutella",
    "brands": "Ferrero",
    "categories": "spreads",
}
category = detect_product_category(nutella_record)
print(f"Detected category for Nutella: {category}")

# Test 2: Score calculation for chocolate_hazelnut_spread
print("\n=== Test 2: Score Calculation ===")
score = calculate_category_environmental_score(category)
print(f"Calculated score for {category}: {score}")

# Test 3: Impact level from score
print("\n=== Test 3: Impact Level ===")
impact = get_impact_level_from_score(score)
print(f"Impact level for score {score}: {impact}")

# Test 4: Score range
print("\n=== Test 4: Score Range ===")
score_range = get_score_range_for_category(category)
print(f"Score range for {category}: {score_range}")
if score_range:
    score_range_str = f"{score_range[0]}–{score_range[1]}"
    print(f"Score range formatted: {score_range_str}")

# Test 5: Simulate the environmental object that would be returned
print("\n=== Test 5: Environmental Object ===")
environmental = {
    "score": score or "Estimated",
    "impact_level": impact,
    "data_status": "CATEGORY_ESTIMATE",
    "estimated_score": score,
    "score_range": score_range_str if score_range else None,
    "carbon_info": "Approx. 1.5–2.5 kg CO₂e/kg",
    "packaging": "Typical glass jar",
    "packaging_material": "Glass with lid/components",
    "recycling": "Depends on packaging material and local facilities",
    "environmental_factors": ["Hazelnut cultivation", "Cocoa production", "Packaging", "Transportation"],
}

print(f"Environmental object structure:")
import json
print(json.dumps(environmental, indent=2))

print("\n=== Summary ===")
print(f"✓ Category detected: {category}")
print(f"✓ Score calculated: {score}")
print(f"✓ Impact level: {impact}")
print(f"✓ Frontend will receive: score={environmental['estimated_score']}, impactLevel={environmental['impact_level']}, scoreRange={environmental['score_range']}")
