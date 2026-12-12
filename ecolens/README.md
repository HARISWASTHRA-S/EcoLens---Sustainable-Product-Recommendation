# EcoLens – Sustainable Product Scanner

## Project Title
**EcoLens: A Transparent Educational Tool for Sustainable Product Awareness**

---

## Problem Statement

Today's consumers face a critical challenge: **How can I make environmentally conscious purchasing decisions?**

Traditional product labels rarely communicate environmental impact comprehensively. While some products carry eco-certifications (FSC, EU Ecolabel, etc.), most consumers lack the time or expertise to evaluate a product's full environmental footprint at the point of purchase. This creates a gap between consumer intentions and behavior.

**EcoLens addresses this gap** by providing a quick, transparent environmental scoring system for products, helping users understand the environmental implications of their purchasing decisions.

---

## Objectives

The EcoLens project aims to:

1. **Educate** consumers about the environmental factors that matter (recyclability, packaging, plastic usage, carbon footprint)
2. **Provide transparency** through a clear, rule-based scoring methodology that explains every point
3. **Enable quick lookup** via barcode scanning so users can make informed decisions at the moment of purchase
4. **Suggest alternatives** by recommending greener product options
5. **Demonstrate technology** for sustainability through a complete full-stack educational prototype
6. **Support EVS awareness** by making sustainable consumption a tangible, understandable concept

---

## Features

### Core Features
- ✅ **Barcode Scanning**: Manual barcode entry or camera-based scanning using device camera
- ✅ **Product Database**: SQLite database with 10 sample products across diverse categories
- ✅ **Environmental Scoring**: Transparent, rule-based scoring (A+ to E ratings)
- ✅ **Product Search**: Full-text search by product name, brand, category, or barcode
- ✅ **Product Details**: Comprehensive environmental breakdown with scoring methodology
- ✅ **Greener Alternatives**: Recommendations for more sustainable product options
- ✅ **Dashboard**: Aggregate statistics and eco-rating distribution across all products
- ✅ **Responsive Design**: Mobile-first approach working on all screen sizes
- ✅ **Educational Content**: Detailed About page explaining sustainability concepts

### Technical Features
- RESTful API with CORS support
- Error handling with user-friendly messages
- Loading states with visual feedback
- Camera permission management
- Barcode format validation
- Database normalization with SQLAlchemy ORM

---

## Technology Used

### Backend
- **Framework**: Flask 3.0+ (Python)
- **Database**: SQLite (file-based, no server required)
- **ORM**: SQLAlchemy 2.0+
- **CORS**: Flask-CORS for cross-origin requests
- **Environment**: Python 3.8+

### Frontend
- **Framework**: React 18.3.1
- **Build Tool**: Vite 5.4.2
- **Barcode Scanning**: @zxing/browser (BrowserMultiFormatReader)
- **Styling**: Vanilla CSS with responsive grid layout
- **State Management**: React hooks (useState, useEffect)

### Development & Deployment
- **Package Manager**: npm (Node.js)
- **Version Control**: Git
- **Development Server**: Vite dev server (port 5174)
- **Backend Server**: Flask dev server (port 5000)

---

## System Architecture

### High-Level Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                     User Device                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              React Frontend (Vite SPA)              │   │
│  │  ┌──────────┬──────────┬──────────┬──────────────┐ │   │
│  │  │  Home    │ Products │   Scan   │  Dashboard   │ │   │
│  │  │   Page   │   Page   │   Page   │    Page      │ │   │
│  │  └──────────┴──────────┴──────────┴──────────────┘ │   │
│  │  ┌──────────────────────────────────────────────┐  │   │
│  │  │      Camera API (@zxing/browser)            │  │   │
│  │  └──────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────┘   │
│                         ↓↑ HTTPS/HTTP                       │
└─────────────────────────────────────────────────────────────┘
                         Network
┌─────────────────────────────────────────────────────────────┐
│                   Flask Backend Server                       │
│  ┌───────────────────────────────────────────────────────┐ │
│  │          REST API Routes (@app.route)               │ │
│  │  GET /api/test          (health check)              │ │
│  │  GET /api/products      (all products)              │ │
│  │  GET /api/product/<bc>  (single product)            │ │
│  │  GET /api/search?q=     (search products)           │ │
│  │  GET /api/statistics    (dashboard data)            │ │
│  └───────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────┐ │
│  │        Business Logic Layer                         │ │
│  │  • scoring.py (Environmental assessment)             │ │
│  │  • Product model (SQLAlchemy)                        │ │
│  │  • Search & filtering logic                          │ │
│  └───────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────┐ │
│  │      Data Persistence Layer (SQLite)               │ │
│  │  ecolens.db (single file, no server)                │ │
│  │  Tables: Product (14 columns)                       │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow
1. **User scans/searches**: Frontend sends barcode or search query to backend
2. **API processes request**: Backend queries SQLite database
3. **Scoring calculation**: `scoring.py` calculates environmental score on-the-fly
4. **Response returned**: JSON payload with product data + calculated score
5. **Frontend displays**: React components render product info with visual indicators

### Component Hierarchy
```
App.jsx (State router)
├── Navigation.jsx (Header with nav buttons)
├── HomePage.jsx (Hero + features + CTA)
├── ProductsPage.jsx (Grid + search + details)
│   ├── SearchBar.jsx
│   ├── ProductCard.jsx (Grid items)
│   └── ProductDetails.jsx (Side panel)
│       └── Components:
│           ├── Scoring breakdown
│           ├── Methodology explainer
│           └── Greener alternatives section
├── ScanProductPage.jsx (Manual + camera input)
│   ├── Barcode input field
│   ├── Camera video element (@zxing/browser)
│   └── ProductDetails.jsx (Result display)
├── DashboardPage.jsx (Statistics + charts)
│   └── Stat cards + eco rating distribution
└── AboutPage.jsx (Comprehensive documentation)
    ├── What is EcoLens
    ├── Sustainability importance
    ├── Barcode scanning explained
    ├── Scoring methodology
    ├── Environmental benefits
    ├── Consumer benefits
    ├── Limitations
    ├── Future scope
    └── Disclaimers
```

---

## Installation

### Prerequisites
- **Node.js** 16+ (for frontend)
- **Python** 3.8+ (for backend)
- **Git** (for version control)
- **Browser** with camera support (for barcode scanning)

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd ecolens
```

### Step 2: Set Up Backend
```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.\.venv\Scripts\Activate.ps1
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Set Up Frontend
```bash
cd frontend

# Install npm dependencies
npm install
```

### Step 4: Initialize Database (Optional)
The database is initialized automatically on first backend run. To manually seed sample products:
```bash
cd backend
python seed_products.py
```

---

## How to Run

### Start the Backend Server
```bash
cd backend

# Activate virtual environment
.\.venv\Scripts\Activate.ps1  # Windows
# or
source .venv/bin/activate     # macOS/Linux

# Run Flask app
python app.py
```
Backend runs at: `http://localhost:5000`

### Start the Frontend Development Server
```bash
cd frontend
npm run dev
```
Frontend runs at: `http://localhost:5174` (or next available port)

### Build for Production
```bash
# Frontend production build
npm run build

# Output: dist/ folder (ready for deployment)
```

### Test API Endpoints
Use curl, Postman, or browser:
```bash
# Test backend health
curl http://localhost:5000/api/test

# Get all products
curl http://localhost:5000/api/products

# Search products
curl "http://localhost:5000/api/search?q=shampoo"

# Get statistics
curl http://localhost:5000/api/statistics
```

---

## API Endpoints

### Product Endpoints

#### GET `/api/test`
Health check endpoint.
```json
Response: { "message": "EcoLens backend is working!" }
```

#### GET `/api/products`
Retrieve all products from database.
```json
Response: [
  {
    "id": 1,
    "barcode": "100000000001",
    "product_name": "EcoShine Shampoo",
    "brand": "GreenDrop",
    "category": "Shampoo",
    "packaging_material": "Recycled plastic bottle",
    "recyclable": true,
    "recyclability_percentage": 82.0,
    "estimated_carbon_footprint": 1.8,
    "plastic_usage": 28.0,
    "environmental_score": 84,
    "eco_rating": "A",
    "score_breakdown": {
      "base_score": 100,
      "recyclability_adjustment": 13,
      "packaging_adjustment": 4,
      "plastic_usage_adjustment": -8,
      "carbon_footprint_adjustment": -2,
      "final_score": 84
    },
    "description": "...",
    "greener_alternative": "..."
  }
]
```

#### GET `/api/product/<barcode>`
Retrieve a single product by barcode.
```
GET /api/product/100000000001

Response: { (single product object as above) }
Response (404): { "error": "Product not found" }
```

#### GET `/api/search?q=<query>`
Search products by name, brand, category, or barcode.
```
GET /api/search?q=shampoo

Response: [ (array of matching products) ]
```

#### GET `/api/statistics`
Get aggregate statistics for dashboard.
```json
Response: {
  "total_products": 10,
  "average_environmental_score": 74.2,
  "average_recyclability_percentage": 79.5,
  "recyclable_products_count": 8,
  "non_recyclable_products_count": 2,
  "high_plastic_products_count": 2,
  "highest_rated_product": { (product object) },
  "lowest_rated_product": { (product object) },
  "eco_rating_distribution": {
    "A+": 1,
    "A": 3,
    "B": 3,
    "C": 2,
    "D": 1,
    "E": 0
  },
  "average_plastic_usage": 13.9
}
```

---

## Database Structure

### SQLite Schema

#### Products Table
```sql
CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    barcode VARCHAR(64) UNIQUE NOT NULL,
    product_name VARCHAR(120) NOT NULL,
    brand VARCHAR(120) NOT NULL,
    category VARCHAR(120) NOT NULL,
    packaging_material VARCHAR(120) NOT NULL,
    recyclable BOOLEAN NOT NULL,
    recyclability_percentage FLOAT NOT NULL,
    estimated_carbon_footprint FLOAT NOT NULL,
    plastic_usage FLOAT NOT NULL,
    environmental_score FLOAT NOT NULL,
    eco_rating VARCHAR(10) NOT NULL,
    description TEXT NOT NULL,
    greener_alternative TEXT NOT NULL
);
```

### Sample Product
```python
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
    "description": "Low-impact shampoo with recycled bottle and plant-based ingredients.",
    "greener_alternative": "Refillable shampoo bars or concentrated shampoo in aluminum packaging."
}
```

### Demo Barcodes
All 10 sample products use demo barcodes in range: `100000000001` - `100000000010`

Categories covered:
- Shampoo, Detergent, Biscuit, Soft drink, Food packaging, Cleaning product, Toothpaste, Water bottle, Soap, Household product

---

## Environmental Scoring Methodology

### Overview
EcoLens uses a **transparent, rule-based scoring system** to evaluate product sustainability. All scores are **estimates** for educational purposes and **NOT official environmental certifications**.

### Scoring Formula
```
Final Score = Base Score (100)
            + Recyclability Adjustment (-15 to +15)
            + Packaging Material Adjustment (-10 to +12)
            + Plastic Usage Adjustment (-20 to 0)
            + Carbon Footprint Adjustment (-18 to 0)
            
Constraints: Final Score is clamped between 0-100
```

### Scoring Components

#### 1. Recyclability (−15 to +15 points)
**Factor**: Whether product is recyclable and its recyclability percentage
- Non-recyclable products: **−15 points**
- Recyclable products: **0 to +15 points** based on recyclability percentage
- Calculation: `min(15, max(0, round(recyclability_percentage / 6)))`

**Example**:
- 100% recyclable → 15 points
- 60% recyclable → 10 points
- 0% recyclable → 0 points (or −15 if non-recyclable)

#### 2. Packaging Material (−10 to +12 points)
**Factor**: Type of material used for product packaging
- **+12 points**: Refillable/reusable packaging
- **+8 points**: Eco-friendly materials (molded fiber, paper, cardboard, compostable)
- **+7 points**: Glass, aluminum, metal
- **+4 points**: Recycled plastic
- **−8 points**: Mixed materials or plastic combinations
- **−10 points**: Single-use plastics (PET, plastic bottles)
- **0 points**: Unknown/neutral materials

**Rationale**: Different materials have vastly different end-of-life environmental impacts. Reusable/refillable systems are most sustainable; aluminum/glass have high recyclability rates; single-use plastics have poor end-of-life outcomes.

#### 3. Plastic Usage (−20 to 0 points)
**Factor**: Percentage of plastic content in product packaging
- ≤5% → **0 points** (negligible impact)
- 5–10% → **−3 points**
- 10–20% → **−8 points**
- 20–30% → **−12 points**
- 30–40% → **−16 points**
- >40% → **−20 points** (significant plastic content)

**Rationale**: High plastic usage increases landfill/ocean waste risk. Progressive penalty reflects increasing environmental burden.

#### 4. Carbon Footprint (−18 to 0 points)
**Factor**: Estimated CO₂ equivalent (kg CO₂e) for product manufacturing and transportation
- ≤1 kg CO₂e → **0 points** (low emissions)
- 1–1.5 kg CO₂e → **−2 points**
- 1.5–2.5 kg CO₂e → **−6 points**
- 2.5–3.5 kg CO₂e → **−10 points**
- 3.5–4.5 kg CO₂e → **−14 points**
- >4.5 kg CO₂e → **−18 points** (high emissions)

**Rationale**: Carbon footprint reflects manufacturing intensity and transportation distance. Higher emissions = greater climate impact.

### Rating Scale

| Rating | Score Range | Interpretation |
|--------|-------------|-----------------|
| A+ | 90–100 | Excellent environmental performance |
| A | 80–89 | Very good environmental performance |
| B | 70–79 | Good environmental performance |
| C | 60–69 | Fair environmental performance |
| D | 50–59 | Poor environmental performance |
| E | 0–49 | Very poor environmental performance |

### Scoring Example
**EcoShine Shampoo (Barcode: 100000000001)**

| Component | Value | Adjustment |
|-----------|-------|-----------|
| Base Score | — | +100 |
| Recyclability (82%) | True, 82% | +13 |
| Packaging (Recycled plastic) | Recycled plastic bottle | +4 |
| Plastic Usage | 28% | −8 |
| Carbon Footprint | 1.8 kg CO₂e | −2 |
| **Final Score** | — | **84** |
| **Rating** | — | **A** |

### Important Limitations
1. **Estimates, not certified data**: All scores use estimated environmental metrics, not measured data from manufacturers
2. **Simplified methodology**: Real Life Cycle Assessments (LCA) are far more complex per ISO 14040/14044 standards
3. **No geographic normalization**: Recyclability varies by region and local infrastructure; EcoLens uses general assumptions
4. **Limited scope**: Does not assess labor practices, water use, biodiversity impact, or social responsibility
5. **Educational only**: NOT official environmental certification. For authoritative info, consult certified labels (FSC, EU Ecolabel, Green Seal)

### Data Sources
- Recyclability percentages: Estimated based on material type and product category
- Carbon footprint: Estimated based on product weight and manufacturing/transport assumptions
- Plastic usage: Estimated based on typical packaging for product category
- All values marked as "estimated" in UI for transparency

---

## Future Enhancements

### Short Term (Version 1.1)
- [ ] Add user accounts and scan history tracking
- [ ] Implement local data persistence (IndexedDB)
- [ ] Add product rating and review system
- [ ] Create downloadable PDF product report
- [ ] Multi-language support (at least Spanish + French)

### Medium Term (Version 2.0)
- [ ] Integration with real product databases (UPC/EAN registries)
- [ ] Real environmental certification data (FSC, EU Ecolabel)
- [ ] Advanced search filters (price range, brand, certification)
- [ ] Community features (share products, create lists)
- [ ] Retailer integration (show where to buy greener alternatives)
- [ ] Mobile app (iOS/Android with native camera scanning)

### Long Term (Version 3.0)
- [ ] Life Cycle Assessment (LCA) modeling per ISO 14040/14044
- [ ] Machine learning for sustainability prediction
- [ ] Integration with supply chain data
- [ ] Personal carbon footprint calculator
- [ ] Geolocation-aware recommendations
- [ ] API for retailers and e-commerce platforms
- [ ] Advanced analytics dashboard for brands/regulators

### Research & Validation
- [ ] Academic partnerships for LCA validation
- [ ] Environmental scientist review of scoring methodology
- [ ] Consumer testing and UX research
- [ ] Comparison with official certification systems
- [ ] Carbon footprint audits for sample products

---

## Screenshots

### Home Page
*(Placeholder: Screenshot of hero section with features grid)*
- Hero section with app tagline
- Feature cards explaining how it works
- Call-to-action buttons to explore products

### Product Listing
*(Placeholder: Screenshot of product grid and search)*
- Product card grid with environmental scores
- Search bar with real-time filtering
- Selected product detail panel

### Barcode Scanning
*(Placeholder: Screenshot of scan and manual entry)*
- Manual barcode input field
- Camera scan interface with focus guide
- Camera permission flow
- Result display with product details

### Environmental Score Display
*(Placeholder: Screenshot of score breakdown)*
- Letter rating (A+, A, B, C, D, E) with color coding
- Score out of 100
- Visual breakdown of scoring adjustments
- Methodology explanation toggle

### Greener Alternatives
*(Placeholder: Screenshot of comparison)*
- Alternative product recommendation
- Comparison table (score, recyclability, plastic, carbon)
- Why this is better explanation

### Dashboard
*(Placeholder: Screenshot of statistics)*
- Stat cards with key metrics
- Eco rating distribution chart
- Best and worst rated products

### About Page
*(Placeholder: Screenshot of documentation)*
- Comprehensive information sections
- Scoring methodology explanation
- Limitations and disclaimers
- Future scope

---

## Project Context: EVS College Presentation

**EcoLens** was developed as an **educational prototype** for an Environmental Science (EVS) college project. The project demonstrates:

- **Sustainability awareness**: How technology can support conscious consumption
- **Full-stack development**: Frontend, backend, database, API design
- **Environmental metrics**: Transparent, rule-based evaluation of product impact
- **User experience**: Mobile-first, beginner-friendly interface
- **Data-driven decision making**: Dashboard analytics and filtering

**Target Audience**: College students, educators, environmentally conscious consumers

**Educational Value**: 
- Learn about product sustainability factors
- Understand trade-offs in packaging and materials
- See how software can support environmental goals
- Explore barcode scanning technology

---

## Disclaimer

⚠️ **IMPORTANT: Educational Prototype Only**

EcoLens is an **educational demonstration** for sustainability awareness. The environmental scores, data, and recommendations are **estimates based on a simplified, rule-based system** and **DO NOT constitute**:
- Official environmental certifications
- Authoritative environmental assessments
- Guarantees of product sustainability
- Professional environmental consulting

**For authoritative environmental information**, users should consult:
- Official product certifications (FSC, EU Ecolabel, Green Seal, Carbon Trust)
- Manufacturer environmental claims and data sheets
- Recognized environmental agencies and standards organizations

**Users should not rely solely on EcoLens** for critical environmental or purchasing decisions.

---

## Contributing

To contribute improvements to EcoLens:

1. Create a feature branch
2. Make your changes with clear commit messages
3. Test your changes thoroughly
4. Submit a pull request with description of improvements

Areas for contribution:
- Environmental data validation
- Scoring methodology refinement
- UX/UI improvements
- Documentation
- Additional product categories
- Localization

---

## License

This project is provided for educational purposes. Please consult project guidelines for licensing details.

---

## Contact & Support

For questions about EcoLens:
- Review the About page for comprehensive documentation
- Check API documentation above for technical details
- Refer to limitations and disclaimers for scope clarification

---

**Version**: 1.0 (Educational Prototype)  
**Last Updated**: August 2026  
**Status**: Development Complete ✓
