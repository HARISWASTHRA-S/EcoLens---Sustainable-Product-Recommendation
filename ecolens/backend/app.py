import os
import sqlite3

from flask import Flask, jsonify, request
from flask_cors import CORS
from sqlalchemy import func, or_  # noqa: F401
from scoring import calculate_environmental_assessment
from models import Product, db
from services.openfoodfacts_service import lookup_openfoodfacts_product
from services.openproductsfacts_service import lookup_openproductsfacts_product
from services.product_service import lookup_product_by_barcode

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(os.path.dirname(__file__), "ecolens.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

CORS(
    app,
    resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}},
    supports_credentials=True,
    methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
db.init_app(app)


def get_sqlite_path():
    db_uri = app.config["SQLALCHEMY_DATABASE_URI"]
    if db_uri.startswith("sqlite:///"):
        relative_path = db_uri.replace("sqlite:///", "", 1)
        if os.path.isabs(relative_path):
            return relative_path
        return os.path.join(os.path.dirname(__file__), relative_path)
    return os.path.join(os.path.dirname(__file__), "ecolens.db")


def ensure_product_schema():
    db_path = get_sqlite_path()
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='product'")
        if cursor.fetchone() is None:
            return

        columns = [row[1] for row in cursor.execute("PRAGMA table_info(product)").fetchall()]

        for column_name, column_type in {
            "data_source": "TEXT",
            "external_product_id": "TEXT",
            "external_last_updated": "TEXT",
            "external_environmental_data": "TEXT",
        }.items():
            if column_name not in columns:
                cursor.execute(f"ALTER TABLE product ADD COLUMN {column_name} {column_type}")

        # If older tables still force NOT NULL on fields that must accept missing values,
        # rebuild the table while preserving the original fields.
        table_info = cursor.execute("PRAGMA table_info(product)").fetchall()
        for column in table_info:
            if column[1] in {
                "recyclable",
                "recyclability_percentage",
                "estimated_carbon_footprint",
                "plastic_usage",
                "environmental_score",
                "eco_rating",
                "description",
                "greener_alternative",
            } and column[3] == 1:
                cursor.execute(
                    "CREATE TABLE product_new (id INTEGER PRIMARY KEY, barcode VARCHAR(64) UNIQUE NOT NULL, product_name VARCHAR(120) NOT NULL, brand VARCHAR(120) NOT NULL, category VARCHAR(120) NOT NULL, packaging_material VARCHAR(120) NOT NULL, recyclable BOOLEAN, recyclability_percentage FLOAT, estimated_carbon_footprint FLOAT, plastic_usage FLOAT, environmental_score FLOAT, eco_rating VARCHAR(10), description TEXT, greener_alternative TEXT, data_source VARCHAR(50), external_product_id VARCHAR(128), external_last_updated VARCHAR(64), external_environmental_data TEXT)"
                )
                cursor.execute(
                    "INSERT INTO product_new (id, barcode, product_name, brand, category, packaging_material, recyclable, recyclability_percentage, estimated_carbon_footprint, plastic_usage, environmental_score, eco_rating, description, greener_alternative, data_source, external_product_id, external_last_updated, external_environmental_data) SELECT id, barcode, product_name, brand, category, packaging_material, recyclable, recyclability_percentage, estimated_carbon_footprint, plastic_usage, environmental_score, eco_rating, description, greener_alternative, data_source, external_product_id, external_last_updated, external_environmental_data FROM product"
                )
                cursor.execute("DROP TABLE product")
                cursor.execute("ALTER TABLE product_new RENAME TO product")
                break
    finally:
        conn.commit()
        conn.close()


with app.app_context():
    db.create_all()
    ensure_product_schema()


@app.get("/api/test")
def test_backend():
    return jsonify({"message": "EcoLens backend is working!"})


@app.get("/api/debug/products")
def debug_products():
    try:
        products = Product.query.order_by(Product.id.asc()).with_entities(
            Product.id,
            Product.product_name,
            Product.barcode,
        ).all()
    except Exception as exc:
        app.logger.exception("Database error while listing debug products.")
        return jsonify({
            "error": "database_error",
            "message": str(exc),
        }), 500

    return jsonify([
        {
            "id": product.id,
            "product_name": product.product_name,
            "barcode": product.barcode,
        }
        for product in products
    ])


@app.get("/api/product/<barcode>")
def get_product(barcode):
    result = lookup_product_by_barcode(barcode)

    if result.get("status") == "error":
        error_name = result.get("error")
        if error_name == "invalid_barcode":
            return jsonify({
                "found": False,
                "source": "none",
                "error": error_name,
                "message": result.get("message", "Invalid barcode format."),
            }), 400

        if error_name == "external_database_unavailable":
            return jsonify({
                "found": False,
                "source": result.get("source", "none"),
                "error": error_name,
                "message": result.get("message", "External product database is temporarily unavailable."),
            }), 503

        return jsonify({
            "found": False,
            "source": result.get("source", "none"),
            "error": error_name,
            "message": result.get("message", "Product not found in supported databases."),
        }), 404

    # Debug log before sending response
    environmental = result.get("environmental", {})
    print(f"\n=== ENVIRONMENTAL SCORE DEBUG LOG ===")
    print(f"Barcode: {barcode}")
    print(f"Product: {result.get('product_name', 'N/A')}")
    print(f"Category: {result.get('category', 'N/A')}")
    print(f"Environmental Score: {environmental.get('score', 'N/A')}")
    print(f"Environmental Grade: {environmental.get('environmental_grade', 'N/A')}")
    print(f"Impact Level: {environmental.get('impact_level', 'N/A')}")
    print(f"Score Source: {environmental.get('data_status', 'N/A')}")
    print(f"Status: {environmental.get('status', 'N/A')}")
    print(f"=====================================\n")

    return jsonify({
        "found": True,
        "source": result.get("source", "local"),
        "product": result,
    })


@app.get("/api/products")
def get_products():
    products = Product.query.order_by(Product.id.asc()).all()
    return jsonify([product.to_dict() for product in products])


@app.get("/api/search")
def search_products():
    search_term = request.args.get("q", "").strip()

    if not search_term:
        return jsonify([])

    pattern = f"%{search_term}%"
    products = Product.query.filter(
        or_(
            Product.product_name.ilike(pattern),
            Product.brand.ilike(pattern),
            Product.category.ilike(pattern),
            Product.barcode.ilike(pattern),
        )
    ).order_by(Product.id.asc()).all()

    return jsonify([product.to_dict() for product in products])


@app.get("/api/statistics")
def get_statistics():
    total_products = Product.query.count()

    if total_products == 0:
        return jsonify({
            "total_products": 0,
            "average_environmental_score": 0.0,
            "average_recyclability_percentage": 0.0,
            "recyclable_products_count": 0,
            "non_recyclable_products_count": 0,
            "high_plastic_products_count": 0,
            "highest_rated_product": None,
            "lowest_rated_product": None,
            "eco_rating_distribution": {},
            "average_plastic_usage": 0.0,
        })

    all_products = Product.query.all()

    average_score = sum(
        calculate_environmental_assessment(p)["score"] for p in all_products
    ) / total_products

    average_recyclability = (
        db.session.query(func.avg(Product.recyclability_percentage)).scalar() or 0
    )

    recyclable_count = Product.query.filter(Product.recyclable.is_(True)).count()
    non_recyclable_count = total_products - recyclable_count

    high_plastic_count = Product.query.filter(Product.plastic_usage > 25).count()

    average_plastic = db.session.query(func.avg(Product.plastic_usage)).scalar() or 0

    highest_rated = None
    lowest_rated = None
    max_score = -1
    min_score = 101

    eco_rating_dist = {}

    for product in all_products:
        assessment = calculate_environmental_assessment(product)
        score = assessment["score"]
        rating = assessment["eco_rating"]

        eco_rating_dist[rating] = eco_rating_dist.get(rating, 0) + 1

        if score > max_score:
            max_score = score
            highest_rated = product.to_dict()

        if score < min_score:
            min_score = score
            lowest_rated = product.to_dict()

    return jsonify({
        "total_products": total_products,
        "average_environmental_score": round(average_score, 2),
        "average_recyclability_percentage": round(average_recyclability, 2),
        "recyclable_products_count": recyclable_count,
        "non_recyclable_products_count": non_recyclable_count,
        "high_plastic_products_count": high_plastic_count,
        "highest_rated_product": highest_rated,
        "lowest_rated_product": lowest_rated,
        "eco_rating_distribution": eco_rating_dist,
        "average_plastic_usage": round(average_plastic, 2),
    })


@app.get("/api/test/openfoodfacts/<barcode>")
def test_openfoodfacts_lookup(barcode):
    product = lookup_openfoodfacts_product(barcode)
    return jsonify(product)


@app.get("/api/openfoodfacts/<barcode>")
def openfoodfacts_lookup(barcode):
    product = lookup_openfoodfacts_product(barcode)

    if product is None:
        return jsonify({"error": "Product not found in Open Food Facts"}), 404

    return jsonify(product)


@app.get("/api/test/openproductsfacts/<barcode>")
def test_openproductsfacts_lookup(barcode):
    product = lookup_openproductsfacts_product(barcode)
    return jsonify(product)


@app.get("/api/openproductsfacts/<barcode>")
def openproductsfacts_lookup(barcode):
    product = lookup_openproductsfacts_product(barcode)

    if product is None:
        return jsonify({"error": "Product not found in Open Products Facts"}), 404

    return jsonify(product)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
