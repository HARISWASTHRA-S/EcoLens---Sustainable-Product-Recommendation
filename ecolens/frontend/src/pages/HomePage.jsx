export default function HomePage({ onGoToScan }) {
  return (
    <div className="page-container">
      <section className="hero card">
        <p className="eyebrow">🌱 EcoLens</p>
        <h1>Sustainable Product Scanner</h1>
        <p className="subtitle">
          Scan a product to discover its environmental impact.
        </p>
        <p className="hero-description">
          EcoLens helps you understand product sustainability through transparent environmental scoring after barcode lookup.
        </p>

        <div className="hero-buttons">
          <button className="btn-primary" onClick={onGoToScan}>
            📷 Scan Product
          </button>
          <button className="btn-secondary" onClick={onGoToScan}>
            🔢 Enter Barcode
          </button>
        </div>
      </section>

      <section className="features-section">
        <h2>How It Works</h2>
        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon">📱</div>
            <h3>Scan or Enter Barcode</h3>
            <p>Use the camera or manual barcode entry to look up a single product instantly.</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon">📊</div>
            <h3>Environmental Scoring</h3>
            <p>Get a transparent score (A+ to E) based on recyclability, packaging, and carbon impact.</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon">♻️</div>
            <h3>Greener Alternatives</h3>
            <p>Discover eco-friendly product recommendations to reduce your environmental footprint.</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon">📈</div>
            <h3>Dashboard Analytics</h3>
            <p>Track aggregate product statistics and eco ratings across the database.</p>
          </div>
        </div>
      </section>

      <section className="cta-section card">
        <h2>Ready to Start?</h2>
        <p>Scan a product barcode or enter it manually to begin your sustainable shopping journey.</p>
        <div className="cta-buttons">
          <button className="btn-primary" onClick={onGoToScan}>📷 Scan Product</button>
          <button className="btn-secondary" onClick={onGoToScan}>🔢 Enter Barcode</button>
        </div>
      </section>

      <section className="disclaimer-section">
        <p className="disclaimer-icon">ℹ️</p>
        <p>
          <strong>Educational Prototype:</strong> EcoLens is an educational demonstration for sustainability awareness.
          All environmental scores are estimates and not official environmental certifications. For authoritative environmental 
          information, refer to official product labels and environmental certification bodies.
        </p>
      </section>
    </div>
  );
}
