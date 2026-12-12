"""Open Food Facts product lookup service.

This module queries the official Open Food Facts API using a barcode and returns
standardized product information. Missing values are kept as None to avoid
inventing data.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict
from urllib import error, request
from urllib.parse import quote

from services.barcode_utils import is_valid_barcode, normalize_barcode

API_BASE_URL = "https://world.openfoodfacts.org"
API_PRODUCT_URL = f"{API_BASE_URL}/api/v3/product/{{barcode}}?product_type=all"
USER_AGENT = "EcoLens/1.0 (https://example.com; hello@example.com)"


def _normalize_optional(value: Any) -> Any:
    """Convert empty values to None so missing data is not invented."""
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned or None
    return value


def _clean_taxonomy_value(value: Any) -> Any:
    """Coerce OFF taxonomy tags and raw placeholders into readable strings or None."""
    if value is None:
        return None
    if isinstance(value, (list, tuple, set)):
        cleaned = []
        for item in value:
            normalized = _clean_taxonomy_value(item)
            if normalized is not None:
                cleaned.append(normalized)
        return cleaned or None
    if isinstance(value, dict):
        for key in ("label", "name", "text", "value"):
            if key in value:
                return _clean_taxonomy_value(value[key])
        return None
    text = str(value).strip()
    if not text:
        return None
    if "," in text or ";" in text:
        parts = []
        for segment in re.split(r"[,;]", text):
            segment_clean = _clean_taxonomy_value(segment)
            if segment_clean is None:
                continue
            if isinstance(segment_clean, list):
                parts.extend(segment_clean)
            else:
                parts.append(segment_clean)
        return parts or None
    lowered = text.lower()
    if lowered in {"unknown", "null", "none", "n/a", "na", "test", ""}:
        return None
    if re.match(r"^[a-z]{2}:", lowered):
        text = text.split(":", 1)[1].strip()
    if "packaging_text_" in lowered or "test" in lowered and "202" in lowered:
        return None
    if "unknown" in lowered and len(text) <= 20:
        return None
    text = re.sub(r"[_-]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return None
    return text


def _clean_quantity(value: Any) -> Any:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    text = re.sub(r"\s+e$", "", text, flags=re.IGNORECASE)
    if text.lower() in {"unknown", "null", "none", "n/a"}:
        return None
    return text


def _clean_recycling_value(value: Any) -> Any:
    cleaned = _clean_taxonomy_value(value)
    if cleaned is None:
        return None
    if isinstance(cleaned, list):
        readable = []
        for item in cleaned:
            label = str(item).strip()
            if not label:
                continue
            label = re.sub(r"^[a-z]{2}:", "", label, flags=re.IGNORECASE)
            label = label.replace("-in-", " ").replace("-", " ")
            label = re.sub(r"\s+", " ", label).strip()
            if label.lower() in {"unknown", "none", "null"}:
                continue
            readable.append(label.title())
        return readable or None
    label = str(cleaned).strip()
    if label.lower() in {"unknown", "none", "null"}:
        return None
    label = re.sub(r"^[a-z]{2}:", "", label, flags=re.IGNORECASE)
    label = label.replace("-in-", " ").replace("-", " ")
    return re.sub(r"\s+", " ", label).strip() or None


def _is_known_material(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, (list, tuple, set)):
        return any(_is_known_material(item) for item in value)
    text = str(value).strip()
    if not text:
        return False
    lowered = text.lower()
    if lowered in {"unknown", "null", "none", "n/a", "na", "test", "201.19"}:
        return False
    if re.fullmatch(r"\d+(?:\.\d+)?", text):
        return False
    if "packaging_text_" in lowered:
        return False
    if "test" in lowered and "202" in lowered:
        return False
    return True


def _extract_product_name(product_data: Dict[str, Any]) -> Any:
    return (
        _normalize_optional(product_data.get("product_name"))
        or _normalize_optional(product_data.get("product_name_en"))
        or _normalize_optional(product_data.get("product_name_fr"))
        or _normalize_optional(product_data.get("generic_name"))
        or _normalize_optional(product_data.get("brands"))
        or None
    )


def _extract_ingredients(product_data: Dict[str, Any]) -> Any:
    value = (
        _normalize_optional(product_data.get("ingredients_text"))
        or _normalize_optional(product_data.get("ingredients_text_en"))
        or _normalize_optional(product_data.get("ingredients_text_fr"))
        or _normalize_optional(product_data.get("ingredients"))
    )
    return value


def _extract_product_image(product_data: Dict[str, Any]) -> Any:
    image = (
        _normalize_optional(product_data.get("image_url"))
        or _normalize_optional(product_data.get("image_front_url"))
        or _normalize_optional(product_data.get("image_ingredients_url"))
        or _normalize_optional(product_data.get("image_nutrition_url"))
        or _normalize_optional(product_data.get("selected_images", {}).get("front", {}).get("display", {}).get("fr"))
    )
    return image


def _safe_join(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned or None
    if isinstance(value, (list, tuple, set)):
        cleaned = [str(item).strip() for item in value if str(item).strip()]
        return ", ".join(cleaned) if cleaned else None
    if isinstance(value, dict):
        for key in ("label", "name", "text", "value"):
            if key in value and value[key] not in (None, ""):
                return _safe_join(value[key])
        return None
    return str(value)


def _first_present(*values: Any) -> Any:
    for value in values:
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        if isinstance(value, (list, tuple, set)) and not value:
            continue
        if isinstance(value, dict):
            if not value:
                continue
            nested = _first_present(*value.values())
            if nested is not None:
                return nested
            continue
        return value
    return None


def _extract_environmental_score_details(product_data: Dict[str, Any]) -> Dict[str, Any]:
    environmental_section = product_data.get("environmental_score")
    score = None
    score_grade = None
    score_data = None
    carbon_info = None
    recycling_info = None

    if isinstance(environmental_section, dict):
        score = _first_present(
            environmental_section.get("score"),
            environmental_section.get("value"),
        )
        score_grade = _first_present(
            environmental_section.get("grade"),
            environmental_section.get("rating"),
        )
        score_data = _first_present(
            environmental_section.get("data"),
            environmental_section.get("details"),
        )
        carbon_info = _first_present(
            environmental_section.get("carbon_footprint_100g"),
            environmental_section.get("carbon_footprint"),
        )
        recycling_info = _first_present(
            environmental_section.get("recycling"),
            environmental_section.get("recycling_instructions"),
        )

    score = _first_present(
        score,
        product_data.get("environmental_score_score"),
        product_data.get("ecoscore_score"),
        product_data.get("environmental_score"),
    )
    score_grade = _first_present(
        score_grade,
        product_data.get("environmental_score_grade"),
        product_data.get("ecoscore_grade"),
    )
    score_data = _first_present(
        score_data,
        product_data.get("environmental_score_data"),
        product_data.get("ecoscore_data"),
    )
    carbon_info = _first_present(
        carbon_info,
        product_data.get("environmental_score_carbon_footprint_100g"),
        product_data.get("carbon_footprint_100g"),
        product_data.get("carbon_footprint_from_known_ingredients_100g"),
    )
    recycling_info = _first_present(
        recycling_info,
        product_data.get("recycling_instructions"),
        product_data.get("recycling"),
        product_data.get("packaging_recycling"),
        product_data.get("packaging_recycling_tags"),
        product_data.get("recycling_information"),
    )

    if isinstance(score_grade, str) and score_grade.lower() in {"unknown", "null", "none", "n/a"}:
        score_grade = None
    if isinstance(score, str) and score.lower() in {"unknown", "null", "none", "n/a"}:
        score = None
    if isinstance(carbon_info, str) and carbon_info.lower() in {"unknown", "null", "none", "n/a"}:
        carbon_info = None
    if isinstance(recycling_info, str) and recycling_info.lower() in {"unknown", "null", "none", "n/a"}:
        recycling_info = None

    return {
        "score": _normalize_optional(score),
        "score_grade": _normalize_optional(score_grade),
        "score_data": _normalize_optional(score_data),
        "carbon_info": _normalize_optional(carbon_info),
        "recycling": _clean_recycling_value(recycling_info),
    }


def _extract_packaging_details(product_data: Dict[str, Any]) -> Dict[str, Any]:
    packaging_material = _safe_join(
        _first_present(
            product_data.get("packaging_materials"),
            product_data.get("packagings_materials"),
            product_data.get("packagings_materials_main"),
            product_data.get("packaging_materials_tags"),
            product_data.get("packaging_material"),
        )
    )
    if packaging_material and not _is_known_material(packaging_material):
        packaging_material = None

    packaging_value = _safe_join(
        _first_present(
            product_data.get("packaging_text"),
            product_data.get("packaging"),
            product_data.get("packaging_old"),
            product_data.get("packagings"),
            product_data.get("packaging_tags"),
        )
    )
    if isinstance(packaging_value, str):
        lowered = packaging_value.lower()
        if "packaging_text_" in lowered or ("test" in lowered and "202" in lowered):
            packaging_value = None

    recycling_value = _clean_recycling_value(
        _first_present(
            product_data.get("recycling_instructions"),
            product_data.get("recycling"),
            product_data.get("packaging_recycling"),
            product_data.get("packaging_recycling_tags"),
            product_data.get("recycling_information"),
        )
    )

    quantity_value = _clean_quantity(
        _first_present(
            product_data.get("quantity"),
            product_data.get("net_weight"),
            product_data.get("serving_size"),
        )
    )

    return {
        "packaging": _clean_taxonomy_value(packaging_value),
        "packaging_material": _clean_taxonomy_value(packaging_material),
        "recycling": recycling_value,
        "quantity": quantity_value,
    }


def _extract_environmental_data(product_data: Dict[str, Any]) -> Dict[str, Any]:
    environmental_details = _extract_environmental_score_details(product_data)
    packaging_details = _extract_packaging_details(product_data)

    eco_score_grade = _first_present(
        product_data.get("ecoscore_grade"),
        product_data.get("environmental_score_grade"),
        environmental_details.get("score_grade"),
    )
    if isinstance(eco_score_grade, str) and eco_score_grade.lower() in {"unknown", "null", "none", "n/a"}:
        eco_score_grade = None

    eco_score_score = _first_present(
        product_data.get("ecoscore_score"),
        product_data.get("environmental_score_score"),
        environmental_details.get("score"),
    )
    if isinstance(eco_score_score, str) and eco_score_score.lower() in {"unknown", "null", "none", "n/a"}:
        eco_score_score = None

    environmental_data = {
        "eco_score_grade": _normalize_optional(eco_score_grade),
        "eco_score_score": _normalize_optional(eco_score_score),
        "environment_impact_level": _normalize_optional(
            _first_present(
                product_data.get("environment_impact_level"),
                product_data.get("environmental_impact_level"),
            )
        ),
        "carbon_footprint_100g": _normalize_optional(
            _first_present(
                product_data.get("carbon_footprint_100g"),
                product_data.get("carbon_footprint_from_known_ingredients_100g"),
                environmental_details.get("carbon_info"),
            )
        ),
        "carbon_footprint_from_known_ingredients_100g": _normalize_optional(
            _first_present(
                product_data.get("carbon_footprint_from_known_ingredients_100g"),
                product_data.get("carbon_footprint_100g"),
                environmental_details.get("carbon_info"),
            )
        ),
        "labels": _normalize_optional(product_data.get("labels")),
        "origins": _normalize_optional(product_data.get("origins")),
        "manufacturing_places": _normalize_optional(product_data.get("manufacturing_places")),
        "packaging": _clean_taxonomy_value(packaging_details.get("packaging")),
        "packaging_material": _clean_taxonomy_value(packaging_details.get("packaging_material")),
        "recycling": _clean_recycling_value(packaging_details.get("recycling") or environmental_details.get("recycling")),
    }
    return environmental_data


def lookup_openfoodfacts_product(barcode: str) -> Dict[str, Any]:
    """Look up a product using its barcode and return normalized data.

    Returns a dictionary with either a successful product payload or an error
    payload with a clear status and message.
    """
    clean_barcode = normalize_barcode(barcode)

    if not _is_valid_barcode(clean_barcode):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "invalid_barcode",
            "message": "Invalid barcode format.",
            "product_name": None,
            "brand": None,
            "categories": None,
            "quantity": None,
            "packaging": None,
            "packaging_materials": None,
            "ingredients": None,
            "labels": None,
            "countries": None,
            "product_image": None,
            "environmental_data": {
                "eco_score_grade": None,
                "eco_score_score": None,
                "environment_impact_level": None,
                "carbon_footprint_100g": None,
                "carbon_footprint_from_known_ingredients_100g": None,
                "labels": None,
                "origins": None,
                "manufacturing_places": None,
            },
        }

    requested_url = API_PRODUCT_URL.format(barcode=quote(clean_barcode, safe=""))
    product_type = "all"

    try:
        req = request.Request(
            requested_url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
        )
        with request.urlopen(req, timeout=15) as response:
            payload = response.read()
            redirected = response.geturl() != requested_url
            http_status = getattr(response, "status", None)
            final_url = response.geturl()

    except error.HTTPError as exc:
        if exc.code == 404:
            return {
                "barcode": clean_barcode,
                "status": "error",
                "error": "product_not_found",
                "message": "Product not found in available product databases.",
                "product_name": None,
                "brand": None,
                "categories": None,
                "quantity": None,
                "packaging": None,
                "packaging_materials": None,
                "ingredients": None,
                "labels": None,
                "countries": None,
                "product_image": None,
                "environmental_data": {
                    "eco_score_grade": None,
                    "eco_score_score": None,
                    "environment_impact_level": None,
                    "carbon_footprint_100g": None,
                    "carbon_footprint_from_known_ingredients_100g": None,
                    "labels": None,
                    "origins": None,
                    "manufacturing_places": None,
                },
            }

        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "api_unavailable",
            "message": "Product service temporarily unavailable. Please try again.",
            "product_name": None,
            "brand": None,
            "categories": None,
            "quantity": None,
            "packaging": None,
            "packaging_materials": None,
            "ingredients": None,
            "labels": None,
            "countries": None,
            "product_image": None,
            "environmental_data": {
                "eco_score_grade": None,
                "eco_score_score": None,
                "environment_impact_level": None,
                "carbon_footprint_100g": None,
                "carbon_footprint_from_known_ingredients_100g": None,
                "labels": None,
                "origins": None,
                "manufacturing_places": None,
            },
        }

    except (TimeoutError, error.URLError):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "api_unavailable",
            "message": "Product service temporarily unavailable. Please try again.",
            "product_name": None,
            "brand": None,
            "categories": None,
            "quantity": None,
            "packaging": None,
            "packaging_materials": None,
            "ingredients": None,
            "labels": None,
            "countries": None,
            "product_image": None,
            "environmental_data": {
                "eco_score_grade": None,
                "eco_score_score": None,
                "environment_impact_level": None,
                "carbon_footprint_100g": None,
                "carbon_footprint_from_known_ingredients_100g": None,
                "labels": None,
                "origins": None,
                "manufacturing_places": None,
            },
        }

    try:
        response_data = json.loads(payload.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, json.JSONDecodeError):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "api_unavailable",
            "message": "Product service temporarily unavailable. Please try again.",
            "product_name": None,
            "brand": None,
            "categories": None,
            "quantity": None,
            "packaging": None,
            "packaging_materials": None,
            "ingredients": None,
            "labels": None,
            "countries": None,
            "product_image": None,
            "environmental_data": {
                "eco_score_grade": None,
                "eco_score_score": None,
                "environment_impact_level": None,
                "carbon_footprint_100g": None,
                "carbon_footprint_from_known_ingredients_100g": None,
                "labels": None,
                "origins": None,
                "manufacturing_places": None,
            },
        }

    status_value = response_data.get("status")
    status_verbose = response_data.get("status_verbose")

    if status_value == 0 or status_value == "0" or str(status_verbose).lower() == "product not found":
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "product_not_found",
            "message": "Product not found in available product databases.",
            "product_name": None,
            "brand": None,
            "categories": None,
            "quantity": None,
            "packaging": None,
            "packaging_materials": None,
            "ingredients": None,
            "labels": None,
            "countries": None,
            "product_image": None,
            "environmental_data": {
                "eco_score_grade": None,
                "eco_score_score": None,
                "environment_impact_level": None,
                "carbon_footprint_100g": None,
                "carbon_footprint_from_known_ingredients_100g": None,
                "labels": None,
                "origins": None,
                "manufacturing_places": None,
            },
        }

    if status_value not in (1, "1", "success"):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "api_unavailable",
            "message": "Product service temporarily unavailable. Please try again.",
            "product_name": None,
            "brand": None,
            "categories": None,
            "quantity": None,
            "packaging": None,
            "packaging_materials": None,
            "ingredients": None,
            "labels": None,
            "countries": None,
            "product_image": None,
            "environmental_data": {
                "eco_score_grade": None,
                "eco_score_score": None,
                "environment_impact_level": None,
                "carbon_footprint_100g": None,
                "carbon_footprint_from_known_ingredients_100g": None,
                "labels": None,
                "origins": None,
                "manufacturing_places": None,
            },
        }

    product_data = response_data.get("product")
    if not isinstance(product_data, dict):
        return {
            "barcode": clean_barcode,
            "status": "error",
            "error": "api_unavailable",
            "message": "Product service temporarily unavailable. Please try again.",
            "product_name": None,
            "brand": None,
            "categories": None,
            "quantity": None,
            "packaging": None,
            "packaging_materials": None,
            "ingredients": None,
            "labels": None,
            "countries": None,
            "product_image": None,
            "environmental_data": {
                "eco_score_grade": None,
                "eco_score_score": None,
                "environment_impact_level": None,
                "carbon_footprint_100g": None,
                "carbon_footprint_from_known_ingredients_100g": None,
                "labels": None,
                "origins": None,
                "manufacturing_places": None,
            },
        }

    normalized_product = {
        "barcode": _normalize_optional(product_data.get("code")) or clean_barcode,
        "status": "success",
        "product_name": _extract_product_name(product_data),
        "brand": _normalize_optional(product_data.get("brands")),
        "categories": _clean_taxonomy_value(product_data.get("categories")),
        "quantity": _normalize_optional(product_data.get("quantity")),
        "packaging": _normalize_optional(product_data.get("packaging")),
        "packaging_materials": _normalize_optional(product_data.get("packaging_materials")),
        "ingredients": _extract_ingredients(product_data),
        "labels": _clean_taxonomy_value(product_data.get("labels")),
        "countries": _normalize_optional(product_data.get("countries")),
        "product_image": _extract_product_image(product_data),
        "environmental_data": _extract_environmental_data(product_data),
    }

    packaging_details = _extract_packaging_details(product_data)
    environmental_score_details = _extract_environmental_score_details(product_data)
    environmental_score_details["recycling"] = _clean_recycling_value(environmental_score_details.get("recycling"))

    normalized_product["packaging"] = packaging_details["packaging"]
    normalized_product["packaging_material"] = packaging_details["packaging_material"]
    normalized_product["recycling"] = packaging_details["recycling"]
    normalized_product["quantity"] = packaging_details["quantity"]

    normalized_product["environmental_data"] = {
        **normalized_product["environmental_data"],
        **environmental_score_details,
    }

    return normalized_product


def _is_valid_barcode(barcode: str) -> bool:
    """Accept only realistic numeric barcodes for Open Food Facts lookups."""
    return is_valid_barcode(barcode)
