import { useEffect, useState } from 'react';
import {
  formatTaxonomyLabel,
  formatCategoryList,
  chooseFriendlyCategory,
  formatPackaging,
  formatPackagingMaterial,
  formatRecycling,
  cleanProductDescription,
  getGreenerAlternativeSuggestion,
  getEnvironmentalProfile,
  getQuantityFallback,
} from '../utils/formatters';

function firstAvailable(product, keys) {
  for (const k of keys) {
    if (!product) return null;
    const v = product[k];
    if (v === undefined || v === null) continue;
    if (typeof v === 'string' && v.trim() === '') continue;
    return v;
  }
  return null;
}

function displayValue(product, keys) {
  const v = firstAvailable(product, keys);
  if (v === null || v === undefined) return 'Data unavailable';
  return v;
}

function humanSourceName(sourceKey) {
  if (!sourceKey) return 'Data unavailable';
  const key = String(sourceKey).toLowerCase();
  if (key.includes('openfood')) return 'Open Food Facts';
  if (key.includes('openproducts')) return 'Open Products Facts';
  if (key.includes('local')) return 'Local database';
  return sourceKey;
}

export default function ProductDetails({ product, embedded = false }) {
  const [showMethodology, setShowMethodology] = useState(false);
  const resolvedProduct = product && product.product ? product.product : product;

  useEffect(() => {
    setShowMethodology(false);
  }, [resolvedProduct?.id, resolvedProduct?.barcode]);

  if (!resolvedProduct) {
    return (
      <aside className="details-panel card">
        <p className="section-label">Product Details</p>
        <p className="body-text">Select a product to see details here.</p>
      </aside>
    );
  }

  const productName = displayValue(resolvedProduct, ['product_name', 'productName', 'name']);
  const brand = displayValue(resolvedProduct, ['brand', 'brands', 'manufacturer']);
  const rawCategoryField = firstAvailable(resolvedProduct, ['categories', 'category', 'categories_tags', 'category_name']) || null;
  const formattedCategoryList = formatCategoryList(Array.isArray(rawCategoryField) ? rawCategoryField : (rawCategoryField ? String(rawCategoryField) : null));
  const category = chooseFriendlyCategory(formattedCategoryList, firstAvailable(resolvedProduct, ['category_detected', 'detected_category', 'category'])) || (formattedCategoryList ? formattedCategoryList[0] : displayValue(resolvedProduct, ['category', 'categories', 'category_name']));
  const quantity = displayValue(resolvedProduct, ['quantity', 'size', 'quantity_text']);
  const quantityResolved = getQuantityFallback(resolvedProduct?.barcode || resolvedProduct?.code, resolvedProduct);
  const imageUrl = firstAvailable(resolvedProduct, ['product_image', 'image_url', 'image_front_url', 'image']) || null;
  const sourceKey = firstAvailable(resolvedProduct, ['data_source', 'dataSource', 'source']) || 'local_database';
  const sourceLabel = humanSourceName(sourceKey);
  const environmentalSource = firstAvailable(resolvedProduct, ['environmental_source']) || sourceLabel;
  const environmentalNote = firstAvailable(resolvedProduct, ['environmental_note']) || 'Data unavailable';
  const environmentalData = firstAvailable(resolvedProduct, ['environmental_data']) || {};
  const environmental = firstAvailable(resolvedProduct, ['environmental']) || {};
  const categoryLabel = firstAvailable(resolvedProduct, ['category']) || firstAvailable(environmental, ['category']) || 'unknown';

  const productStatus = environmentStatus(resolvedProduct, environmental, environmentalData);

  const ecoScoreLabel = resolveDisplayValue(resolvedProduct, ['eco_rating'], environmentalData, ['eco_score_grade', 'ecoscore_grade']);
  const ecoScoreRaw = firstAvailable(environmentalData, ['eco_score_score', 'ecoscore_score']) || firstAvailable(resolvedProduct, ['environmental_score']) || null;
  const packaging = formatPackaging(resolvedProduct, environmental, environmentalData) || 'Data unavailable';
  const packagingMaterial = formatPackagingMaterial(resolvedProduct, environmental, environmentalData) || 'Data unavailable';
  const carbonFootprint = resolveDisplayValue(environmental, ['carbon_info'], environmentalData, ['carbon_footprint_100g', 'carbon_footprint_from_known_ingredients_100g', 'estimated_carbon_footprint']);
  const recyclingRaw = firstAvailable(environmental, ['recycling', 'recycling_information', 'recycling_instructions', 'packaging_recycling']) || firstAvailable(environmentalData, ['recycling_information', 'recycling_instructions', 'packaging_recycling', 'recycling']) || null;
  const recyclingInfo = formatRecycling(recyclingRaw);
  const altLabel = firstAvailable(resolvedProduct, ['greener_alternative']) || firstAvailable(environmental, ['greener_alternative']) || 'Data unavailable';
  const altReason = firstAvailable(resolvedProduct, ['alternative_reason']) || firstAvailable(environmental, ['alternative_reason']) || 'Data unavailable';
  const environmentalFactors = Array.isArray(firstAvailable(environmental, ['environmental_factors']))
    ? firstAvailable(environmental, ['environmental_factors'])
    : Array.isArray(environmentalData?.environmental_factors)
      ? environmentalData.environmental_factors
      : [];

  const statusMessage = productStatus === 'PRODUCT_DATA'
    ? 'Product-specific data'
    : productStatus === 'CATEGORY_ESTIMATE'
      ? 'Category estimate'
      : 'Unavailable';

  const sourceDisplay = productStatus === 'CATEGORY_ESTIMATE'
    ? 'EcoLens category estimate'
    : sourceLabel;

  const impactLabel = environmental?.impact_level || 'Data unavailable';

  const description = cleanProductDescription(resolvedProduct, category);
  const greenerAlternativeLabel = getGreenerAlternativeSuggestion(altLabel, category);
  const greenerAlternativeReason = altReason === 'Data unavailable' || !altReason ? ("Reducing packaging can help reduce packaging-related environmental impact.") : altReason;

  return (
    <aside className={`details-panel card ${embedded ? 'embedded' : ''}`}>
      <p className="section-label">Product Information</p>
      <h2>{productName}</h2>
      <p className="subtitle">Barcode: {resolvedProduct.barcode || resolvedProduct.code || 'Data unavailable'}</p>

      <div className="product-top-row">
        {imageUrl ? (
          <img src={imageUrl} alt={productName} className="product-image" />
        ) : (
          <div className="product-image placeholder">No image</div>
        )}

        <div className="product-meta">
          <p><strong>Brand:</strong> {brand}</p>
          <p><strong>Category:</strong> {category}</p>
          <p><strong>Quantity:</strong> {quantityResolved}</p>
          <p><strong>Data source:</strong> {sourceLabel}</p>
        </div>
      </div>

      <section className="impact-section">
        <p className="section-label">🌱 Environmental Impact</p>

        <div className="impact-block impact-compact">
          {productStatus === 'PRODUCT_DATA' && (
            <>
              <div className="impact-row"><div className="impact-label">Environmental Score</div><div className="impact-value">{environmental?.score !== undefined && environmental?.score !== null ? `${environmental.score} / 100` : ecoScoreLabel}</div></div>
              <div className="impact-row"><div className="impact-label">Impact Level</div><div className="impact-value">{environmental?.impact_level || impactLabel}</div></div>
              <div className="impact-row"><div className="impact-label">Carbon / Environmental</div><div className="impact-value">{carbonFootprint}</div></div>
              <div className="impact-row"><div className="impact-label">Recycling</div><div className="impact-value">{recyclingInfo}</div></div>
              <div className="impact-row"><div className="impact-label">Packaging</div><div className="impact-value">{packaging}</div></div>
              <div className="impact-row"><div className="impact-label">Material</div><div className="impact-value">{packagingMaterial}</div></div>
              <div className="impact-row"><div className="impact-label">Source</div><div className="impact-value">{sourceLabel}</div></div>
              <div className="impact-row"><div className="impact-label">Status</div><div className="impact-value">{statusMessage}</div></div>

              {environmentalFactors.length > 0 && (
                <div className="factors">
                  {environmentalFactors.slice(0, 6).map((factor) => (
                    <span className="chip" key={factor}>{formatTaxonomyLabel(factor) || factor}</span>
                  ))}
                </div>
              )}
            </>
          )}

          {productStatus === 'CATEGORY_ESTIMATE' && (
            <>
              {/* Backend has already calculated category-based environmental data */}
              <div className="impact-row"><div className="impact-label">Environmental Score</div><div className="impact-value">{environmental?.score !== undefined && environmental?.score !== null ? `${environmental.score} / 100` : (environmental?.estimated_score !== undefined && environmental?.estimated_score !== null ? `${environmental.estimated_score} / 100` : 'Estimated')}</div></div>
              <div className="impact-row"><div className="impact-label">Score Range</div><div className="impact-value">{environmental?.score_range || 'Category-based estimate'}</div></div>
              <div className="impact-row"><div className="impact-label">Impact Level</div><div className="impact-value">{environmental?.impact_level || 'Data unavailable'}</div></div>
              <div className="impact-row"><div className="impact-label">Carbon / Environmental</div><div className="impact-value">{environmental?.carbon_info || 'Category estimate'}</div></div>
              <div className="impact-row"><div className="impact-label">Packaging</div><div className="impact-value">{environmental?.packaging || 'Data unavailable'}</div></div>
              <div className="impact-row"><div className="impact-label">Material</div><div className="impact-value">{environmental?.packaging_material || 'Data unavailable'}</div></div>
              <div className="impact-row"><div className="impact-label">Recycling</div><div className="impact-value">{environmental?.recycling || 'Data unavailable'}</div></div>
              <div className="impact-row"><div className="impact-label">Source</div><div className="impact-value">{sourceDisplay}</div></div>
              <div className="impact-row"><div className="impact-label">Status</div><div className="impact-value">{statusMessage}</div></div>

              {environmentalFactors.length > 0 && (
                <div className="factors">
                  {environmentalFactors.slice(0, 6).map((factor) => (
                    <span className="chip" key={factor}>{formatTaxonomyLabel(factor) || factor}</span>
                  ))}
                </div>
              )}
            </>
          )}

          {productStatus === 'UNAVAILABLE' && (
            <>
              <div className="impact-row"><div className="impact-label">Environmental Impact</div><div className="impact-value">Data unavailable</div></div>
              <div className="impact-row"><div className="impact-label">Reason</div><div className="impact-value">Insufficient product information</div></div>
              <div className="impact-row"><div className="impact-label">Status</div><div className="impact-value">Unavailable</div></div>
            </>
          )}
        </div>
      </section>

      {/* Environmental Summary (compact) */}
      <section className="env-summary">
        <p className="section-label">Environmental Summary</p>
        <div className="stat-grid">
          <div className="stat-card">
            <div className="stat-label">Impact</div>
            <div className="stat-value">{environmental?.impact_level || impactLabel || 'Data unavailable'}</div>
          </div>

          <div className="stat-card">
            <div className="stat-label">Packaging</div>
            <div className="stat-value small">{packaging}</div>
          </div>

          <div className="stat-card">
            <div className="stat-label">Recycling</div>
            <div className="stat-value small">{recyclingInfo}</div>
          </div>

          <div className="stat-card">
            <div className="stat-label">Category</div>
            <div className="stat-value small">{category || categoryLabel}</div>
          </div>
        </div>

        <div className="what-this-means">
          <small>
            {productStatus === 'CATEGORY_ESTIMATE'
              ? 'These values are estimated from the product category because product-specific environmental data was not available.'
              : 'These values are based on product-specific information available from Open Food Facts.'}
          </small>
        </div>
      </section>

      <section className="alternative-section">
        <p className="section-label">🌱 Greener Alternative</p>
        <div className="alternative-card">
          <div className="alt-source-label">{productStatus === 'CATEGORY_ESTIMATE' ? 'CATEGORY-BASED SUGGESTION' : 'PRODUCT-BASED SUGGESTION'}</div>
          <h3>Suggested alternative</h3>
          <p className="alt-name">{greenerAlternativeLabel}</p>
          <p className="alt-reason"><strong>Why:</strong> {greenerAlternativeReason}</p>
        </div>
      </section>

      {/* Eco Tip */}
      <div className="eco-tip">
        <strong>ECO TIP</strong>
        <div className="eco-tip-text">
          {String(category || categoryLabel).toLowerCase().includes('water')
            ? 'Consider a reusable bottle where safe refill water is available.'
            : String(category || categoryLabel).toLowerCase().includes('snack')
              ? 'Choosing bulk or minimally packaged snacks can reduce packaging waste.'
              : String(category || categoryLabel).toLowerCase().includes('detergent') || String(category || categoryLabel).toLowerCase().includes('cleaner')
                ? 'Concentrated or refill products can reduce packaging material.'
                : 'Choosing products with less packaging, reusable formats, or refill options can help reduce packaging waste.'}
        </div>
      </div>

      <div className="description-box">
        <dt>Description</dt>
        <dd>{description}</dd>
      </div>

      <div className="scan-again">
        <button className="btn-primary" onClick={() => window.location.reload()}>
          🔄 Scan Another Product
        </button>
      </div>
    </aside>
  );
}

function environmentStatus(product, environmental, environmentalData) {
  const env = environmental || {};
  const actualValues = [
    product?.eco_rating,
    product?.environmental_score,
    environmentalData?.eco_score_grade,
    environmentalData?.ecoscore_grade,
    environmentalData?.eco_score_score,
    environmentalData?.ecoscore_score,
    environmentalData?.carbon_footprint_100g,
    environmentalData?.carbon_footprint_from_known_ingredients_100g,
    environmentalData?.environment_impact_level,
  ];

  const hasActual = actualValues.some((value) => {
    if (value === null || value === undefined || value === '') return false;
    if (Array.isArray(value)) return value.some((item) => item !== null && item !== undefined && String(item).trim() !== '');
    const text = String(value).trim().toLowerCase();
    if (['unknown', 'data unavailable', 'n/a', 'na', 'null', 'none', 'estimated', 'category estimate'].includes(text)) return false;
    if (text.startsWith('en:')) return false;
    if (text.includes('packaging_text_')) return false;
    return true;
  });

  if (hasActual) return 'PRODUCT_DATA';
  if (env && (env.data_status === 'CATEGORY_ESTIMATE' || env.impact_level || env.packaging || env.recycling)) return 'CATEGORY_ESTIMATE';
  return 'UNAVAILABLE';
}

function resolveDisplayValue(primaryProduct, primaryKeys, secondaryProduct, secondaryKeys) {
  const firstPrimary = firstAvailable(primaryProduct, primaryKeys);
  if (firstPrimary !== null && firstPrimary !== undefined && firstPrimary !== 'Data unavailable') return firstPrimary;
  const firstSecondary = firstAvailable(secondaryProduct, secondaryKeys);
  if (firstSecondary !== null && firstSecondary !== undefined && firstSecondary !== 'Data unavailable') return firstSecondary;
  return 'Data unavailable';
}
