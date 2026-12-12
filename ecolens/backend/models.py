"""Shared database models for EcoLens."""

from __future__ import annotations

import json

from flask_sqlalchemy import SQLAlchemy

from scoring import calculate_environmental_assessment


db = SQLAlchemy()


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    barcode = db.Column(db.String(64), unique=True, nullable=False)
    product_name = db.Column(db.String(120), nullable=False)
    brand = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(120), nullable=False)
    packaging_material = db.Column(db.String(120), nullable=False)
    recyclable = db.Column(db.Boolean, nullable=True)
    recyclability_percentage = db.Column(db.Float, nullable=True)
    estimated_carbon_footprint = db.Column(db.Float, nullable=True)
    plastic_usage = db.Column(db.Float, nullable=True)
    environmental_score = db.Column(db.Float, nullable=True)
    eco_rating = db.Column(db.String(10), nullable=True)
    description = db.Column(db.Text, nullable=True)
    greener_alternative = db.Column(db.Text, nullable=True)
    data_source = db.Column(db.String(50), nullable=True)
    external_product_id = db.Column(db.String(128), nullable=True)
    external_last_updated = db.Column(db.String(64), nullable=True)
    external_environmental_data = db.Column(db.Text, nullable=True)

    def to_dict(self):
        if self.data_source in ("openfoodfacts", "openproductsfacts"):
            environmental_data = {}
            if self.external_environmental_data:
                try:
                    parsed_data = json.loads(self.external_environmental_data)
                    if isinstance(parsed_data, dict):
                        environmental_data = parsed_data
                except (TypeError, json.JSONDecodeError):
                    environmental_data = {}

            if self.data_source == "openfoodfacts":
                eco_score_grade = environmental_data.get("eco_score_grade") or environmental_data.get("ecoscore_grade")
                eco_score_score = environmental_data.get("eco_score_score") or environmental_data.get("ecoscore_score")

                return {
                    "id": self.id,
                    "barcode": self.barcode,
                    "product_name": self.product_name,
                    "brand": self.brand,
                    "category": self.category,
                    "packaging_material": self.packaging_material,
                    "recyclable": self.recyclable,
                    "recyclability_percentage": self.recyclability_percentage,
                    "estimated_carbon_footprint": self.estimated_carbon_footprint,
                    "plastic_usage": self.plastic_usage,
                    "environmental_score": eco_score_score if eco_score_score is not None else None,
                    "eco_rating": eco_score_grade if eco_score_grade else "Data unavailable",
                    "score_breakdown": {},
                    "description": self.description,
                    "greener_alternative": self.greener_alternative,
                    "data_source": self.data_source,
                    "external_product_id": self.external_product_id,
                    "external_last_updated": self.external_last_updated,
                    "environmental_data": environmental_data,
                    "environmental_note": "Source: Open Food Facts" if eco_score_grade else "Environmental score unavailable",
                    "environmental_source": "Open Food Facts",
                }

            return {
                "id": self.id,
                "barcode": self.barcode,
                "product_name": self.product_name,
                "brand": self.brand,
                "category": self.category,
                "packaging_material": self.packaging_material,
                "recyclable": self.recyclable,
                "recyclability_percentage": self.recyclability_percentage,
                "estimated_carbon_footprint": self.estimated_carbon_footprint,
                "plastic_usage": self.plastic_usage,
                "environmental_score": None,
                "eco_rating": "Data unavailable",
                "score_breakdown": {},
                "description": self.description,
                "greener_alternative": self.greener_alternative,
                "data_source": self.data_source,
                "external_product_id": self.external_product_id,
                "external_last_updated": self.external_last_updated,
                "environmental_data": environmental_data,
                "environmental_note": "Not enough environmental data to calculate a reliable score.",
                "environmental_source": "Open Products Facts",
            }

        if (
            self.recyclability_percentage is None
            and self.plastic_usage is None
            and self.estimated_carbon_footprint is None
            and self.environmental_score is None
        ):
            return {
                "id": self.id,
                "barcode": self.barcode,
                "product_name": self.product_name,
                "brand": self.brand,
                "category": self.category,
                "packaging_material": self.packaging_material,
                "recyclable": self.recyclable,
                "recyclability_percentage": self.recyclability_percentage,
                "estimated_carbon_footprint": self.estimated_carbon_footprint,
                "plastic_usage": self.plastic_usage,
                "environmental_score": None,
                "eco_rating": "Data unavailable",
                "score_breakdown": {},
                "description": self.description,
                "greener_alternative": self.greener_alternative,
                "data_source": self.data_source,
                "external_product_id": self.external_product_id,
                "external_last_updated": self.external_last_updated,
                "environmental_data": {},
                "environmental_note": "Calculated with EcoLens demo scoring.",
                "environmental_source": "EcoLens demo scoring",
            }

        assessment = calculate_environmental_assessment(self)

        return {
            "id": self.id,
            "barcode": self.barcode,
            "product_name": self.product_name,
            "brand": self.brand,
            "category": self.category,
            "packaging_material": self.packaging_material,
            "recyclable": self.recyclable,
            "recyclability_percentage": self.recyclability_percentage,
            "estimated_carbon_footprint": self.estimated_carbon_footprint,
            "plastic_usage": self.plastic_usage,
            "environmental_score": assessment["score"] if self.environmental_score is None else self.environmental_score,
            "eco_rating": assessment["eco_rating"] if self.eco_rating in (None, "Data unavailable") else self.eco_rating,
            "score_breakdown": assessment["breakdown"],
            "description": self.description,
            "greener_alternative": self.greener_alternative,
            "data_source": self.data_source,
            "external_product_id": self.external_product_id,
            "external_last_updated": self.external_last_updated,
            "environmental_data": {},
            "environmental_note": "Calculated with EcoLens demo scoring.",
            "environmental_source": "EcoLens demo scoring",
        }
