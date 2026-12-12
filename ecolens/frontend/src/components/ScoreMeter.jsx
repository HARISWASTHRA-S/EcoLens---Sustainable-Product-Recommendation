import React from 'react';
import '../styles/ScoreMeter.css';

/**
 * ScoreMeter Component
 * 
 * Displays an environmental score (0–100) with a visual meter and impact level.
 * Higher score = lower environmental impact (better).
 * 
 * Props:
 * - score: number (0–100) or null
 * - scoreRange: string (e.g. "35–50") or null
 * - impactLevel: string (e.g. "Moderate–High")
 * - status: "PRODUCT_DATA" | "CATEGORY_ESTIMATE" | "UNAVAILABLE"
 * - source: string (e.g. "Open Food Facts" or "EcoLens category estimate")
 */
export default function ScoreMeter({
  score,
  scoreRange,
  impactLevel,
  status,
  source,
}) {
  if (score === null || score === undefined) {
    return (
      <div className="score-meter-container unavailable">
        <div className="score-unavailable">
          <p className="score-value">Data unavailable</p>
          <p className="score-note">No environmental data for this product</p>
        </div>
      </div>
    );
  }

  // Calculate position on meter (0–100 scale)
  const position = Math.min(100, Math.max(0, score));
  
  // Determine color based on score
  let colorClass = 'score-high-impact';
  if (score >= 90) colorClass = 'score-very-low-impact';
  else if (score >= 75) colorClass = 'score-low-impact';
  else if (score >= 60) colorClass = 'score-low-moderate-impact';
  else if (score >= 45) colorClass = 'score-moderate-impact';
  else if (score >= 30) colorClass = 'score-moderate-high-impact';

  // Status badge
  const isEstimate = status === 'CATEGORY_ESTIMATE';
  const statusBadge = isEstimate ? '📊 Estimated' : '✓ Product Data';

  return (
    <div className={`score-meter-container ${colorClass}`}>
      <div className="score-header">
        <div className="score-display">
          <span className="score-number">{score}</span>
          <span className="score-total">/ 100</span>
        </div>
        <div className="score-info">
          <p className="impact-level">{impactLevel}</p>
          <p className={`status-badge ${isEstimate ? 'estimate' : 'product'}`}>
            {statusBadge}
          </p>
        </div>
      </div>

      {/* Visual Meter */}
      <div className="meter-container">
        <div className="meter-background">
          <div
            className={`meter-indicator ${colorClass}`}
            style={{ width: `${position}%` }}
          />
        </div>
        <div className="meter-labels">
          <span className="meter-low">High Impact</span>
          <span className="meter-high">Lower Impact</span>
        </div>
      </div>

      {/* Additional Info */}
      <div className="score-footer">
        {scoreRange && (
          <p className="score-range">
            <strong>Typical range:</strong> {scoreRange} / 100
          </p>
        )}
        {isEstimate && (
          <p className="score-explanation">
            Estimated from product category because product-specific
            environmental data was unavailable.
          </p>
        )}
        <p className="score-source">
          <strong>Source:</strong> {source}
        </p>
      </div>
    </div>
  );
}
