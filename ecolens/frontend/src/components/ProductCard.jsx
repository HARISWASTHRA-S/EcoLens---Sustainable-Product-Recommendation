export default function ProductCard({ product, onViewDetails, isSelected }) {
  return (
    <article className={isSelected ? 'product-card selected' : 'product-card'}>
      <div className="product-card-header">
        <div>
          <p className="section-label">{product.category}</p>
          <h3>{product.product_name}</h3>
        </div>
        <div className="score-pill-group">
          <span className="score-pill">{product.environmental_score}</span>
          <span className="eco-pill">{product.eco_rating}</span>
        </div>
      </div>

      <dl className="product-summary">
        <div>
          <dt>Brand</dt>
          <dd>{product.brand}</dd>
        </div>
        <div>
          <dt>Environmental Score</dt>
          <dd>{product.environmental_score}</dd>
        </div>
        <div>
          <dt>Recyclability</dt>
          <dd>{product.recyclable ? `${product.recyclability_percentage}% recyclable` : 'Not easily recyclable'}</dd>
        </div>
        <div>
          <dt>Packaging Material</dt>
          <dd>{product.packaging_material}</dd>
        </div>
      </dl>

      <button onClick={() => onViewDetails(product)}>View Details</button>
    </article>
  );
}
