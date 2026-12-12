"""Service stubs for future third-party product lookup integration.

This file intentionally does not connect to any external API yet. It defines the
expected request/response contract based on the public Open Food Facts and Open
Products Facts APIs that were inspected earlier.

Examples currently validated from the published APIs:
- https://world.openfoodfacts.org/cgi/search.pl?search_terms=milk&search_simple=1&action=process&json=1
- https://world.openproductsfacts.org/api/v2/search?search_terms=soap&fields=product_name%2Cbrands%2Ccode%2Ccategories%2Cimage_url&sort_by=unique_scans_n&page_size=20

Public responses use a top-level object with:
{
  "count": <int>,
  "page": <int>,
  "page_count": <int>,
  "page_size": <int>,
  "products": [ ... ]
}
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class ExternalProductService:
    """Placeholder service for future external product database lookups.

    This is intentionally a stub and will raise NotImplementedError until the
    live integration is added. The goal is to document the contract so the
    actual API implementation matches the real published endpoints.
    """

    OPEN_FOOD_FACTS_BASE_URL = "https://world.openfoodfacts.org"
    OPEN_PRODUCTS_FACTS_BASE_URL = "https://world.openproductsfacts.org"

    @staticmethod
    def build_search_payload(
        query: str,
        page: int = 1,
        page_size: int = 20,
        products: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Return the normalized structure used by the app for API results."""
        normalized_products = products or []
        return {
            "count": len(normalized_products),
            "page": page,
            "page_count": max(1, (len(normalized_products) + page_size - 1) // page_size),
            "page_size": page_size,
            "products": normalized_products,
        }

    @staticmethod
    def normalize_product(raw_product: Dict[str, Any]) -> Dict[str, Any]:
        """Map raw public API fields to the internal application structure."""
        product_name = (
            raw_product.get("product_name")
            or raw_product.get("product_name_en")
            or raw_product.get("product_name_fr")
            or "Unknown product"
        )

        return {
            "code": raw_product.get("code") or "",
            "product_name": product_name,
            "brand": raw_product.get("brands") or "",
            "category": raw_product.get("categories") or "",
            "image_url": raw_product.get("image_url") or raw_product.get("image_front_url") or "",
            "source": raw_product.get("source", "external"),
            "raw": raw_product,
        }

    def search_food_products(self, query: str, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """Search Open Food Facts using the official public pattern.

        Real endpoint shape for later implementation:
        https://world.openfoodfacts.org/cgi/search.pl?search_terms=<QUERY>&search_simple=1&action=process&json=1
        or
        https://world.openfoodfacts.org/api/v2/search?search_terms=<QUERY>&fields=product_name,brands,code,categories,image_url&sort_by=unique_scans_n&page_size=<N>
        """
        if not query or not query.strip():
            return self.build_search_payload(query="", page=page, page_size=page_size, products=[])

        raise NotImplementedError(
            "Open Food Facts integration is not implemented yet. "
            "This stub is waiting for the actual API call and response mapping."
        )

    def search_household_products(self, query: str, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """Search Open Products Facts using the official public pattern.

        Real endpoint shape for later implementation:
        https://world.openproductsfacts.org/cgi/search.pl?search_terms=<QUERY>&search_simple=1&action=process&json=1
        or
        https://world.openproductsfacts.org/api/v2/search?search_terms=<QUERY>&fields=product_name,brands,code,categories,image_url&sort_by=unique_scans_n&page_size=<N>
        """
        if not query or not query.strip():
            return self.build_search_payload(query="", page=page, page_size=page_size, products=[])

        raise NotImplementedError(
            "Open Products Facts integration is not implemented yet. "
            "This stub is waiting for the actual API call and response mapping."
        )

    def get_product_by_barcode(self, barcode: str) -> Optional[Dict[str, Any]]:
        """Fetch a single product by barcode from the external service.

        This is intentionally incomplete until the actual API is connected.
        """
        if not barcode or not barcode.strip():
            return None

        raise NotImplementedError(
            "Barcode lookup against the public product database is not implemented yet."
        )


external_product_service = ExternalProductService()
