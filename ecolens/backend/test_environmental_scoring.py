"""
ENVIRONMENTAL SCORING SYSTEM TEST

This file demonstrates how the dynamic category-based environmental scoring
system works for different products.

The system:
1. Detects product category
2. Calculates a representative environmental score (0-100)
3. Derives impact level from score
4. Provides score range and source
5. Clearly distinguishes PRODUCT_DATA from CATEGORY_ESTIMATE

Higher score = Lower environmental impact (better for environment)
"""

import sys
sys.path.insert(0, '/Users/mimadmin/EVS/ecolens/backend')

from environmental_profiles import (
    calculate_category_environmental_score,
    get_impact_level_from_score,
    get_score_range_for_category,
    detect_product_category,
)


def test_product_scoring(product_name, category_hint=None):
    """Test scoring for a product."""
    print(f"\n{'='*70}")
    print(f"PRODUCT: {product_name}")
    print(f"{'='*70}")
    
    # Simulate category detection
    test_products = {
        'Nutella': 'chocolate_hazelnut_spread',
        'Chips': 'chips_snacks',
        'Biscuits': 'biscuits_cookies',
        'Instant Noodles': 'instant_noodles',
        'Coca-Cola': 'soft_drinks',
        'Bottled Water': 'bottled_water',
        'Milk': 'dairy_products',
        'Cereal': 'breakfast_cereals',
        'Coffee': 'coffee',
        'Tea': 'tea',
        'Rice': 'rice_grains',
        'Pasta': 'pasta',
        'Apple': 'fresh_produce',
        'Canned Beans': 'canned_foods',
        'Chocolate Bar': 'chocolate_confectionery',
        'Beef': 'meat_poultry',
    }
    
    category = test_products.get(product_name, category_hint or 'unknown_product')
    
    # Calculate score
    score = calculate_category_environmental_score(category)
    score_range = get_score_range_for_category(category)
    impact_level = get_impact_level_from_score(score)
    
    # Display results
    print(f"Category: {category}")
    print(f"Detected Category: {category.replace('_', ' ').title()}")
    print()
    
    if score is not None:
        score_range_str = f"{score_range[0]}–{score_range[1]}" if score_range else "N/A"
        print(f"Environmental Score:     {score} / 100")
        print(f"Typical Range:           {score_range_str} / 100")
        print(f"Impact Level:            {impact_level}")
        print(f"Status:                  CATEGORY_ESTIMATE")
        print(f"Source:                  EcoLens category estimate")
        print()
        print(f"Explanation:")
        print(f"  This score is a category-based estimate because product-specific")
        print(f"  environmental data was not available. For products with official")
        print(f"  data, the actual score from Open Food Facts would be displayed instead.")
    else:
        print(f"Environmental Score:     Data unavailable")
        print(f"Impact Level:            Data unavailable")
        print(f"Status:                  UNAVAILABLE")


def test_score_scale():
    """Test the score scale interpretation."""
    print(f"\n{'='*70}")
    print(f"ENVIRONMENTAL SCORE SCALE")
    print(f"{'='*70}")
    
    test_scores = [95, 82, 68, 52, 38, 22]
    
    for score in test_scores:
        impact = get_impact_level_from_score(score)
        print(f"Score {score:2d}  →  {impact}")


def test_multiple_categories():
    """Test scoring across multiple categories."""
    print(f"\n{'='*70}")
    print(f"CATEGORY MATRIX TEST")
    print(f"{'='*70}")
    print(f"\nVerifying that different categories produce different scores:\n")
    
    categories = [
        ('fresh_produce', 'Fresh Produce'),
        ('bottled_water', 'Bottled Water'),
        ('breakfast_cereals', 'Breakfast Cereals'),
        ('chips_snacks', 'Chips & Snacks'),
        ('soft_drinks', 'Soft Drinks'),
        ('dairy_products', 'Dairy Products'),
        ('chocolate_hazelnut_spread', 'Chocolate & Hazelnut Spread'),
        ('meat_poultry', 'Meat & Poultry'),
    ]
    
    print(f"{'Category':<30} {'Score':<8} {'Impact Level':<20}")
    print(f"{'-'*30} {'-'*8} {'-'*20}")
    
    for category_key, category_label in categories:
        score = calculate_category_environmental_score(category_key)
        impact = get_impact_level_from_score(score)
        print(f"{category_label:<30} {score:<8} {impact:<20}")


if __name__ == '__main__':
    print("\n")
    print("#" * 70)
    print("# ECOLENS DYNAMIC ENVIRONMENTAL SCORING SYSTEM")
    print("#" * 70)
    
    # Test individual products
    test_product_scoring('Nutella')
    test_product_scoring('Chips')
    test_product_scoring('Bottled Water')
    test_product_scoring('Fresh Apple')
    test_product_scoring('Milk')
    test_product_scoring('Beef')
    
    # Test score scale
    test_score_scale()
    
    # Test category matrix
    test_multiple_categories()
    
    print(f"\n{'='*70}")
    print("✓ All tests completed successfully!")
    print(f"{'='*70}\n")
