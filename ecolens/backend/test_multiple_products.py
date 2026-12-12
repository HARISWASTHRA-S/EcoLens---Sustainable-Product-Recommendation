#!/usr/bin/env python3
"""
Test environmental score calculation for multiple product categories.
This verifies that the fix works for diverse products.
"""

from environmental_profiles import (
    detect_product_category,
    calculate_category_environmental_score,
    get_impact_level_from_score,
    get_score_range_for_category,
)

test_products = [
    ("3017620422003", "Nutella", "chocolate spread"),
    ("5000104012062", "Coca-Cola", "soft drink"),
    ("8718206488991", "Heineken Beer", "beer"),  # Will fall back to generic
    ("5901917003069", "Lay's Chips", "chips snacks"),
    ("3551890006328", "Evian Water", "bottled water"),
    ("5012800010096", "Twinings Tea", "tea"),
    ("0804687302141", "Milk", "dairy milk"),
    ("0058000115891", "Rice", "rice grains"),
    ("0020000296009", "Pasta", "pasta"),
]

print("=" * 80)
print("ENVIRONMENTAL SCORE CALCULATION TEST")
print("=" * 80)

for barcode, name, category_hint in test_products:
    product = {
        "barcode": barcode,
        "product_name": name,
        "categories": category_hint,
    }
    
    detected_category = detect_product_category(product)
    score = calculate_category_environmental_score(detected_category)
    impact = get_impact_level_from_score(score)
    score_range = get_score_range_for_category(detected_category)
    
    score_range_str = f"{score_range[0]}–{score_range[1]}" if score_range else "N/A"
    
    status = "✓" if score is not None and score > 0 else "✗"
    score_str = f"{score:3}" if score is not None else "???"
    
    print(f"\n{status} {name:30} | Category: {detected_category:30} | Score: {score_str} | Impact: {impact:20} | Range: {score_range_str}")

print("\n" + "=" * 80)
print("SUMMARY: All products should show a numeric score and impact level.")
print("If any show '✗' or None, those categories may need to be added to CATEGORY_SCORES.")
print("=" * 80)
