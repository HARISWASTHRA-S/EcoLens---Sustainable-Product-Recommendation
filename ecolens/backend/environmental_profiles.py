"""Category-based environmental fallback profiles for EcoLens.

This module provides one reusable, dynamic system for:
- detecting the most relevant product category from actual product data
- retrieving an environmental profile for that category
- calculating estimated environmental scores from category profiles
- returning PRODUCT_DATA, CATEGORY_ESTIMATE, or UNAVAILABLE

It intentionally does not hardcode individual barcodes or product names.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, Iterable, List, Optional, Tuple

CATEGORY_LABELS: Dict[str, str] = {
    "fresh_produce": "Fresh Produce",
    "fruits_vegetables": "Fruits & Vegetables",
    "dairy_products": "Dairy Products",
    "meat_poultry": "Meat & Poultry",
    "seafood": "Seafood",
    "bakery_products": "Bakery Products",
    "biscuits_cookies": "Biscuits & Cookies",
    "chips_snacks": "Chips & Snacks",
    "chocolate_confectionery": "Chocolate & Confectionery",
    "chocolate_hazelnut_spread": "Chocolate & Hazelnut Spread",
    "breakfast_cereals": "Breakfast Cereals",
    "instant_noodles": "Instant Noodles",
    "rice_grains": "Rice & Grains",
    "pasta": "Pasta",
    "canned_foods": "Canned Foods",
    "frozen_foods": "Frozen Foods",
    "sauces_condiments": "Sauces & Condiments",
    "soft_drinks": "Soft Drinks",
    "bottled_water": "Bottled Water",
    "coffee": "Coffee",
    "tea": "Tea",
    "juice": "Juice",
    "plant_based_drinks": "Plant-Based Drinks",
    "household_cleaning_products": "Household Cleaning Products",
    "personal_care_products": "Personal Care Products",
    "other_food_products": "Other Food Products",
    "unknown_product": "Unknown / General Product",
}

CATEGORY_DETECTION_PATTERNS: Dict[str, List[str]] = {
    "chocolate_hazelnut_spread": [
        "hazelnut spread", "chocolate spread", "sweet spread", "hazelnut cream", "spread hazelnut",
        "spread", "chocolate spread", "pates a tartiner", "produits a tartiner", "pate a tartiner",
        "sweet spread", "hazelnut", "chocolate hazelnut",
    ],
    "chips_snacks": [
        "potato chips", "crisps", "chip", "chips", "crisps", "salty snacks", "snack", "snacks", "potato snack",
    ],
    "instant_noodles": [
        "instant noodle", "instant noodles", "ramen", "noodle", "noodles", "instant food", "instant ramen",
    ],
    "biscuits_cookies": [
        "biscuit", "biscuits", "cookie", "cookies", "sweet biscuit", "sweet biscuits",
    ],
    "soft_drinks": [
        "soft drink", "soft drinks", "soda", "sodas", "carbonated drink", "carbonated drinks", "cola", "energy drink",
    ],
    "bottled_water": [
        "bottled water", "mineral water", "spring water", "still water", "water", "water bottle",
    ],
    "dairy_products": [
        "milk", "yogurt", "yoghurt", "cheese", "butter", "cream", "dairy", "dairy product",
    ],
    "breakfast_cereals": [
        "cereal", "cereals", "breakfast cereal", "granola", "oat", "oats", "grain cereal",
    ],
    "coffee": ["coffee", "espresso", "latte", "instant coffee"],
    "tea": ["tea", "green tea", "herbal tea", "black tea"],
    "juice": ["juice", "fruit juice", "orange juice", "apple juice"],
    "plant_based_drinks": [
        "plant based drink", "plant-based drink", "soy drink", "almond drink", "oat drink", "vegan milk",
    ],
    "fresh_produce": [
        "fresh produce", "fruit", "fruits", "vegetable", "vegetables", "apple", "banana", "tomato", "lettuce",
    ],
    "canned_foods": ["canned", "tinned", "beans", "canned food", "canned vegetables", "canned beans", "soup"],
    "frozen_foods": ["frozen", "frozen food", "frozen vegetables", "ice cream"],
    "sauces_condiments": ["sauce", "sauces", "condiment", "ketchup", "soy sauce", "mayonnaise", "spread", "dressings"],
    "rice_grains": ["rice", "grain", "grains", "cereal grain", "basmati", "quinoa"],
    "pasta": ["pasta", "macaroni", "spaghetti", "fusilli", "noodle"],
    "meat_poultry": ["meat", "poultry", "chicken", "beef", "turkey", "sausage"],
    "seafood": ["seafood", "fish", "salmon", "tuna", "shrimp", "prawn"],
    "bakery_products": ["bread", "bakery", "bakeries", "roll", "bun", "muffin", "croissant"],
    "household_cleaning_products": ["cleaner", "cleaning", "detergent", "dish soap", "laundry", "surface cleaner"],
    "personal_care_products": ["soap", "toothpaste", "shampoo", "cosmetic", "skincare", "deodorant"],
    "other_food_products": ["food product", "packaged food", "food", "prepared food", "ready meal"],
}


def _normalize_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple, set)):
        return " ".join(part for part in (_normalize_text(item) for item in value) if part)
    if isinstance(value, dict):
        return " ".join(part for part in (_normalize_text(item) for item in value.values()) if part)

    text = str(value)
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = text.replace("&", " and ")
    text = re.sub(r"^[a-z]{2}:", "", text)
    text = text.replace("_", " ").replace("-", " ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _collect_candidate_text(product: Optional[Dict[str, Any]]) -> str:
    if not isinstance(product, dict):
        return ""
    values: List[str] = []
    for key in (
        "product_name",
        "generic_name",
        "categories",
        "categories_tags",
        "food_groups",
        "food_groups_tags",
        "brands",
        "ingredients_text",
        "description",
        "category",
        "name",
    ):
        value = product.get(key)
        if value is not None:
            values.append(_normalize_text(value))
    return " ".join(v for v in values if v)


def detect_product_category(product: Optional[Dict[str, Any]]) -> str:
    haystack = _collect_candidate_text(product)
    if not haystack:
        return "unknown_product"

    category_order = [
        "chocolate_hazelnut_spread",
        "chips_snacks",
        "instant_noodles",
        "biscuits_cookies",
        "soft_drinks",
        "bottled_water",
        "dairy_products",
        "breakfast_cereals",
        "coffee",
        "tea",
        "juice",
        "plant_based_drinks",
        "fresh_produce",
        "canned_foods",
        "frozen_foods",
        "sauces_condiments",
        "rice_grains",
        "pasta",
        "meat_poultry",
        "seafood",
        "bakery_products",
        "household_cleaning_products",
        "personal_care_products",
        "chocolate_confectionery",
        "other_food_products",
    ]

    for category in category_order:
        patterns = CATEGORY_DETECTION_PATTERNS.get(category, [])
        if any(pattern in haystack for pattern in patterns):
            return category

    if "chocolate" in haystack and "spread" in haystack:
        return "chocolate_hazelnut_spread"
    if "chocolate" in haystack or "cocoa" in haystack:
        return "chocolate_confectionery"
    if "milk chocolate" in haystack or "hershey" in haystack:
        return "chocolate_confectionery"
    if "water" in haystack and "soft" not in haystack and "drink" not in haystack:
        return "bottled_water"
    if "milk" in haystack and "chocolate" in haystack:
        return "chocolate_hazelnut_spread"
    if "food" in haystack and "drink" not in haystack:
        return "other_food_products"

    return "unknown_product"


def _category_profile(category: str) -> Optional[Dict[str, Any]]:
    profiles: Dict[str, Dict[str, Any]] = {
        "fresh_produce": {
            "key": "fresh_produce",
            "label": "Fresh Produce",
            "impact_level": "Low–Moderate",
            "carbon_estimate": "Approx. 0.3–1.0 kg CO₂e/kg",
            "packaging": "Usually minimal or lightweight packaging",
            "material": "Paper, cardboard or plastic where packaged",
            "recycling": "Depends on packaging material",
            "factors": [
                "Agricultural production",
                "Irrigation",
                "Fertilizer use",
                "Refrigeration",
                "Transportation",
            ],
            "greener_alternative": "Choose seasonal and locally available produce with minimal packaging",
            "alternative_reason": "Seasonal and locally available produce can reduce production and packaging impacts.",
        },
        "fruits_vegetables": {
            "key": "fruits_vegetables",
            "label": "Fruits & Vegetables",
            "impact_level": "Low–Moderate",
            "carbon_estimate": "Approx. 0.3–1.0 kg CO₂e/kg",
            "packaging": "Usually minimal or lightweight packaging",
            "material": "Paper, cardboard or plastic where packaged",
            "recycling": "Depends on packaging material",
            "factors": [
                "Growing conditions",
                "Irrigation",
                "Transportation",
                "Packaging",
            ],
            "greener_alternative": "Choose seasonal and local produce with minimal packaging",
            "alternative_reason": "Seasonal, local produce usually has lower transport and packaging impacts.",
        },
        "dairy_products": {
            "key": "dairy_products",
            "label": "Dairy Products",
            "impact_level": "Moderate–High",
            "carbon_estimate": "Approx. 1.5–3.0 kg CO₂e/kg",
            "packaging": "Plastic containers, cartons or bottles",
            "material": "Plastic / cardboard / multilayer packaging",
            "recycling": "Depends on packaging material and local facilities",
            "factors": [
                "Dairy farming",
                "Feed production",
                "Processing",
                "Refrigeration",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Consider lower-packaging or suitable plant-based alternatives where appropriate",
            "alternative_reason": "Lower-packaging formats and plant-based options can reduce emissions and packaging waste.",
        },
        "meat_poultry": {
            "key": "meat_poultry",
            "label": "Meat & Poultry",
            "impact_level": "High",
            "carbon_estimate": "Approx. 3–30+ kg CO₂e/kg depending on product type",
            "packaging": "Plastic trays, film or vacuum packaging",
            "material": "Plastic / multilayer packaging",
            "recycling": "Depends on packaging material",
            "factors": [
                "Animal production",
                "Feed production",
                "Land use",
                "Processing",
                "Refrigeration",
                "Transportation",
            ],
            "greener_alternative": "Consider plant-based or lower-impact protein options",
            "alternative_reason": "Lower-impact protein sources can significantly reduce lifecycle emissions.",
        },
        "seafood": {
            "key": "seafood",
            "label": "Seafood",
            "impact_level": "Moderate–High",
            "carbon_estimate": "Approx. 2–10 kg CO₂e/kg depending on species and methods",
            "packaging": "Plastic trays, film or chilled packaging",
            "material": "Plastic / multilayer packaging",
            "recycling": "Depends on packaging material and local facilities",
            "factors": [
                "Fishing or aquaculture",
                "Processing",
                "Cold chain",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose lower-impact seafood or plant-based protein options where possible",
            "alternative_reason": "Improved sourcing and lower-impact protein alternatives can reduce pressure on marine systems.",
        },
        "bakery_products": {
            "key": "bakery_products",
            "label": "Bakery Products",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 0.8–2.5 kg CO₂e/kg",
            "packaging": "Paper, plastic or bakery trays",
            "material": "Paper / cardboard / plastic",
            "recycling": "Depends on packaging structure",
            "factors": [
                "Flour production",
                "Baking",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose locally baked products with reduced packaging",
            "alternative_reason": "Local sourcing and reduced packaging can lower transport and waste impacts.",
        },
        "biscuits_cookies": {
            "key": "biscuits_cookies",
            "label": "Biscuits & Cookies",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
            "packaging": "Plastic film and cardboard",
            "material": "Plastic / cardboard",
            "recycling": "Cardboard is generally recyclable; plastic depends on local facilities",
            "factors": [
                "Agricultural ingredients",
                "Baking",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose products with recyclable or reduced packaging",
            "alternative_reason": "Reducing multilayer packaging can lower waste and material impacts.",
        },
        "chips_snacks": {
            "key": "chips_snacks",
            "label": "Chips & Snacks",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–3 kg CO₂e/kg",
            "packaging": "Flexible multilayer packaging",
            "material": "Plastic / multilayer film",
            "recycling": "Often limited and depends on local collection systems",
            "factors": [
                "Crop production",
                "Food processing",
                "Frying",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose larger packs, recyclable packaging or minimally packaged snacks",
            "alternative_reason": "Reducing single-use packaging and choosing larger formats can reduce waste.",
        },
        "chocolate_confectionery": {
            "key": "chocolate_confectionery",
            "label": "Chocolate & Confectionery",
            "impact_level": "Moderate–High",
            "carbon_estimate": "Approx. 2–5 kg CO₂e/kg",
            "packaging": "Plastic film, paper or cardboard packaging",
            "material": "Paper / cardboard / plastic",
            "recycling": "Depends on packaging material",
            "factors": [
                "Cocoa sourcing",
                "Sugar production",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose responsibly sourced cocoa and reduced packaging",
            "alternative_reason": "More responsible sourcing and lower packaging intensity can reduce lifecycle impacts.",
        },
        "chocolate_hazelnut_spread": {
            "key": "chocolate_hazelnut_spread",
            "label": "Chocolate & Hazelnut Spread",
            "impact_level": "Moderate–High",
            "carbon_estimate": "Approx. 1.5–2.5 kg CO₂e/kg",
            "packaging": "Typical glass jar",
            "material": "Glass with lid/components",
            "recycling": "Depends on packaging material and local facilities",
            "factors": [
                "Agricultural production",
                "Cocoa and hazelnut sourcing",
                "Food processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose minimally packaged or refillable spread options where available",
            "alternative_reason": "Lower-packaging formats and responsible sourcing can improve the footprint.",
        },
        "breakfast_cereals": {
            "key": "breakfast_cereals",
            "label": "Breakfast Cereals",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 0.8–2 kg CO₂e/kg",
            "packaging": "Cardboard box with inner plastic bag",
            "material": "Cardboard / plastic",
            "recycling": "Cardboard is generally recyclable; inner packaging depends on facilities",
            "factors": [
                "Grain production",
                "Processing",
                "Drying",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose products with recyclable or minimal packaging",
            "alternative_reason": "Lightweight and recyclable materials can lower packaging burden.",
        },
        "instant_noodles": {
            "key": "instant_noodles",
            "label": "Instant Noodles",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
            "packaging": "Flexible plastic or multilayer packaging",
            "material": "Plastic / multilayer film",
            "recycling": "Often limited depending on local facilities",
            "factors": [
                "Grain production",
                "Processing",
                "Seasoning production",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose products with reduced or recyclable packaging",
            "alternative_reason": "Reduced single-use packaging can decrease waste and upstream material impacts.",
        },
        "rice_grains": {
            "key": "rice_grains",
            "label": "Rice & Grains",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–3 kg CO₂e/kg depending on crop and production",
            "packaging": "Plastic or paper packaging",
            "material": "Plastic / paper",
            "recycling": "Depends on packaging material",
            "factors": [
                "Crop production",
                "Water use",
                "Fertilizer",
                "Processing",
                "Transportation",
            ],
            "greener_alternative": "Choose locally produced grains and reduced packaging",
            "alternative_reason": "Lower transport distances and lighter packaging reduce impacts.",
        },
        "pasta": {
            "key": "pasta",
            "label": "Pasta",
            "impact_level": "Low–Moderate",
            "carbon_estimate": "Approx. 0.8–1.5 kg CO₂e/kg",
            "packaging": "Cardboard or plastic packaging",
            "material": "Cardboard / plastic",
            "recycling": "Depends on packaging",
            "factors": [
                "Grain production",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose recyclable cardboard packaging",
            "alternative_reason": "Cardboard and lighter packaging can help reduce material waste.",
        },
        "canned_foods": {
            "key": "canned_foods",
            "label": "Canned Foods",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
            "packaging": "Metal can",
            "material": "Steel or aluminium",
            "recycling": "Metal packaging is widely recyclable where collection exists",
            "factors": [
                "Agricultural production",
                "Processing",
                "Canning",
                "Metal production",
                "Transportation",
            ],
            "greener_alternative": "Choose recyclable metal packaging and appropriate portion sizes",
            "alternative_reason": "Recyclable metal packaging and right-sizing can reduce waste.",
        },
        "frozen_foods": {
            "key": "frozen_foods",
            "label": "Frozen Foods",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–3 kg CO₂e/kg",
            "packaging": "Plastic or cardboard packaging",
            "material": "Plastic / cardboard",
            "recycling": "Depends on packaging material",
            "factors": [
                "Agriculture",
                "Processing",
                "Freezing",
                "Cold-chain storage",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose minimally packaged products and efficient storage",
            "alternative_reason": "Lower packaging and efficient cold-chain management can reduce impacts.",
        },
        "sauces_condiments": {
            "key": "sauces_condiments",
            "label": "Sauces & Condiments",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
            "packaging": "Glass jar or plastic bottle",
            "material": "Glass / plastic",
            "recycling": "Depends on packaging material",
            "factors": [
                "Ingredient production",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose refillable or recyclable packaging",
            "alternative_reason": "Refillable or recyclable packages reduce waste and virgin material use.",
        },
        "soft_drinks": {
            "key": "soft_drinks",
            "label": "Soft Drinks",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 0.5–1.5 kg CO₂e/kg",
            "packaging": "PET bottle, aluminium can or glass bottle",
            "material": "Plastic / aluminium / glass",
            "recycling": "Depends on container and local collection",
            "factors": [
                "Ingredient production",
                "Beverage processing",
                "Packaging production",
                "Refrigeration",
                "Transportation",
            ],
            "greener_alternative": "Choose reusable or recyclable containers and avoid unnecessary single-use formats",
            "alternative_reason": "Reusable and recyclable packaging can substantially reduce single-use waste.",
        },
        "bottled_water": {
            "key": "bottled_water",
            "label": "Bottled Water",
            "impact_level": "Low–Moderate",
            "carbon_estimate": "Approx. 0.1–0.5 kg CO₂e/kg excluding unusual transport conditions",
            "packaging": "PET bottle",
            "material": "PET plastic",
            "recycling": "PET is recyclable where collection facilities exist",
            "factors": [
                "Water treatment",
                "Bottle production",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Use tap or filtered water with a reusable bottle where safe and practical",
            "alternative_reason": "Reusable bottles reduce the burden of single-use plastic packaging.",
        },
        "coffee": {
            "key": "coffee",
            "label": "Coffee",
            "impact_level": "Moderate–High",
            "carbon_estimate": "Approx. 5–10 kg CO₂e/kg depending on production and preparation",
            "packaging": "Plastic, foil or composite packaging",
            "material": "Plastic / aluminium / paper composites",
            "recycling": "Depends on packaging structure",
            "factors": [
                "Coffee cultivation",
                "Processing",
                "Roasting",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose responsibly sourced coffee and recyclable or reduced packaging",
            "alternative_reason": "Responsible sourcing and lower packaging intensity can lower the footprint.",
        },
        "tea": {
            "key": "tea",
            "label": "Tea",
            "impact_level": "Low–Moderate",
            "carbon_estimate": "Approx. 1–3 kg CO₂e/kg",
            "packaging": "Paper, cardboard and plastic or composite packaging",
            "material": "Paper / cardboard / plastic",
            "recycling": "Depends on packaging structure",
            "factors": [
                "Tea cultivation",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose loose-leaf or recyclable packaging where practical",
            "alternative_reason": "Lower packaging complexity and reduced single-use wrapping can cut waste.",
        },
        "juice": {
            "key": "juice",
            "label": "Juice",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 0.5–1.5 kg CO₂e/kg",
            "packaging": "Carton, PET bottle or glass bottle",
            "material": "Cardboard composite / plastic / glass",
            "recycling": "Depends on packaging type and local facilities",
            "factors": [
                "Fruit production",
                "Processing",
                "Packaging",
                "Refrigeration",
                "Transportation",
            ],
            "greener_alternative": "Choose seasonal fruit or recyclable and reusable packaging",
            "alternative_reason": "Recyclable packaging and local fruit can lower transport and material impacts.",
        },
        "plant_based_drinks": {
            "key": "plant_based_drinks",
            "label": "Plant-Based Drinks",
            "impact_level": "Low–Moderate",
            "carbon_estimate": "Approx. 0.5–1.5 kg CO₂e/kg",
            "packaging": "Carton or bottle",
            "material": "Cardboard composite / plastic",
            "recycling": "Depends on packaging structure and local facilities",
            "factors": [
                "Crop production",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose locally available options with recyclable packaging",
            "alternative_reason": "Reduced transport and recyclable packaging help decrease impacts.",
        },
        "household_cleaning_products": {
            "key": "household_cleaning_products",
            "label": "Household Cleaning Products",
            "impact_level": "Moderate",
            "carbon_estimate": "Category estimate unavailable as a reliable universal range",
            "packaging": "Plastic bottle or refill pouch",
            "material": "Plastic",
            "recycling": "Depends on plastic type and local collection",
            "factors": [
                "Chemical ingredient production",
                "Manufacturing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose concentrated refills or refillable containers",
            "alternative_reason": "Refill systems reduce plastic and packaging waste.",
        },
        "personal_care_products": {
            "key": "personal_care_products",
            "label": "Personal Care Products",
            "impact_level": "Moderate",
            "carbon_estimate": "Category estimate varies significantly by product",
            "packaging": "Plastic, glass or composite packaging",
            "material": "Plastic / glass / mixed materials",
            "recycling": "Depends on packaging",
            "factors": [
                "Ingredient production",
                "Manufacturing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose refillable or reduced-packaging options",
            "alternative_reason": "Refill and lower-packaging formats can reduce material consumption.",
        },
        "other_food_products": {
            "key": "other_food_products",
            "label": "Other Food Products",
            "impact_level": "Moderate",
            "carbon_estimate": "Approx. 1–3 kg CO₂e/kg depending on product type",
            "packaging": "Depends on product packaging",
            "material": "Depends on packaging material",
            "recycling": "Depends on material and local facilities",
            "factors": [
                "Ingredient sourcing",
                "Processing",
                "Packaging",
                "Transportation",
            ],
            "greener_alternative": "Choose minimally packaged or refillable formats where available",
            "alternative_reason": "Packaging and ingredient sourcing are the biggest contributors for many packaged foods.",
        },
        "unknown_product": {
            "key": "unknown_product",
            "label": "Unknown / General Product",
            "impact_level": "Data unavailable",
            "carbon_estimate": "Data unavailable",
            "packaging": "Product packaging data unavailable",
            "material": "Data unavailable",
            "recycling": "Depends on packaging material and local facilities",
            "factors": [],
            "greener_alternative": "Consider products with minimal packaging and recyclable materials",
            "alternative_reason": "There is not enough category information to estimate a product-specific or category-level footprint.",
        },
    }
    return profiles.get(category)


def get_environmental_profile(category: Optional[str]) -> Optional[Dict[str, Any]]:
    if category is None:
        return None
    normalized = str(category).strip().lower().replace(" ", "_")
    if normalized in CATEGORY_LABELS:
        return _category_profile(normalized)
    key = normalized.replace("-", "_")
    return _category_profile(key)


def _has_real_environmental_value(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, (list, tuple, set)):
        return any(_has_real_environmental_value(item) for item in value)
    if isinstance(value, dict):
        return any(_has_real_environmental_value(item) for item in value.values())

    text = str(value).strip()
    if not text:
        return False
    lowered = text.lower()
    if lowered in {"unknown", "null", "none", "n/a", "na", "data unavailable", "estimated", "category estimate"}:
        return False
    if lowered.startswith("en:"):
        return False
    if "packaging_text_" in lowered or ("test" in lowered and "202" in lowered):
        return False
    if re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:\s*(?:kg|g|l|ml|%))?", text, flags=re.IGNORECASE):
        return False
    return True


def build_environmental_fallback(product: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not isinstance(product, dict):
        return {
            "status": "UNAVAILABLE",
            "source": "EcoLens",
            "category": "unknown_product",
            "label": "Unknown / General Product",
            "impact_level": "Data unavailable",
            "carbon_estimate": "Data unavailable",
            "packaging": "Product packaging data unavailable",
            "material": "Data unavailable",
            "recycling": "Depends on packaging material and local facilities",
            "factors": [],
            "greener_alternative": "Consider products with minimal packaging and recyclable materials",
            "alternative_reason": "There is not enough category information to estimate a product-specific or category-level footprint.",
        }

    category = detect_product_category(product)
    profile = get_environmental_profile(category) or get_environmental_profile("unknown_product")

    environmental_data = product.get("environmental_data") if isinstance(product.get("environmental_data"), dict) else {}
    actual_values = [
        product.get("eco_rating"),
        product.get("environmental_score"),
        environmental_data.get("eco_score_grade"),
        environmental_data.get("ecoscore_grade"),
        environmental_data.get("eco_score_score"),
        environmental_data.get("ecoscore_score"),
        environmental_data.get("carbon_footprint_100g"),
        environmental_data.get("carbon_footprint_from_known_ingredients_100g"),
        environmental_data.get("environment_impact_level"),
        environmental_data.get("recycling"),
        environmental_data.get("packaging"),
        environmental_data.get("packaging_material"),
    ]

    if any(_has_real_environmental_value(value) for value in actual_values):
        return {
            "status": "PRODUCT_DATA",
            "source": "Open Food Facts",
            "category": category,
            "label": profile["label"] if profile else "Unknown / General Product",
            "impact_level": environmental_data.get("environment_impact_level") or "Data unavailable",
            "carbon_estimate": (
                environmental_data.get("carbon_footprint_100g")
                or environmental_data.get("carbon_footprint_from_known_ingredients_100g")
                or "Data unavailable"
            ),
            "packaging": environmental_data.get("packaging") or "Data unavailable",
            "material": environmental_data.get("packaging_material") or "Data unavailable",
            "recycling": environmental_data.get("recycling") or "Depends on packaging material and local facilities",
            "factors": environmental_data.get("environmental_factors") or [],
            "greener_alternative": profile.get("greener_alternative") if profile else "Consider products with minimal packaging and recyclable materials",
            "alternative_reason": profile.get("alternative_reason") if profile else "There is not enough category information to estimate a product-specific or category-level footprint.",
            "explanation": profile.get("explanation") if profile else "Open Food Facts provided product-specific environmental details.",
        }

    if profile is None:
        return {
            "status": "UNAVAILABLE",
            "source": "EcoLens",
            "category": category,
            "label": CATEGORY_LABELS.get(category, "Unknown / General Product"),
            "impact_level": "Data unavailable",
            "carbon_estimate": "Data unavailable",
            "packaging": "Product packaging data unavailable",
            "material": "Data unavailable",
            "recycling": "Depends on packaging material and local facilities",
            "factors": [],
            "greener_alternative": "Consider products with minimal packaging and recyclable materials",
            "alternative_reason": "There is not enough category information to estimate a product-specific or category-level footprint.",
        }

    return {
        "status": "CATEGORY_ESTIMATE",
        "source": "EcoLens category estimate",
        "category": category,
        "label": profile["label"],
        "impact_level": profile["impact_level"],
        "carbon_estimate": profile["carbon_estimate"],
        "packaging": profile["packaging"],
        "material": profile["material"],
        "recycling": profile["recycling"],
        "factors": profile["factors"],
        "greener_alternative": profile["greener_alternative"],
        "alternative_reason": profile["alternative_reason"],
        "explanation": profile["alternative_reason"],
    }


def get_environmental_analysis(product: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not isinstance(product, dict):
        return {
            "status": "UNAVAILABLE",
            "source": "EcoLens",
            "category": "unknown_product",
            "label": "Unknown / General Product",
            "impact_level": "Data unavailable",
            "carbon_estimate": "Data unavailable",
            "packaging": "Product packaging data unavailable",
            "material": "Data unavailable",
            "recycling": "Depends on packaging material and local facilities",
            "factors": [],
            "greener_alternative": "Consider products with minimal packaging and recyclable materials",
            "alternative_reason": "There is not enough category information to estimate a product-specific or category-level footprint.",
        }

    environmental_data = product.get("environmental_data") if isinstance(product.get("environmental_data"), dict) else {}
    if any(_has_real_environmental_value(value) for value in (
        product.get("eco_rating"),
        product.get("environmental_score"),
        environmental_data.get("eco_score_grade"),
        environmental_data.get("ecoscore_grade"),
        environmental_data.get("eco_score_score"),
        environmental_data.get("ecoscore_score"),
        environmental_data.get("carbon_footprint_100g"),
        environmental_data.get("carbon_footprint_from_known_ingredients_100g"),
        environmental_data.get("environment_impact_level"),
    )):
        analysis = build_environmental_fallback(product)
        analysis["status"] = "PRODUCT_DATA"
        analysis["source"] = "Open Food Facts"
        analysis["estimated_score"] = None
        analysis["score_range"] = None
        return analysis

    category = detect_product_category(product)
    profile = get_environmental_profile(category)
    if profile:
        estimated_score = calculate_category_environmental_score(category)
        score_range = get_score_range_for_category(category)
        score_range_str = f"{score_range[0]}–{score_range[1]}" if score_range else None
        
        return {
            "status": "CATEGORY_ESTIMATE",
            "source": "EcoLens category estimate",
            "category": category,
            "label": profile["label"],
            "impact_level": profile["impact_level"],
            "carbon_estimate": profile["carbon_estimate"],
            "packaging": profile["packaging"],
            "material": profile["material"],
            "recycling": profile["recycling"],
            "factors": profile["factors"],
            "greener_alternative": profile["greener_alternative"],
            "alternative_reason": profile["alternative_reason"],
            "estimated_score": estimated_score,
            "score_range": score_range_str,
        }

    return {
        "status": "UNAVAILABLE",
        "source": "EcoLens",
        "category": "unknown_product",
        "label": "Unknown / General Product",
        "impact_level": "Data unavailable",
        "carbon_estimate": "Data unavailable",
        "packaging": "Product packaging data unavailable",
        "material": "Data unavailable",
        "recycling": "Depends on packaging material and local facilities",
        "factors": [],
        "greener_alternative": "Consider products with minimal packaging and recyclable materials",
        "alternative_reason": "There is not enough category information to estimate a product-specific or category-level footprint.",
        "estimated_score": None,
        "score_range": None,
    }


# ============================================================================
# ENVIRONMENTAL SCORING SYSTEM
# ============================================================================
# Each category has a score range (minScore–maxScore, 0–100 scale).
# Higher score = lower environmental impact (better for environment).
# Representative score = midpoint for deterministic, reproducible results.
# ============================================================================

CATEGORY_SCORES: Dict[str, Dict[str, Any]] = {
    "fresh_produce": {
        "min_score": 80,
        "max_score": 95,
        "impact_level": "Low",
        "carbon_estimate": "Approx. 0.3–1.0 kg CO₂e/kg",
    },
    "fruits_vegetables": {
        "min_score": 80,
        "max_score": 95,
        "impact_level": "Low",
        "carbon_estimate": "Approx. 0.3–1.0 kg CO₂e/kg",
    },
    "rice_grains": {
        "min_score": 65,
        "max_score": 80,
        "impact_level": "Low–Moderate",
        "carbon_estimate": "Approx. 1–3 kg CO₂e/kg",
    },
    "pasta": {
        "min_score": 70,
        "max_score": 85,
        "impact_level": "Low–Moderate",
        "carbon_estimate": "Approx. 0.8–1.5 kg CO₂e/kg",
    },
    "bottled_water": {
        "min_score": 60,
        "max_score": 80,
        "impact_level": "Low–Moderate",
        "carbon_estimate": "Approx. 0.1–0.5 kg CO₂e/kg",
    },
    "tea": {
        "min_score": 60,
        "max_score": 75,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 1–3 kg CO₂e/kg",
    },
    "coffee": {
        "min_score": 40,
        "max_score": 60,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 5–10 kg CO₂e/kg",
    },
    "biscuits_cookies": {
        "min_score": 50,
        "max_score": 65,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
    },
    "soft_drinks": {
        "min_score": 50,
        "max_score": 65,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 0.5–1.5 kg CO₂e/kg",
    },
    "chips_snacks": {
        "min_score": 45,
        "max_score": 60,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 1–3 kg CO₂e/kg",
    },
    "instant_noodles": {
        "min_score": 45,
        "max_score": 60,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
    },
    "breakfast_cereals": {
        "min_score": 55,
        "max_score": 70,
        "impact_level": "Low–Moderate",
        "carbon_estimate": "Approx. 0.8–2 kg CO₂e/kg",
    },
    "dairy_products": {
        "min_score": 35,
        "max_score": 55,
        "impact_level": "Moderate–High",
        "carbon_estimate": "Approx. 1.5–3.0 kg CO₂e/kg",
    },
    "chocolate_confectionery": {
        "min_score": 30,
        "max_score": 50,
        "impact_level": "Moderate–High",
        "carbon_estimate": "Approx. 2–5 kg CO₂e/kg",
    },
    "chocolate_hazelnut_spread": {
        "min_score": 35,
        "max_score": 50,
        "impact_level": "Moderate–High",
        "carbon_estimate": "Approx. 1.5–2.5 kg CO₂e/kg",
    },
    "meat_poultry": {
        "min_score": 15,
        "max_score": 40,
        "impact_level": "High",
        "carbon_estimate": "Highly variable by product type and production system",
    },
    "seafood": {
        "min_score": 30,
        "max_score": 65,
        "impact_level": "Moderate",
        "carbon_estimate": "Highly variable by species and production method",
    },
    "frozen_foods": {
        "min_score": 40,
        "max_score": 60,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 1–3 kg CO₂e/kg",
    },
    "canned_foods": {
        "min_score": 50,
        "max_score": 70,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
    },
    "sauces_condiments": {
        "min_score": 50,
        "max_score": 65,
        "impact_level": "Moderate",
        "carbon_estimate": "Approx. 1–2.5 kg CO₂e/kg",
    },
}


def calculate_category_environmental_score(category: str) -> Optional[int]:
    """Calculate a representative environmental score for a category.
    
    Uses midpoint of category range for deterministic, reproducible results.
    Higher score = lower environmental impact (better for environment).
    
    Args:
        category: Product category key (e.g., 'chocolate_hazelnut_spread')
    
    Returns:
        Score (0–100) or None if category not found.
    """
    if not category or category not in CATEGORY_SCORES:
        return None
    
    score_info = CATEGORY_SCORES[category]
    min_score = score_info.get("min_score", 50)
    max_score = score_info.get("max_score", 50)
    
    # Midpoint: deterministic, reproducible
    score = round((min_score + max_score) / 2)
    return max(0, min(100, score))  # Clamp to 0–100


def get_impact_level_from_score(score: Optional[int]) -> str:
    """Convert environmental score to impact level descriptor.
    
    Higher score = lower impact (better).
    
    Args:
        score: Environmental score (0–100)
    
    Returns:
        Impact level descriptor (e.g., "Low", "Moderate", "High").
    """
    if score is None:
        return "Data unavailable"
    if score >= 90:
        return "Very Low"
    if score >= 75:
        return "Low"
    if score >= 60:
        return "Low–Moderate"
    if score >= 45:
        return "Moderate"
    if score >= 30:
        return "Moderate–High"
    return "High"


def get_score_range_for_category(category: str) -> Optional[Tuple[int, int]]:
    """Get the score range for a category.
    
    Args:
        category: Product category key
    
    Returns:
        Tuple of (min_score, max_score) or None if category not found.
    """
    if not category or category not in CATEGORY_SCORES:
        return None
    
    score_info = CATEGORY_SCORES[category]
    return (score_info.get("min_score", 50), score_info.get("max_score", 50))


CATEGORY_CARBON_ESTIMATES: Dict[str, Tuple[float, float]] = {
    "fresh_produce": (0.5, 2.0),
    "fruits_vegetables": (0.5, 2.0),
    "rice_grains": (1.0, 2.5),
    "pasta": (1.0, 2.5),
    "bottled_water": (0.1, 0.5),
    "tea": (1.0, 3.0),
    "coffee": (5.0, 10.0),
    "biscuits_cookies": (2.0, 4.0),
    "soft_drinks": (0.5, 1.5),
    "chips_snacks": (2.0, 4.0),
    "instant_noodles": (2.0, 4.0),
    "breakfast_cereals": (1.5, 3.0),
    "dairy_products": (1.5, 4.0),
    "chocolate_confectionery": (4.0, 8.0),
    "chocolate_hazelnut_spread": (4.0, 8.0),
    "meat_poultry": (8.0, 30.0),
    "seafood": (3.0, 10.0),
    "frozen_foods": (1.5, 4.0),
    "canned_foods": (1.0, 3.0),
    "sauces_condiments": (1.0, 3.0),
}


def calculate_category_carbon_estimate(category: Optional[str]) -> Optional[Tuple[float, float, float]]:
    if not category:
        return None
    normalized = str(category).strip().lower().replace(" ", "_").replace("-", "_")
    if normalized not in CATEGORY_CARBON_ESTIMATES:
        return None
    low, high = CATEGORY_CARBON_ESTIMATES[normalized]
    midpoint = round((low + high) / 2, 2)
    return low, high, midpoint


def get_category_carbon_estimate_display(category: Optional[str], quantity_grams: Optional[float] = None) -> str:
    range_info = calculate_category_carbon_estimate(category)
    if range_info is None:
        return "Data unavailable"
    low, high, midpoint = range_info
    if quantity_grams is not None:
        grams = float(quantity_grams)
        if grams > 0:
            package_total = round((midpoint * grams) / 1000.0, 2)
            return f"≈ {package_total:g} kg CO₂e/package"
    return f"≈ {midpoint:g} kg CO₂e/kg"


def get_category_carbon_estimate_value(category: Optional[str], quantity_grams: Optional[float] = None) -> Dict[str, Any]:
    range_info = calculate_category_carbon_estimate(category)
    if range_info is None:
        return {
            "value": None,
            "unit": None,
            "source": None,
            "status": "UNAVAILABLE",
            "display": "Data unavailable",
        }
    low, high, midpoint = range_info
    if quantity_grams is not None:
        grams = float(quantity_grams)
        if grams > 0:
            package_total = round((midpoint * grams) / 1000.0, 2)
            return {
                "value": package_total,
                "unit": "kg CO₂e/package",
                "source": "EcoLens category estimate",
                "status": "CATEGORY_ESTIMATE",
                "display": f"≈ {package_total:g} kg CO₂e/package",
                "range": f"{low:g}–{high:g} kg CO₂e/kg",
            }
    return {
        "value": midpoint,
        "unit": "kg CO₂e/kg",
        "source": "EcoLens category estimate",
        "status": "CATEGORY_ESTIMATE",
        "display": f"≈ {midpoint:g} kg CO₂e/kg",
        "range": f"{low:g}–{high:g} kg CO₂e/kg",
    }
