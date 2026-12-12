"""Central product lookup service for EcoLens.

The flow is:
1. Check the local SQLite database.
2. If not found, query Open Food Facts.
3. If not found, query Open Products Facts.
4. Normalize any external match to a single internal format.
5. Return a standardized product record or a clear "Product unavailable" response.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional

from environmental_profiles import build_environmental_fallback, detect_product_category, get_environmental_analysis, calculate_category_environmental_score, get_score_range_for_category, get_impact_level_from_score, get_category_carbon_estimate_value

from models import Product, db
from services.barcode_utils import is_valid_barcode, normalize_barcode
from services.openfoodfacts_service import lookup_openfoodfacts_product
from services.openproductsfacts_service import lookup_openproductsfacts_product


def _is_valid_barcode(barcode: str) -> bool:
    return is_valid_barcode(barcode)


def _coalesce(*values: Any) -> Any:
    for value in values:
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        if isinstance(value, (list, tuple, set, dict)) and len(value) == 0:
            continue
        return value
    return None


def _classify_category(product_name: Any, category_value: Any) -> str:
    haystack = " ".join(
        str(part).lower()
        for part in [product_name, category_value]
        if part is not None
    )

    food_keywords = [
        "milk", "bread", "chocolate", "cocoa", "spread", "cookie", "biscuit",
        "juice", "drink", "water", "coffee", "tea", "food", "snack", "cereal",
        "yogurt", "cheese", "rice", "oil", "sauce", "pasta", "fruit", "vegetable",
        "butter", "breakfast", "beverage", "wine", "beer", "soda",
    ]

    household_keywords = [
        "detergent", "soap", "shampoo", "dishwashing", "washing-up", "cleaner",
        "cleaning", "laundry", "toilet", "household", "disinfect", "surface",
        "liquid", "bleach", "scour", "fabric", "rinse", "dish", "home",
    ]

    if any(keyword in haystack for keyword in food_keywords):
        return "Food & Beverage"
    if any(keyword in haystack for keyword in household_keywords):
        return "Household"
    return "Unknown"


def _normalize_category_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (list, tuple, set)):
        candidates = []
        for item in value:
            normalized = _normalize_category_value(item)
            if normalized:
                candidates.append(normalized)
        return ", ".join(candidates) if candidates else None
    text = str(value).strip()
    if not text:
        return None
    lowered = text.lower()
    if lowered in {"unknown", "null", "none", "n/a", "na"}:
        return None
    if "en:" in text.lower():
        text = ", ".join(part.split(":", 1)[1].strip() for part in text.split(",") if ":" in part)
    text = text.replace("_", " ").replace("-", " ")
    text = " ".join(text.split())
    return text or None


def _normalize_packaging_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (list, tuple, set)):
        cleaned = []
        for item in value:
            normalized = _normalize_packaging_value(item)
            if normalized:
                cleaned.append(normalized)
        return ", ".join(cleaned) if cleaned else None
    text = str(value).strip()
    if not text:
        return None
    lowered = text.lower()
    if lowered in {"unknown", "null", "none", "n/a", "test"}:
        return None
    if "packaging_text_" in lowered or ("test" in lowered and "202" in lowered):
        return None
    if re.fullmatch(r"\d+(?:\.\d+)?", text):
        return None
    return text


def _normalize_external_record(raw_product: Dict[str, Any], source: str) -> Dict[str, Any]:
    product_name = _coalesce(
        raw_product.get("product_name"),
        raw_product.get("product_name_en"),
        raw_product.get("product_name_fr"),
        raw_product.get("generic_name"),
        raw_product.get("brands"),
    )

    category_value = _coalesce(
        raw_product.get("category"),
        raw_product.get("categories"),
        raw_product.get("main_category"),
        raw_product.get("category_name"),
    )
    normalized_category = _normalize_category_value(category_value) or "Data unavailable"
    normalized_packaging_material = _normalize_packaging_value(
        _coalesce(
            raw_product.get("packaging_material"),
            raw_product.get("packaging_materials"),
            raw_product.get("packaging"),
            raw_product.get("packaging_text"),
        )
    ) or "Data unavailable"
    normalized_environmental_data = raw_product.get("environmental_data") or {}
    if isinstance(normalized_environmental_data, dict):
        normalized_environmental_data = _sanitize_environmental_payload(normalized_environmental_data) or {}

    normalized = {
        "barcode": _coalesce(raw_product.get("barcode"), raw_product.get("code"), ""),
        "product_name": product_name or "Data unavailable",
        "brand": _coalesce(raw_product.get("brand"), raw_product.get("brands")) or "Data unavailable",
        "category": normalized_category,
        "category_group": _classify_category(product_name, normalized_category),
        "packaging_material": normalized_packaging_material,
        "recyclable": None,
        "recyclability_percentage": None,
        "estimated_carbon_footprint": _coalesce(
            raw_product.get("carbon_footprint_100g"),
            raw_product.get("carbon_footprint"),
            raw_product.get("carbon_footprint_from_known_ingredients_100g"),
        ),
        "plastic_usage": None,
        "environmental_score": _coalesce(
            raw_product.get("ecoscore_score"),
            raw_product.get("environmental_score"),
        ),
        "eco_rating": _coalesce(
            raw_product.get("ecoscore_grade"),
            raw_product.get("eco_rating"),
        ) or "Data unavailable",
        "description": _coalesce(
            raw_product.get("description"),
            raw_product.get("generic_name"),
            raw_product.get("categories"),
        ) or "Data unavailable",
        "greener_alternative": "Data unavailable",
        "source": source,
        "status": "success",
        "raw": raw_product,
        "environmental_data": normalized_environmental_data,
    }

    if source == "openfoodfacts":
        eco_grade = normalized["environmental_data"].get("eco_score_grade") or normalized["environmental_data"].get("ecoscore_grade")
        normalized["environmental_note"] = "Source: Open Food Facts" if eco_grade else "Environmental score unavailable"
        normalized["environmental_source"] = "Open Food Facts"
    elif source == "openproductsfacts":
        normalized["environmental_note"] = "Not enough environmental data to calculate a reliable score."
        normalized["environmental_source"] = "Open Products Facts"
    else:
        normalized["environmental_note"] = "Calculated with EcoLens demo scoring."
        normalized["environmental_source"] = "EcoLens demo scoring"

    # Add common external metadata where present.
    if "ingredients" in raw_product:
        normalized["ingredients"] = raw_product.get("ingredients")
    if "labels" in raw_product:
        normalized["labels"] = raw_product.get("labels")
    if "countries" in raw_product:
        normalized["countries"] = raw_product.get("countries")
    if "product_image" in raw_product:
        normalized["product_image"] = raw_product.get("product_image")
    if "image_url" in raw_product:
        normalized["product_image"] = raw_product.get("image_url")
    if "image_front_url" in raw_product:
        normalized["product_image"] = raw_product.get("image_front_url")

    return normalized


def _external_value_for_sqlite(raw_product: Dict[str, Any], *keys: str) -> Any:
    for key in keys:
        value = raw_product.get(key)
        if value is None:
            continue
        if isinstance(value, str):
            cleaned = value.strip()
            if cleaned in {"", "Data unavailable", "N/A", "Unknown", "unknown", "null", "None"}:
                continue
            return cleaned
        if isinstance(value, (list, tuple, set, dict)) and len(value) == 0:
            continue
        return value
    return None


def _as_scalar_text(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, (list, tuple, set)):
        parts = []
        for item in value:
            scalar = _as_scalar_text(item)
            if scalar:
                parts.append(scalar)
        return ", ".join(parts) if parts else None
    if isinstance(value, dict):
        for key in ("label", "name", "text", "value"):
            if key in value:
                return _as_scalar_text(value[key])
        return None
    text = str(value).strip()
    return text or None


def _normalize_for_sqlite(raw_product: Dict[str, Any], source: str) -> Dict[str, Any]:
    product_name = _as_scalar_text(_coalesce(
         raw_product.get("product_name"),
         raw_product.get("product_name_en"),
         raw_product.get("product_name_fr"),
         raw_product.get("generic_name"),
         raw_product.get("brands"),
    )) or "Data unavailable"

    brand = _as_scalar_text(_coalesce(raw_product.get("brand"), raw_product.get("brands"))) or "Data unavailable"
    category_value = _coalesce(
         raw_product.get("category"),
         raw_product.get("categories"),
         raw_product.get("main_category"),
         raw_product.get("category_name"),
    ) or "Data unavailable"
    category = _normalize_category_value(_as_scalar_text(category_value)) or "Data unavailable"

    packaging_material = _normalize_packaging_value(
        _coalesce(
            raw_product.get("packaging_material"),
            raw_product.get("packaging_materials"),
            raw_product.get("packaging"),
            raw_product.get("packaging_text"),
        )
    ) or "Data unavailable"

    description = _as_scalar_text(_coalesce(
         raw_product.get("description"),
         raw_product.get("generic_name"),
         raw_product.get("categories"),
    )) or "Data unavailable"

    recyclable = _external_value_for_sqlite(raw_product, "recyclable")
    if recyclable is not None and isinstance(recyclable, str):
        recyclable = recyclable.lower() in {"true", "yes", "1", "y"}

    return {
        "barcode": _coalesce(raw_product.get("barcode"), raw_product.get("code"), "") or "",
        "product_name": product_name,
        "brand": brand,
        "category": category,
        "packaging_material": packaging_material,
        "recyclable": recyclable,
        "recyclability_percentage": _external_value_for_sqlite(
            raw_product,
            "recyclability_percentage",
            "recyclability",
        ),
        "estimated_carbon_footprint": _external_value_for_sqlite(
            raw_product,
            "estimated_carbon_footprint",
            "carbon_footprint_100g",
            "carbon_footprint",
            "carbon_footprint_from_known_ingredients_100g",
        ),
        "plastic_usage": _external_value_for_sqlite(raw_product, "plastic_usage"),
        "environmental_score": _external_value_for_sqlite(
            raw_product,
            "environmental_score",
            "ecoscore_score",
        ),
        "eco_rating": _external_value_for_sqlite(raw_product, "eco_rating", "ecoscore_grade") or None,
        "description": description,
        "greener_alternative": _external_value_for_sqlite(raw_product, "greener_alternative") or "Data unavailable",
        "data_source": source,
        "external_product_id": _as_scalar_text(_external_value_for_sqlite(raw_product, "external_product_id", "code")),
        "external_last_updated": None,
        "external_environmental_data": json.dumps(_sanitize_environmental_payload(raw_product.get("environmental_data", {})) or {}, ensure_ascii=False),
    }


def _category_for_product(raw_product: Dict[str, Any]) -> str:
    category_value = _coalesce(
        raw_product.get("category"),
        raw_product.get("categories"),
        raw_product.get("main_category"),
        raw_product.get("category_name"),
        raw_product.get("product_name"),
        raw_product.get("generic_name"),
    )
    if category_value is not None:
        detected = detect_product_category(raw_product)
        return detected if detected != "generic_packaged_product" else str(category_value).lower().replace(" ", "_")
    return detect_product_category(raw_product)


def _build_environmental_payload(raw_product: Dict[str, Any], category: Optional[str] = None) -> Dict[str, Any]:
    product_payload = dict(raw_product or {})
    category_name = category or _category_for_product(product_payload)
    product_payload["category"] = category_name
    fallback = build_environmental_fallback(product_payload)
    environmental_data = product_payload.get("environmental_data") if isinstance(product_payload.get("environmental_data"), dict) else {}

    if fallback.get("data_status") == "PRODUCT_DATA":
        return {
            "score": (
                product_payload.get("eco_rating")
                or product_payload.get("environmental_score")
                or environmental_data.get("eco_score_grade")
                or environmental_data.get("ecoscore_grade")
                or "Data unavailable"
            ),
            "impact_level": environmental_data.get("environment_impact_level") or "Data unavailable",
            "carbon_info": (
                environmental_data.get("carbon_footprint_100g")
                or environmental_data.get("carbon_footprint_from_known_ingredients_100g")
                or "Data unavailable"
            ),
            "recycling": (
                environmental_data.get("recycling")
                or environmental_data.get("recycling_instructions")
                or "Data unavailable"
            ),
            "packaging": (
                environmental_data.get("packaging")
                or product_payload.get("packaging")
                or "Data unavailable"
            ),
            "packaging_material": (
                environmental_data.get("packaging_material")
                or product_payload.get("packaging_material")
                or product_payload.get("packaging_materials")
                or "Data unavailable"
            ),
            "environmental_factors": environmental_data.get("environmental_factors") or [],
            "data_status": "PRODUCT_DATA",
        }

    return {
        "score": fallback.get("score", "Data unavailable"),
        "impact_level": fallback.get("impact_level", "Data unavailable"),
        "carbon_info": fallback.get("carbon_info", "Data unavailable"),
        "recycling": fallback.get("recycling", "Data unavailable"),
        "packaging": fallback.get("packaging", "Data unavailable"),
        "packaging_material": fallback.get("packaging_material", "Data unavailable"),
        "environmental_factors": fallback.get("environmental_factors", []),
        "data_status": "CATEGORY_ESTIMATE",
        "greener_alternative": fallback.get("greener_alternative", "Data unavailable"),
        "explanation": fallback.get("explanation", "Estimated category profile."),
    }


def lookup_product_by_barcode(barcode: str) -> Dict[str, Any]:
    """Resolve a product by barcode from the local DB, then Open Food Facts, then Open Products Facts."""
    normalized_barcode = normalize_barcode(barcode)

    if not _is_valid_barcode(normalized_barcode):
        return {
            "barcode": normalized_barcode,
            "status": "error",
            "error": "invalid_barcode",
            "message": "Invalid barcode format.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "category_group": "Unknown",
            "source": "none",
        }

    product = Product.query.filter_by(barcode=normalized_barcode).first()

    if product is not None:
        data = product.to_dict()
        data["source"] = product.data_source or "local_database"
        data["message"] = "Local database product found." if product.data_source is None else f"{product.data_source} product found in local cache."
        data["category_group"] = _classify_category(
            data.get("product_name"),
            data.get("category"),
        )
        data["category"] = _category_for_product(data)
        data = _attach_category_environmental_fallback(data)
        return data

    open_food_result = lookup_openfoodfacts_product(normalized_barcode)
    if open_food_result.get("status") == "success":
        normalized = _normalize_external_record(open_food_result, "openfoodfacts")
        normalized["source"] = "openfoodfacts"
        normalized["message"] = "Product found in Open Food Facts."
        normalized["category_group"] = _classify_category(
            normalized.get("product_name"),
            normalized.get("category"),
        )
        normalized["category"] = _category_for_product(normalized)
        save_external_product_to_db(open_food_result, "openfoodfacts")
        normalized = _attach_category_environmental_fallback(normalized)
        return normalized

    if open_food_result.get("status") == "error" and open_food_result.get("error") not in {"product_not_found"}:
        return {
            "barcode": normalized_barcode,
            "status": "error",
            "error": "external_database_unavailable",
            "message": "External product database is temporarily unavailable.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "category_group": "Unknown",
            "source": "openfoodfacts",
        }

    open_products_result = lookup_openproductsfacts_product(normalized_barcode)
    if open_products_result.get("status") == "success":
        normalized = _normalize_external_record(open_products_result, "openproductsfacts")
        normalized["source"] = "openproductsfacts"
        normalized["message"] = "Product found in Open Products Facts."
        normalized["category_group"] = _classify_category(
            normalized.get("product_name"),
            normalized.get("category"),
        )
        normalized["category"] = _category_for_product(normalized)
        save_external_product_to_db(open_products_result, "openproductsfacts")
        normalized = _attach_category_environmental_fallback(normalized)
        return normalized

    if open_products_result.get("status") == "error" and open_products_result.get("error") not in {"product_not_found"}:
        return {
            "barcode": normalized_barcode,
            "status": "error",
            "error": "external_database_unavailable",
            "message": "External product database is temporarily unavailable.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "category_group": "Unknown",
            "source": "openproductsfacts",
        }

    return {
        "barcode": normalized_barcode,
        "status": "error",
        "error": "product_not_found",
        "message": "Product not found in supported databases.",
        "product_name": "Data unavailable",
        "brand": "Data unavailable",
        "category": "Data unavailable",
        "category_group": "Unknown",
        "source": "none",
    }


def _build_category_alternative(category: str) -> Dict[str, str]:
    profiles = {
        "snacks": {
            "greener_alternative": "Bulk or minimally packaged snack",
            "alternative_reason": "Reduced packaging can help lower packaging-related environmental impact.",
        },
        "instant_noodles": {
            "greener_alternative": "Bulk or minimally packaged dried noodles",
            "alternative_reason": "Reducing single-use packaging can help lower waste and packaging-related impacts.",
        },
        "biscuits": {
            "greener_alternative": "Bulk or minimally packaged biscuits",
            "alternative_reason": "Reducing multilayer packaging can help lower waste and packaging impacts.",
        },
        "confectionery": {
            "greener_alternative": "Minimally packaged confectionery",
            "alternative_reason": "Lower packaging can help reduce mixed-material waste and associated impacts.",
        },
        "soft_drink": {
            "greener_alternative": "Reusable/refillable beverage option",
            "alternative_reason": "Avoiding single-use bottles can reduce packaging waste.",
        },
        "bottled_water": {
            "greener_alternative": "Reusable bottle with safe refill/tap water",
            "alternative_reason": "Avoiding single-use bottles can reduce packaging waste.",
        },
        "dairy": {
            "greener_alternative": "Lower-packaging or locally produced option where available",
            "alternative_reason": "Lower-packaging or local formats may reduce material and transport impacts.",
        },
        "fresh_produce": {
            "greener_alternative": "Seasonal and minimally packaged produce",
            "alternative_reason": "Seasonal and minimally packaged produce can help reduce packaging and transport impacts.",
        },
        "laundry_detergent": {
            "greener_alternative": "Concentrated or refill-pack detergent",
            "alternative_reason": "Refill or concentrate formats may reduce packaging and product waste.",
        },
        "dishwashing": {
            "greener_alternative": "Concentrated/refill dishwashing product",
            "alternative_reason": "Refill or concentrate formats can help reduce packaging waste.",
        },
        "household_cleaner": {
            "greener_alternative": "Concentrated/refill cleaning product",
            "alternative_reason": "Refillable formats can help reduce single-use packaging.",
        },
        "paper_products": {
            "greener_alternative": "Reusable alternative where appropriate",
            "alternative_reason": "Reusable options may reduce repeat paper consumption and waste.",
        },
        "plastic_household": {
            "greener_alternative": "Durable reusable product with longer service life",
            "alternative_reason": "Longer-lasting reusable products can reduce replacement and material waste over time.",
        },
        "generic_packaged_product": {
            "greener_alternative": "Product with minimal packaging or a reusable/refillable alternative where appropriate",
            "alternative_reason": "A less packaged or reusable alternative may help reduce packaging waste.",
        },
    }
    return profiles.get(category, profiles["generic_packaged_product"])


def _extract_numeric_environmental_score(environmental_data: Dict[str, Any], record: Dict[str, Any]) -> Optional[int]:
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


def _attach_category_environmental_fallback(record: Dict[str, Any]) -> Dict[str, Any]:
    category_key = record.get("category_key") or record.get("category") or _category_for_product(record)
    record["category_key"] = str(category_key)
    record["category"] = _normalized_category_label(category_key)

    category_profile = build_environmental_fallback({"category": category_key, "environmental_data": record.get("environmental_data") or {}})
    category_alt = _build_category_alternative(category_key)
    category_profile["greener_alternative"] = category_alt["greener_alternative"]
    category_profile["alternative_reason"] = category_alt["alternative_reason"]

    actual_data = record.get("environmental_data") if isinstance(record.get("environmental_data"), dict) else {}
    
    # IMPORTANT: Only check for NUMERIC scores and actual data, NOT grades (A/B/C/D/E)
    # Grades must NEVER be used as the numeric environmental score
    numeric_score = _extract_numeric_environmental_score(actual_data, record)
    
    has_actual = (numeric_score is not None) or any(
        _has_real_product_environmental_data(actual_data.get(key))
        for key in (
            "eco_score_score",
            "ecoscore_score",
            "carbon_footprint_100g",
            "carbon_footprint_from_known_ingredients_100g",
            "environment_impact_level",
            "packaging",
            "packaging_material",
        )
    ) or any(
        _has_real_product_environmental_data(record.get(key))
        for key in ("eco_rating", "environmental_score")
    )

    if has_actual and numeric_score is not None:
        # We have a valid numeric product-specific score
        impact_level = get_impact_level_from_score(numeric_score)
        environmental_grade = actual_data.get("eco_score_grade") or actual_data.get("ecoscore_grade") or None
        product_carbon = _extract_product_carbon_value(record)
        quantity_grams = _parse_quantity_to_grams(record.get("quantity")) or _parse_quantity_to_grams(actual_data.get("quantity"))
        carbon_meta = {
            "value": product_carbon,
            "unit": "kg CO₂e/kg" if product_carbon is not None else None,
            "source": "Open Food Facts" if product_carbon is not None else None,
            "status": "PRODUCT_DATA" if product_carbon is not None else "UNAVAILABLE",
        }
        if product_carbon is None:
            category_carbon = get_category_carbon_estimate_value(category_key, quantity_grams)
            carbon_meta = {
                "value": category_carbon["value"],
                "unit": category_carbon["unit"],
                "source": category_carbon["source"],
                "status": category_carbon["status"],
                "display": category_carbon["display"],
                "range": category_carbon.get("range"),
            }

        environmental = {
            "score": numeric_score,
            "environmental_grade": environmental_grade,
            "impact_level": impact_level,
            "carbon_info": carbon_meta.get("display") or actual_data.get("carbon_footprint_100g") or actual_data.get("carbon_footprint_from_known_ingredients_100g") or "Data unavailable",
            "carbon": carbon_meta,
            "recycling": actual_data.get("recycling") or actual_data.get("recycling_instructions") or "Data unavailable",
            "packaging": actual_data.get("packaging") or record.get("packaging") or "Data unavailable",
            "packaging_material": actual_data.get("packaging_material") or record.get("packaging_material") or "Data unavailable",
            "environmental_factors": actual_data.get("environmental_factors") or [],
            "data_status": "PRODUCT_DATA",
            "greener_alternative": record.get("greener_alternative") or category_alt["greener_alternative"],
            "alternative_reason": record.get("alternative_reason") or category_alt["alternative_reason"],
            "estimated_score": None,
            "score_range": None,
        }
        record["environmental"] = environmental
        record["greener_alternative"] = environmental["greener_alternative"]
        record["alternative_reason"] = environmental["alternative_reason"]
        return record

    # No numeric product score found - use category-based estimated score
    estimated_score = calculate_category_environmental_score(category_key)
    score_range = get_score_range_for_category(category_key)
    score_range_str = f"{score_range[0]}–{score_range[1]}" if score_range else None
    impact_level = get_impact_level_from_score(estimated_score) if estimated_score is not None else "Data unavailable"
    quantity_grams = _parse_quantity_to_grams(record.get("quantity")) or _parse_quantity_to_grams(record.get("packaging_quantity"))
    category_carbon = get_category_carbon_estimate_value(category_key, quantity_grams)
    record["environmental"] = {
        "score": estimated_score or "Estimated",
        "impact_level": impact_level,
        "carbon_info": category_carbon["display"],
        "carbon": {
            "value": category_carbon["value"],
            "unit": category_carbon["unit"],
            "source": category_carbon["source"],
            "status": category_carbon["status"],
            "display": category_carbon["display"],
            "range": category_carbon.get("range"),
        },
        "recycling": category_profile.get("recycling", "Depends on packaging material and local facilities"),
        "packaging": category_profile.get("packaging", "Typical glass jar"),
        "packaging_material": category_profile.get("material", "Glass with lid/components"),
        "environmental_factors": category_profile.get("factors", []),
        "data_status": "CATEGORY_ESTIMATE",
        "greener_alternative": category_alt["greener_alternative"],
        "alternative_reason": category_alt["alternative_reason"],
        "explanation": category_profile.get("explanation", "Estimated category profile."),
        "estimated_score": estimated_score,
        "score_range": score_range_str,
    }
    record["greener_alternative"] = category_alt["greener_alternative"]
    record["alternative_reason"] = category_alt["alternative_reason"]
    return record


def save_external_product_to_db(external_result: Dict[str, Any], source: str) -> Optional[Dict[str, Any]]:
    barcode = normalize_barcode(_coalesce(external_result.get("barcode"), external_result.get("code"), ""))
    if not barcode:
        return None

    normalized = _normalize_for_sqlite(external_result, source)
    cleaned_environmental_data = _sanitize_environmental_payload(external_result.get("environmental_data", {})) or {}
    normalized["external_environmental_data"] = json.dumps(cleaned_environmental_data, ensure_ascii=False)

    existing = Product.query.filter_by(barcode=barcode).first()
    if existing is not None:
        if not _is_stale_cached_product(existing):
            return existing.to_dict()
        existing.product_name = normalized["product_name"]
        existing.brand = normalized["brand"]
        existing.category = normalized["category"]
        existing.packaging_material = normalized["packaging_material"]
        existing.recyclable = normalized["recyclable"]
        existing.recyclability_percentage = normalized["recyclability_percentage"]
        existing.estimated_carbon_footprint = normalized["estimated_carbon_footprint"]
        existing.plastic_usage = normalized["plastic_usage"]
        existing.environmental_score = normalized["environmental_score"]
        existing.eco_rating = normalized["eco_rating"] if normalized["eco_rating"] != "Data unavailable" else None
        existing.description = normalized["description"]
        existing.greener_alternative = normalized["greener_alternative"]
        existing.data_source = normalized["data_source"]
        existing.external_product_id = str(normalized["external_product_id"]) if normalized["external_product_id"] is not None else None
        existing.external_last_updated = normalized["external_last_updated"]
        existing.external_environmental_data = normalized["external_environmental_data"]
        db.session.commit()
        return existing.to_dict()

    product = Product(
        barcode=barcode,
        product_name=normalized["product_name"],
        brand=normalized["brand"],
        category=normalized["category"],
        packaging_material=normalized["packaging_material"],
        recyclable=normalized["recyclable"],
        recyclability_percentage=normalized["recyclability_percentage"],
        estimated_carbon_footprint=normalized["estimated_carbon_footprint"],
        plastic_usage=normalized["plastic_usage"],
        environmental_score=normalized["environmental_score"],
        eco_rating=normalized["eco_rating"] if normalized["eco_rating"] != "Data unavailable" else None,
        description=normalized["description"],
        greener_alternative=normalized["greener_alternative"],
        data_source=normalized["data_source"],
        external_product_id=str(normalized["external_product_id"]) if normalized["external_product_id"] is not None else None,
        external_last_updated=normalized["external_last_updated"],
        external_environmental_data=normalized["external_environmental_data"],
    )

    db.session.add(product)
    db.session.commit()
    return product.to_dict()


def _normalized_category_label(category_key: Optional[str]) -> str:
    if not category_key:
        return "Unknown category"
    lookup = {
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
    normalized = str(category_key).strip().lower()
    if normalized in lookup:
        return lookup[normalized]
    if normalized.startswith("en:"):
        normalized = normalized.split(":", 1)[1]
    normalized = normalized.replace("-", "_").replace(" ", "_")
    if normalized in lookup:
        return lookup[normalized]
    return " ".join(str(category_key).replace("_", " ").replace("-", " ").split()).title()


def _has_real_product_environmental_data(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return True
    if isinstance(value, (list, tuple, set)):
        return any(_has_real_product_environmental_data(item) for item in value)
    if isinstance(value, dict):
        return any(_has_real_product_environmental_data(item) for item in value.values())
    text = str(value).strip()
    if not text:
        return False
    lowered = text.lower()
    if lowered in {"unknown", "null", "none", "n/a", "na", "data unavailable", "estimated", "category estimate"}:
        return False
    if lowered.startswith("en:"):
        return False
    if "packaging_text_" in lowered or "test" in lowered and "202" in lowered:
        return False
    return True


def _sanitize_environmental_payload(data: Any) -> Any:
    if isinstance(data, dict):
        cleaned = {}
        for key, value in data.items():
            if isinstance(value, bool):
                continue
            if isinstance(value, (int, float)):
                cleaned[key] = value
                continue
            if isinstance(value, str):
                text = value.strip()
                if not text:
                    continue
                lowered = text.lower()
                if lowered in {"unknown", "null", "none", "n/a", "na", "data unavailable", "test"}:
                    continue
                if lowered.startswith("en:") and lowered.split(":", 1)[1].strip() in {"unknown", "null", "none", "n/a", "na", "test"}:
                    continue
                if "packaging_text_" in lowered or ("test" in lowered and "202" in lowered):
                    continue
                cleaned[key] = text
            elif isinstance(value, (list, tuple, set)):
                items = []
                for item in value:
                    cleaned_item = _sanitize_environmental_payload(item)
                    if cleaned_item is not None:
                        items.append(cleaned_item)
                if items:
                    cleaned[key] = items
            elif value is not None and _has_real_product_environmental_data(value):
                cleaned[key] = value
        return cleaned
    if isinstance(data, (list, tuple, set)):
        items = []
        for item in data:
            cleaned_item = _sanitize_environmental_payload(item)
            if cleaned_item is not None:
                items.append(cleaned_item)
        return items or None
    if isinstance(data, (int, float)):
        return data
    if data is None:
        return None
    if _has_real_product_environmental_data(data):
        return data
    return None


def _row_has_off_noise(product: Product) -> bool:
    if product is None:
        return False
    for candidate in (
        product.category,
        product.packaging_material,
        product.description,
        product.external_environmental_data,
        product.greener_alternative,
    ):
        if candidate is None:
            continue
        text = str(candidate).lower()
        if any(
            marker in text
            for marker in (
                "packaging_text_",
                "test 202",
                "en:recycle",
                "en:",
                "201.19",
                "data unavailable",
            )
        ):
            return True
        if "," in text and len([part for part in text.split(",") if part.strip()]) > 3:
            return True
    return False


def _is_stale_cached_product(product: Product) -> bool:
    if product is None:
        return False
    if _row_has_off_noise(product):
        return True
    environmental_data = product.external_environmental_data
    if not environmental_data:
        return False
    try:
        parsed = json.loads(environmental_data)
    except (TypeError, json.JSONDecodeError):
        return False
    if not isinstance(parsed, dict):
        return False
    text = json.dumps(parsed, ensure_ascii=False, sort_keys=True)
    lowered = text.lower()
    return (
        "packaging_text_" in lowered
        or "test 202" in lowered
        or "en:recycle-in" in lowered
        or "201.19" in lowered
        or "en:confectionary" in lowered
    )


def _parse_numeric_value(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        numeric = float(value)
        return numeric if numeric == numeric else None
    if isinstance(value, str):
        text = value.strip()
        if not text or text.lower() in {"unknown", "null", "none", "n/a", "na", "data unavailable", "estimated", "category estimate"}:
            return None
        cleaned = text.replace(",", ".")
        match = re.search(r"[-+]?\d+(?:\.\d+)?", cleaned)
        if not match:
            return None
        try:
            return float(match.group(0))
        except ValueError:
            return None
    return None


def _flatten_carbon_candidates(value: Any) -> list:
    if value is None:
        return []
    if isinstance(value, dict):
        items = []
        for key, child in value.items():
            lowered = str(key).lower().replace("-", "_")
            if "carbon" in lowered or "co2" in lowered or "emissions" in lowered:
                items.append(child)
            items.extend(_flatten_carbon_candidates(child))
        return items
    if isinstance(value, (list, tuple, set)):
        items = []
        for item in value:
            items.extend(_flatten_carbon_candidates(item))
        return items
    return [value]


def _extract_product_carbon_value(record: Dict[str, Any]) -> Optional[float]:
    if not isinstance(record, dict):
        return None

    actual = record.get("environmental_data") if isinstance(record.get("environmental_data"), dict) else {}
    candidates = []
    for key in (
        "carbon_footprint_100g",
        "carbon_footprint_from_known_ingredients_100g",
        "carbon_footprint",
        "carbon_footprint_from_known_ingredients_product",
        "carbon_footprint_from_known_ingredients_serving",
        "carbon_footprint_percent_of_known_ingredients",
        "carbon_footprint_product",
        "carbon_footprint_serving",
    ):
        candidates.append(record.get(key))
        candidates.append(actual.get(key))

    for nested_key in ("ecoscore_data", "environmental_score_data", "score_data"):
        candidates.append(record.get(nested_key))
        candidates.append(actual.get(nested_key))

    for candidate in _flatten_carbon_candidates(candidates):
        if isinstance(candidate, str):
            lowered = candidate.strip().lower()
            if lowered in {"unknown", "null", "none", "n/a", "na", "data unavailable", "estimated", "category estimate"}:
                continue
        numeric = _parse_numeric_value(candidate)
        if numeric is not None and numeric <= 1000:
            return numeric
    return None


def _parse_quantity_to_grams(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return None

    text = value.strip().lower()
    if not text or text in {"unknown", "null", "none", "n/a", "na", "data unavailable"}:
        return None

    match = re.search(r"([-+]?\d+(?:\.\d+)?)\s*(g|kg|mg|l|ml)", text)
    if not match:
        match = re.search(r"([-+]?\d+(?:\.\d+)?)", text)
        if not match:
            return None
        return float(match.group(1))

    number = float(match.group(1))
    unit = match.group(2)
    if unit == "kg":
        return number * 1000.0
    if unit == "mg":
        return number / 1000.0
    if unit in {"l", "ml"}:
        return number
    return number
