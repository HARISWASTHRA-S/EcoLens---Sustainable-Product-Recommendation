#!/usr/bin/env python3
"""
Test the environmental score fix for the bug where grades (A/B/C/D/E) 
were being used as numeric scores.
"""

import sys
sys.path.insert(0, '/c/Users/mimadmin/EVS/ecolens/backend')

from services.product_service import _extract_numeric_environmental_score, _attach_category_environmental_fallback

# Test 1: Grade should NOT be extracted as numeric score
print("=== Test 1: Grade extraction ===")
env_data_with_grade = {
    "eco_score_grade": "C",
    "environmental_score_grade": "C",
}
score = _extract_numeric_environmental_score(env_data_with_grade, {})
print(f"Input: environmental_score_grade='C'")
print(f"Result: {score}")
print(f"Expected: None (grade should NOT be used as numeric score)")
assert score is None, "FAIL: Grade was incorrectly extracted as numeric score"
print("✓ PASS: Grade correctly rejected\n")

# Test 2: Numeric score should be extracted
print("=== Test 2: Numeric score extraction ===")
env_data_with_score = {
    "eco_score_score": 72,
}
score = _extract_numeric_environmental_score(env_data_with_score, {})
print(f"Input: eco_score_score=72")
print(f"Result: {score}")
print(f"Expected: 72")
assert score == 72, "FAIL: Numeric score was not extracted"
print("✓ PASS: Numeric score correctly extracted\n")

# Test 3: String numeric score should be extracted
print("=== Test 3: String numeric score extraction ===")
env_data_with_string_score = {
    "ecoscore_score": "85",
}
score = _extract_numeric_environmental_score(env_data_with_string_score, {})
print(f"Input: ecoscore_score='85'")
print(f"Result: {score}")
print(f"Expected: 85")
assert score == 85, "FAIL: String numeric score was not extracted"
print("✓ PASS: String numeric score correctly extracted\n")

# Test 4: Full product with Fresh Produce category but only grade in OFF data
print("=== Test 4: Fresh Produce with only grade (should use category estimate) ===")
fresh_produce_product = {
    "barcode": "123456789",
    "product_name": "Fresh Apples",
    "category": "fresh_produce",
    "category_key": "fresh_produce",
    "environmental_data": {
        "eco_score_grade": "C",  # Only grade, no numeric score
    }
}
result = _attach_category_environmental_fallback(fresh_produce_product)
env = result.get("environmental", {})
print(f"Product: Fresh Apples (Fresh Produce)")
print(f"OFF data: only environmental_score_grade='C', no numeric score")
print(f"Result score: {env.get('score')}")
print(f"Result impact_level: {env.get('impact_level')}")
print(f"Result data_status: {env.get('data_status')}")
print(f"Expected: score=88, impact_level='Very Low Impact', data_status='CATEGORY_ESTIMATE'")
assert env.get('score') == 88, f"FAIL: Expected score=88, got {env.get('score')}"
assert "Low" in env.get('impact_level', ''), f"FAIL: Impact level should contain 'Low', got {env.get('impact_level')}"
assert env.get('data_status') == 'CATEGORY_ESTIMATE', f"FAIL: Expected CATEGORY_ESTIMATE, got {env.get('data_status')}"
print("✓ PASS: Category estimate correctly used when only grade present\n")

# Test 5: Product with valid numeric score
print("=== Test 5: Product with valid numeric score ===")
product_with_score = {
    "barcode": "987654321",
    "product_name": "Chips",
    "category": "chips_snacks",
    "category_key": "chips_snacks",
    "environmental_data": {
        "eco_score_score": 62,  # Valid numeric score
        "eco_score_grade": "B",  # Grade exists too, but score takes priority
    }
}
result = _attach_category_environmental_fallback(product_with_score)
env = result.get("environmental", {})
print(f"Product: Chips")
print(f"OFF data: eco_score_score=62, eco_score_grade='B'")
print(f"Result score: {env.get('score')}")
print(f"Result impact_level: {env.get('impact_level')}")
print(f"Result data_status: {env.get('data_status')}")
print(f"Result environmental_grade: {env.get('environmental_grade')}")
print(f"Expected: score=62, impact_level contains 'Moderate', data_status='PRODUCT_DATA', environmental_grade='B'")
assert env.get('score') == 62, f"FAIL: Expected score=62, got {env.get('score')}"
assert "Moderate" in env.get('impact_level', ''), f"FAIL: Impact level should contain 'Moderate', got {env.get('impact_level')}"
assert env.get('data_status') == 'PRODUCT_DATA', f"FAIL: Expected PRODUCT_DATA, got {env.get('data_status')}"
assert env.get('environmental_grade') == 'B', f"FAIL: Grade should be stored separately, got {env.get('environmental_grade')}"
print("✓ PASS: Numeric score correctly used, grade stored separately\n")

print("=" * 60)
print("ALL TESTS PASSED!")
print("=" * 60)
