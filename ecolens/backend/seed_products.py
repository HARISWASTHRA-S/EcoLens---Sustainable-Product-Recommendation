from app import app, db, Product

'''Backend (already running on port 5000)
cd backend
.\.venv\Scripts\activate
python app.py

# Frontend (running on port 5174)
cd frontend
npm run dev'''

sample_products = [
    {
        "barcode": "100000000001",
        "product_name": "EcoShine Shampoo",
        "brand": "GreenDrop",
        "category": "Shampoo",
        "packaging_material": "Recycled plastic bottle",
        "recyclable": True,
        "recyclability_percentage": 82.0,
        "estimated_carbon_footprint": 1.8,
        "plastic_usage": 28.0,
        "environmental_score": 84.0,
        "eco_rating": "A",
        "description": "Estimate: low-impact shampoo with a recycled bottle and plant-based ingredients.",
        "greener_alternative": "Refillable shampoo bars or concentrated shampoo in aluminum packaging.",
    },
    {
        "barcode": "100000000002",
        "product_name": "FreshFlow Laundry Detergent",
        "brand": "CleanEarth",
        "category": "Detergent",
        "packaging_material": "Cardboard box with inner pouch",
        "recyclable": True,
        "recyclability_percentage": 76.0,
        "estimated_carbon_footprint": 2.6,
        "plastic_usage": 18.0,
        "environmental_score": 79.0,
        "eco_rating": "B",
        "description": "Estimate: concentrated detergent with a mostly recyclable outer box.",
        "greener_alternative": "Laundry sheets or bulk refill detergent stations.",
    },
    {
        "barcode": "100000000003",
        "product_name": "CrispTime Butter Biscuits",
        "brand": "SunBake",
        "category": "Biscuit",
        "packaging_material": "Plastic wrapper and paper sleeve",
        "recyclable": False,
        "recyclability_percentage": 34.0,
        "estimated_carbon_footprint": 1.2,
        "plastic_usage": 14.0,
        "environmental_score": 52.0,
        "eco_rating": "C",
        "description": "Estimate: snack packaging has mixed materials that are harder to recycle.",
        "greener_alternative": "Biscuit packs in recyclable paper-based wrappers.",
    },
    {
        "barcode": "100000000004",
        "product_name": "FizzUp Citrus Drink",
        "brand": "SparkLoop",
        "category": "Soft drink",
        "packaging_material": "Aluminum can",
        "recyclable": True,
        "recyclability_percentage": 92.0,
        "estimated_carbon_footprint": 1.9,
        "plastic_usage": 5.0,
        "environmental_score": 81.0,
        "eco_rating": "A",
        "description": "Estimate: aluminum can is widely recyclable when collected properly.",
        "greener_alternative": "Reusable bottle or fountain drink refill system.",
    },
    {
        "barcode": "100000000005",
        "product_name": "WrapRight Food Tray",
        "brand": "PackWise",
        "category": "Food packaging",
        "packaging_material": "Molded fiber tray",
        "recyclable": True,
        "recyclability_percentage": 88.0,
        "estimated_carbon_footprint": 0.9,
        "plastic_usage": 4.0,
        "environmental_score": 86.0,
        "eco_rating": "A",
        "description": "Estimate: fiber-based food tray designed to reduce plastic use.",
        "greener_alternative": "Compostable tray with verified local composting support.",
    },
    {
        "barcode": "100000000006",
        "product_name": "SparkClean Surface Spray",
        "brand": "EcoPulse",
        "category": "Cleaning product",
        "packaging_material": "Recycled plastic spray bottle",
        "recyclable": True,
        "recyclability_percentage": 80.0,
        "estimated_carbon_footprint": 2.3,
        "plastic_usage": 24.0,
        "environmental_score": 77.0,
        "eco_rating": "B",
        "description": "Estimate: reusable spray bottle with a refillable cleaning formula.",
        "greener_alternative": "Refill concentrate in a reusable bottle.",
    },
    {
        "barcode": "100000000007",
        "product_name": "MintFresh Toothpaste",
        "brand": "BrightSmile",
        "category": "Toothpaste",
        "packaging_material": "Plastic tube and cardboard box",
        "recyclable": False,
        "recyclability_percentage": 29.0,
        "estimated_carbon_footprint": 1.4,
        "plastic_usage": 16.0,
        "environmental_score": 50.0,
        "eco_rating": "C",
        "description": "Estimate: mixed materials make recycling more difficult.",
        "greener_alternative": "Toothpaste tablets in refillable tins.",
    },
    {
        "barcode": "100000000008",
        "product_name": "PureSip Water Bottle",
        "brand": "AquaLoop",
        "category": "Water bottle",
        "packaging_material": "Single-use PET plastic bottle",
        "recyclable": True,
        "recyclability_percentage": 74.0,
        "estimated_carbon_footprint": 1.1,
        "plastic_usage": 32.0,
        "environmental_score": 45.0,
        "eco_rating": "D",
        "description": "Estimate: single-use plastic bottle with moderate recyclability.",
        "greener_alternative": "Stainless steel reusable bottle and filtered tap water.",
    },
    {
        "barcode": "100000000009",
        "product_name": "SoftTouch Bar Soap",
        "brand": "HerbalNest",
        "category": "Soap",
        "packaging_material": "Paper wrap",
        "recyclable": True,
        "recyclability_percentage": 95.0,
        "estimated_carbon_footprint": 0.7,
        "plastic_usage": 2.0,
        "environmental_score": 90.0,
        "eco_rating": "A",
        "description": "Estimate: bar soap with minimal packaging and low plastic use.",
        "greener_alternative": "Package-free soap sold in bulk.",
    },
    {
        "barcode": "100000000010",
        "product_name": "HomeGlow Dish Blocks",
        "brand": "PureHome",
        "category": "Household product",
        "packaging_material": "Cardboard sleeve",
        "recyclable": True,
        "recyclability_percentage": 91.0,
        "estimated_carbon_footprint": 1.5,
        "plastic_usage": 6.0,
        "environmental_score": 88.0,
        "eco_rating": "A",
        "description": "Estimate: solid household cleaner with little to no plastic packaging.",
        "greener_alternative": "Refill block system or multipurpose cleaning tablets.",
    },
]

sample_barcodes = [product_data["barcode"] for product_data in sample_products]
print("Sample product barcodes:", sample_barcodes)

with app.app_context():
    db.create_all()

    inserted_count = 0
    for product_data in sample_products:
        existing_product = Product.query.filter_by(barcode=product_data["barcode"]).first()
        if existing_product is None:
            db.session.add(Product(**product_data))
            inserted_count += 1

    if inserted_count > 0:
        db.session.commit()
        print(f"Inserted {inserted_count} missing sample products.")
    else:
        print("All sample products are already present.")
