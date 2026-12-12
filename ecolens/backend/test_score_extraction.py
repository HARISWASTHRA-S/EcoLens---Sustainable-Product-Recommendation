#!/usr/bin/env python3
"""
Minimal test of the score extraction logic without module dependencies.
"""

def _extract_numeric_environmental_score(environmental_data, record):
    """
    Extract a valid numeric environmental score (0-100) from environmental data.
    
    IMPORTANT: Only return numeric scores. NEVER return grades (A, B, C, D, E).
    Grades must NEVER be used as the numeric environmental score.
    
    Checks in order:
    1. environmental_score_score
    2. environmental_score_value
    3. ecoscore_score
    4. ecoscore_value
    5. eco_rating (from record)
    6. environmental_score (from record)
    
    Returns None if no valid numeric score is found.
    """
    candidates = [
        environmental_data.get("eco_score_score"),
        environmental_data.get("environmental_score_score"),
        environmental_data.get("environmental_score_value"),
        environmental_data.get("ecoscore_score"),
        environmental_data.get("ecoscore_value"),
        record.get("eco_rating"),
        record.get("environmental_score"),
    ]
    
    for candidate in candidates:
        if candidate is None or candidate == "":
            continue
        
        # Skip grades (single letters A-E or similar)
        if isinstance(candidate, str):
            if len(candidate.strip()) == 1 and candidate.upper() in "ABCDE":
                continue
            if candidate.lower() in {"unknown", "null", "none", "n/a", "na"}:
                continue
        
        # Try to convert to int/float
        try:
            score = float(candidate)
            score_int = int(score)
            # Valid if in range 0-100
            if 0 <= score_int <= 100:
                return score_int
        except (ValueError, TypeError):
            continue
    
    return None


# Test 1: Grade should NOT be extracted as numeric score
print("✓ Test 1: Grade extraction")
env_data_with_grade = {
    "eco_score_grade": "C",
    "environmental_score_grade": "C",
}
score = _extract_numeric_environmental_score(env_data_with_grade, {})
assert score is None, "FAIL: Grade was incorrectly extracted as numeric score"
print(f"  Input: environmental_score_grade='C' → Result: {score} (correctly rejected)\n")

# Test 2: Numeric score should be extracted
print("✓ Test 2: Numeric score extraction")
env_data_with_score = {
    "eco_score_score": 72,
}
score = _extract_numeric_environmental_score(env_data_with_score, {})
assert score == 72, "FAIL: Numeric score was not extracted"
print(f"  Input: eco_score_score=72 → Result: {score}\n")

# Test 3: String numeric score should be extracted
print("✓ Test 3: String numeric score extraction")
env_data_with_string_score = {
    "ecoscore_score": "85",
}
score = _extract_numeric_environmental_score(env_data_with_string_score, {})
assert score == 85, "FAIL: String numeric score was not extracted"
print(f"  Input: ecoscore_score='85' → Result: {score}\n")

# Test 4: Priority order - numeric score takes priority over grade
print("✓ Test 4: Priority (numeric score > grade)")
env_data_mixed = {
    "eco_score_score": 62,  # Numeric comes first
    "eco_score_grade": "B",  # Grade comes later
}
score = _extract_numeric_environmental_score(env_data_mixed, {})
assert score == 62, "FAIL: Numeric score was not prioritized"
print(f"  Input: eco_score_score=62, eco_score_grade='B' → Result: {score}\n")

# Test 5: Only grade present - should return None
print("✓ Test 5: Only grade present")
env_data_grade_only = {
    "eco_score_grade": "C",
}
score = _extract_numeric_environmental_score(env_data_grade_only, {})
assert score is None, "FAIL: Grade should not be treated as numeric"
print(f"  Input: eco_score_grade='C' → Result: {score} (correctly returns None)\n")

# Test 6: Invalid values should be skipped
print("✓ Test 6: Invalid values filtered out")
env_data_invalid = {
    "eco_score_score": "unknown",
    "ecoscore_score": 55,  # This should be found
}
score = _extract_numeric_environmental_score(env_data_invalid, {})
assert score == 55, "FAIL: Should skip 'unknown' and find 55"
print(f"  Input: eco_score_score='unknown', ecoscore_score=55 → Result: {score}\n")

# Test 7: Out of range values should be rejected
print("✓ Test 7: Out of range values rejected")
env_data_outofrange = {
    "eco_score_score": 150,  # > 100
}
score = _extract_numeric_environmental_score(env_data_outofrange, {})
assert score is None, "FAIL: Out of range score should be rejected"
print(f"  Input: eco_score_score=150 (> 100) → Result: {score} (correctly rejected)\n")

print("=" * 70)
print("ALL TESTS PASSED! ✓")
print("The fix correctly:")
print("  1. Rejects grades (A/B/C/D/E) as numeric scores")
print("  2. Extracts valid numeric scores (0-100)")
print("  3. Prioritizes numeric scores over grades")
print("  4. Returns None when no valid numeric score exists")
print("=" * 70)
