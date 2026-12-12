"""Open Products Facts product lookup service.

This module queries the official Open Products Facts API by barcode and returns
normalized product information. Missing data is not invented; missing values are
returned as "Data unavailable".
"""

from __future__ import annotations

import json
from typing import Any, Dict
from urllib import error, request
from urllib.parse import quote

from services.barcode_utils import is_valid_barcode, normalize_barcode


API_BASE_URL = "https://world.openproductsfacts.org"
API_PRODUCT_URL = f"{API_BASE_URL}/api/v3/product/{{barcode}}"
USER_AGENT = "EcoLens/1.0 (https://example.com; hello@example.com)"


def _value_or_unavailable(value: Any) -> Any:
    """Return API-provided data or a clear placeholder when missing."""
    if value is None:
        return "Data unavailable"
    if isinstance(value, str):
        value = value.strip()
        return value if value else "Data unavailable"
    if isinstance(value, (list, tuple, set, dict)):
        return value if len(value) > 0 else "Data unavailable"
    return value


def _is_valid_barcode(barcode: str) -> bool:
    """Ensure the barcode is in a plausible product-code format."""
    return is_valid_barcode(barcode)


def _first_available(*values: Any) -> Any:
    for value in values:
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        if isinstance(value, (list, tuple, set, dict)) and len(value) == 0:
            continue
        return value
    return "Data unavailable"


def _safe_string(value: Any) -> str:
    if value is None:
        return "Data unavailable"
    if isinstance(value, str):
        stripped = value.strip()
        return stripped if stripped else "Data unavailable"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def lookup_openproductsfacts_product(barcode: str) -> Dict[str, Any]:
    """Lookup a product by barcode from Open Products Facts and normalize it."""
    clean_barcode = normalize_barcode(barcode)

    if not _is_valid_barcode(clean_barcode):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "invalid_barcode",
            "message": "Invalid barcode format.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "packaging": "Data unavailable",
            "materials": "Data unavailable",
            "recycling_information": "Data unavailable",
            "reuse_information": "Data unavailable",
            "repairability": "Data unavailable",
            "carbon_footprint": "Data unavailable",
            "lifecycle_information": "Data unavailable",
            "environmental_data": {
                "ecoscore_grade": "Data unavailable",
                "ecoscore_score": "Data unavailable",
                "environment_impact_level": "Data unavailable",
                "carbon_footprint_100g": "Data unavailable",
                "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                "recycling_instructions": "Data unavailable",
                "reusability": "Data unavailable",
                "repairability": "Data unavailable",
                "packaging_recycling": "Data unavailable",
            },
        }

    url = API_PRODUCT_URL.format(barcode=quote(clean_barcode, safe=""))

    try:
        req = request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
        )
        with request.urlopen(req, timeout=15) as response:
            raw_payload = response.read()
    except error.HTTPError as exc:
        if exc.code == 404:
            return {
                "barcode": clean_barcode,
                "status": "error",
                "error": "product_not_found",
                "message": "Product not found in Open Products Facts.",
                "product_name": "Data unavailable",
                "brand": "Data unavailable",
                "category": "Data unavailable",
                "packaging": "Data unavailable",
                "materials": "Data unavailable",
                "recycling_information": "Data unavailable",
                "reuse_information": "Data unavailable",
                "repairability": "Data unavailable",
                "carbon_footprint": "Data unavailable",
                "lifecycle_information": "Data unavailable",
                "environmental_data": {
                    "ecoscore_grade": "Data unavailable",
                    "ecoscore_score": "Data unavailable",
                    "environment_impact_level": "Data unavailable",
                    "carbon_footprint_100g": "Data unavailable",
                    "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                    "recycling_instructions": "Data unavailable",
                    "reusability": "Data unavailable",
                    "repairability": "Data unavailable",
                    "packaging_recycling": "Data unavailable",
                },
            }

        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "api_failure",
            "message": f"Open Products Facts API returned HTTP {exc.code}.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "packaging": "Data unavailable",
            "materials": "Data unavailable",
            "recycling_information": "Data unavailable",
            "reuse_information": "Data unavailable",
            "repairability": "Data unavailable",
            "carbon_footprint": "Data unavailable",
            "lifecycle_information": "Data unavailable",
            "environmental_data": {
                "ecoscore_grade": "Data unavailable",
                "ecoscore_score": "Data unavailable",
                "environment_impact_level": "Data unavailable",
                "carbon_footprint_100g": "Data unavailable",
                "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                "recycling_instructions": "Data unavailable",
                "reusability": "Data unavailable",
                "repairability": "Data unavailable",
                "packaging_recycling": "Data unavailable",
            },
        }
    except (TimeoutError, error.URLError):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "api_timeout",
            "message": "Open Products Facts API request timed out.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "packaging": "Data unavailable",
            "materials": "Data unavailable",
            "recycling_information": "Data unavailable",
            "reuse_information": "Data unavailable",
            "repairability": "Data unavailable",
            "carbon_footprint": "Data unavailable",
            "lifecycle_information": "Data unavailable",
            "environmental_data": {
                "ecoscore_grade": "Data unavailable",
                "ecoscore_score": "Data unavailable",
                "environment_impact_level": "Data unavailable",
                "carbon_footprint_100g": "Data unavailable",
                "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                "recycling_instructions": "Data unavailable",
                "reusability": "Data unavailable",
                "repairability": "Data unavailable",
                "packaging_recycling": "Data unavailable",
            },
        }

    try:
        response_data = json.loads(raw_payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "malformed_response",
            "message": "Malformed response from Open Products Facts API.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "packaging": "Data unavailable",
            "materials": "Data unavailable",
            "recycling_information": "Data unavailable",
            "reuse_information": "Data unavailable",
            "repairability": "Data unavailable",
            "carbon_footprint": "Data unavailable",
            "lifecycle_information": "Data unavailable",
            "environmental_data": {
                "ecoscore_grade": "Data unavailable",
                "ecoscore_score": "Data unavailable",
                "environment_impact_level": "Data unavailable",
                "carbon_footprint_100g": "Data unavailable",
                "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                "recycling_instructions": "Data unavailable",
                "reusability": "Data unavailable",
                "repairability": "Data unavailable",
                "packaging_recycling": "Data unavailable",
            },
        }

    status_value = response_data.get("status")
    status_verbose = response_data.get("status_verbose")

    if status_value in (0, "0") or status_verbose == "product not found":
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "product_not_found",
            "message": "Product not found in Open Products Facts.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "packaging": "Data unavailable",
            "materials": "Data unavailable",
            "recycling_information": "Data unavailable",
            "reuse_information": "Data unavailable",
            "repairability": "Data unavailable",
            "carbon_footprint": "Data unavailable",
            "lifecycle_information": "Data unavailable",
            "environmental_data": {
                "ecoscore_grade": "Data unavailable",
                "ecoscore_score": "Data unavailable",
                "environment_impact_level": "Data unavailable",
                "carbon_footprint_100g": "Data unavailable",
                "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                "recycling_instructions": "Data unavailable",
                "reusability": "Data unavailable",
                "repairability": "Data unavailable",
                "packaging_recycling": "Data unavailable",
            },
        }

    if status_value not in ("success", "1", 1):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "product_not_found",
            "message": "Product not found in Open Products Facts.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "packaging": "Data unavailable",
            "materials": "Data unavailable",
            "recycling_information": "Data unavailable",
            "reuse_information": "Data unavailable",
            "repairability": "Data unavailable",
            "carbon_footprint": "Data unavailable",
            "lifecycle_information": "Data unavailable",
            "environmental_data": {
                "ecoscore_grade": "Data unavailable",
                "ecoscore_score": "Data unavailable",
                "environment_impact_level": "Data unavailable",
                "carbon_footprint_100g": "Data unavailable",
                "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                "recycling_instructions": "Data unavailable",
                "reusability": "Data unavailable",
                "repairability": "Data unavailable",
                "packaging_recycling": "Data unavailable",
            },
        }

    product_data = response_data.get("product")
    if not isinstance(product_data, dict):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "malformed_response",
            "message": "Product payload missing or malformed in Open Products Facts response.",
            "product_name": "Data unavailable",
            "brand": "Data unavailable",
            "category": "Data unavailable",
            "packaging": "Data unavailable",
            "materials": "Data unavailable",
            "recycling_information": "Data unavailable",
            "reuse_information": "Data unavailable",
            "repairability": "Data unavailable",
            "carbon_footprint": "Data unavailable",
            "lifecycle_information": "Data unavailable",
            "environmental_data": {
                "ecoscore_grade": "Data unavailable",
                "ecoscore_score": "Data unavailable",
                "environment_impact_level": "Data unavailable",
                "carbon_footprint_100g": "Data unavailable",
                "carbon_footprint_from_known_ingredients_100g": "Data unavailable",
                "recycling_instructions": "Data unavailable",
                "reusability": "Data unavailable",
                "repairability": "Data unavailable",
                "packaging_recycling": "Data unavailable",
            },
        }

    eco_score_data = product_data.get("ecoscore_data") if isinstance(product_data.get("ecoscore_data"), dict) else {}

    normalized = {
        "barcode": _value_or_unavailable(product_data.get("code")) if product_data.get("code") else clean_barcode,
        "status": "success",
        "product_name": _first_available(
            product_data.get("product_name"),
            product_data.get("product_name_en"),
            product_data.get("product_name_fr"),
            product_data.get("generic_name"),
        ),
        "brand": _value_or_unavailable(product_data.get("brands")),
        "category": _value_or_unavailable(
            _first_available(
                product_data.get("categories"),
                product_data.get("category"),
                product_data.get("main_category"),
            )
        ),
        "packaging": _value_or_unavailable(
            _first_available(
                product_data.get("packaging"),
                product_data.get("packaging_text"),
                product_data.get("packaging_tags"),
            )
        ),
        "materials": _value_or_unavailable(
            _first_available(
                product_data.get("packaging_materials"),
                product_data.get("materials"),
                product_data.get("material"),
                product_data.get("packaging_materials_tags"),
            )
        ),
        "recycling_information": _value_or_unavailable(
            _first_available(
                product_data.get("recycling_instructions"),
                product_data.get("recycling"),
                product_data.get("recyclability"),
                product_data.get("recycling_instructions_fr"),
            )
        ),
        "reuse_information": _value_or_unavailable(
            _first_available(
                product_data.get("reuse"),
                product_data.get("reusability"),
                product_data.get("reuse_instructions"),
                product_data.get("second_life"),
            )
        ),
        "repairability": _value_or_unavailable(
            _first_available(
                product_data.get("repairability"),
                product_data.get("repairability_score"),
                product_data.get("repairability_index"),
            )
        ),
        "carbon_footprint": _value_or_unavailable(
            _first_available(
                product_data.get("carbon_footprint_100g"),
                product_data.get("carbon_footprint"),
                product_data.get("carbon_footprint_from_known_ingredients_100g"),
            )
        ),
        "lifecycle_information": _value_or_unavailable(
            _first_available(
                product_data.get("lifecycle"),
                product_data.get("life_cycle"),
                product_data.get("lca"),
                product_data.get("environmental_impact"),
            )
        ),
        "environmental_data": {
            "ecoscore_grade": _value_or_unavailable(product_data.get("ecoscore_grade")),
            "ecoscore_score": _value_or_unavailable(product_data.get("ecoscore_score")),
            "environment_impact_level": _value_or_unavailable(product_data.get("environment_impact_level")),
            "carbon_footprint_100g": _value_or_unavailable(product_data.get("carbon_footprint_100g")),
            "carbon_footprint_from_known_ingredients_100g": _value_or_unavailable(
                product_data.get("carbon_footprint_from_known_ingredients_100g")
            ),
            "recycling_instructions": _value_or_unavailable(product_data.get("recycling_instructions")),
            "reusability": _value_or_unavailable(product_data.get("reusability")),
            "repairability": _value_or_unavailable(product_data.get("repairability")),
            "packaging_recycling": _value_or_unavailable(product_data.get("packaging_recycling")),
            "ecoscore_data": eco_score_data if eco_score_data else "Data unavailable",
        },
    }

    return normalized
