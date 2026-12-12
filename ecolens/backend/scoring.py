"""Rule-based environmental scoring for EcoLens.

This is an educational, transparent prototype. The values used by the app are
estimates and are not official environmental certifications.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScoreBreakdown:
    base_score: int
    recyclability_adjustment: int
    packaging_adjustment: int
    plastic_usage_adjustment: int
    carbon_footprint_adjustment: int
    final_score: int


def _contains_any(text: str, keywords: list[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def score_recyclability(recyclable: bool, recyclability_percentage: float) -> int:
    if not recyclable:
        return -15

    return min(15, max(0, round(recyclability_percentage / 6)))


def score_packaging_material(packaging_material: str) -> int:
    material = packaging_material.lower().strip()

    if _contains_any(material, ["refill", "reusable"]):
        return 12
    if _contains_any(material, ["molded fiber", "fiber", "paper", "cardboard", "compostable"]):
        if _contains_any(material, ["plastic"]):
            return 2
        return 8
    if _contains_any(material, ["glass", "aluminum", "metal"]):
        return 7
    if _contains_any(material, ["recycled plastic"]):
        return 4
    if _contains_any(material, ["mixed", "inner pouch", "plastic wrapper", "plastic tube"]):
        return -8
    if _contains_any(material, ["single-use pet", "pet plastic", "plastic bottle", "plastic"]):
        return -10

    return 0


def score_plastic_usage(plastic_usage: float) -> int:
    if plastic_usage <= 5:
        return 0
    if plastic_usage <= 10:
        return -3
    if plastic_usage <= 20:
        return -8
    if plastic_usage <= 30:
        return -12
    if plastic_usage <= 40:
        return -16
    return -20


def score_carbon_footprint(estimated_carbon_footprint: float) -> int:
    if estimated_carbon_footprint <= 1:
        return 0
    if estimated_carbon_footprint <= 1.5:
        return -2
    if estimated_carbon_footprint <= 2.5:
        return -6
    if estimated_carbon_footprint <= 3.5:
        return -10
    if estimated_carbon_footprint <= 4.5:
        return -14
    return -18


def rating_from_score(score: int) -> str:
    if score >= 90:
        return "A+"
    if score >= 80:
        return "A"
    if score >= 70:
        return "B"
    if score >= 60:
        return "C"
    if score >= 50:
        return "D"
    return "E"


def calculate_environmental_assessment(product) -> dict[str, object]:
    recyclability_adjustment = score_recyclability(product.recyclable, product.recyclability_percentage)
    packaging_adjustment = score_packaging_material(product.packaging_material)
    plastic_usage_adjustment = score_plastic_usage(product.plastic_usage)
    carbon_footprint_adjustment = score_carbon_footprint(product.estimated_carbon_footprint)

    raw_score = 100
    raw_score += recyclability_adjustment
    raw_score += packaging_adjustment
    raw_score += plastic_usage_adjustment
    raw_score += carbon_footprint_adjustment

    final_score = max(0, min(100, round(raw_score)))

    breakdown = ScoreBreakdown(
        base_score=100,
        recyclability_adjustment=recyclability_adjustment,
        packaging_adjustment=packaging_adjustment,
        plastic_usage_adjustment=plastic_usage_adjustment,
        carbon_footprint_adjustment=carbon_footprint_adjustment,
        final_score=final_score,
    )

    return {
        "score": final_score,
        "eco_rating": rating_from_score(final_score),
        "breakdown": breakdown.__dict__,
    }
