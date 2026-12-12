import { useState } from "react";
import ProductDetails from '../components/ProductDetails';
import { useProduct } from '../contexts/ProductContext';
import SemicircleGauge from '../components/SemicircleGauge';

export default function DashboardPage({ onNavigate }) {
  // Do not depend on /api/statistics (which can fail in some dev setups).
  // Instead, show any product result placed into shared context by the Scan page.
  const [stats, setStats] = useState(null);
  const { latestProduct } = useProduct();

  return (
    <div className="page-container">
      <h1>EcoLens Dashboard</h1>
      {/* Show most recently retrieved product, if available */}
      {latestProduct ? (
        <div className="dashboard-product-section">
          <div className="dashboard-overview-card">
            <div className="dashboard-product-row">
              <div className="dashboard-gauge">
                {(() => {
                  const env = latestProduct.environmental || latestProduct.environmental_data || {};
                  const rawScore = env.score ?? env.eco_score_score ?? latestProduct.environmental_score ?? null;
                  const impact = env.impact_level || env.environmental_grade || null;
                  return (
                    <SemicircleGauge score={rawScore} impact={impact} />
                  );
                })()}
              </div>

              <div className="dashboard-product-card">
                <ProductDetails product={latestProduct} embedded />
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="card" style={{ marginBottom: '1rem' }}>
          <p style={{ margin: 0, fontWeight: 700 }}>No product data yet</p>
          <p style={{ margin: '0.25rem 0 0' }}>No product data yet. Scan a product or enter a barcode to view its details here.</p>
          <div style={{ marginTop: '0.6rem' }}>
            <button className="btn-primary" onClick={() => onNavigate && onNavigate('scan')}>Go to Scan Product</button>
          </div>
        </div>
      )}
      <p className="dashboard-intro">
        Overview of your recent lookup. Product-level details below come from the most recent
        successful Scan or manual lookup in this session (if any).
      </p>

      {/* Only show statistics if they were loaded successfully; otherwise skip them. */}
      {stats && (
        <>
          <div className="statistics-grid">
            {/* existing stats cards - unchanged - will render if stats is present */}
            <div className="stat-card">
              <div className="stat-label">Total Products</div>
              <div className="stat-value">{stats.total_products}</div>
              <div className="stat-description">Products in database</div>
            </div>
            {/* other stat cards omitted for brevity when stats present */}
          </div>

          <div className="charts-section">
            <h2>Best & Worst Rated Products</h2>
            <div className="product-comparison">
              {stats.highest_rated_product && (
                <div className="comparison-card best-card">
                  <h3>Highest Rated</h3>
                  <div className="product-info">
                    <div className="product-name">{stats.highest_rated_product.product_name}</div>
                    <div className="product-brand">{stats.highest_rated_product.brand}</div>
                    <div className="score-badge score-high">
                      {stats.highest_rated_product.eco_rating}
                    </div>
                    <div className="score-number">
                      Score: {stats.highest_rated_product.environmental_score}/100
                    </div>
                    <div className="product-detail">
                      Category: {stats.highest_rated_product.category}
                    </div>
                  </div>
                </div>
              )}

              {stats.lowest_rated_product && (
                <div className="comparison-card worst-card">
                  <h3>Lowest Rated</h3>
                  <div className="product-info">
                    <div className="product-name">{stats.lowest_rated_product.product_name}</div>
                    <div className="product-brand">{stats.lowest_rated_product.brand}</div>
                    <div className="score-badge score-low">
                      {stats.lowest_rated_product.eco_rating}
                    </div>
                    <div className="score-number">
                      Score: {stats.lowest_rated_product.environmental_score}/100
                    </div>
                    <div className="product-detail">
                      Category: {stats.lowest_rated_product.category}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </>
      )}

      <div className="dashboard-note">
        <p>
          💡 <strong>About These Statistics:</strong> All metrics are calculated from sample
          products in our database. Environmental scores are estimates based on typical packaging,
          recyclability, and carbon footprint data for each product category.
        </p>
      </div>
    </div>
  );
}
