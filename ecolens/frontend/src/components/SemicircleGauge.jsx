import React, { useEffect, useRef } from 'react';

function clamp(v, a = 0, b = 1) {
  return Math.max(a, Math.min(b, v));
}

export default function SemicircleGauge({ score, label = 'Environmental Score', impact }) {
  const fgRef = useRef(null);
  const percent = score === null || score === undefined ? null : clamp(Number(score) / 100, 0, 1);

  useEffect(() => {
    const fg = fgRef.current;
    if (!fg || percent === null) return;
    const length = fg.getTotalLength();
    fg.style.strokeDasharray = length;
    // animate dashoffset to reveal percent of the semicircle
    fg.style.transition = 'stroke-dashoffset 700ms cubic-bezier(.2,.9,.2,1)';
    // show percent of arc from left->right
    fg.style.strokeDashoffset = String(length * (1 - percent));
  }, [percent, score]);

  if (percent === null || Number.isNaN(percent)) {
    return (
      <div className="gauge-container">
        <div className="gauge-unavailable">Score unavailable</div>
        <div className="gauge-label">{label}</div>
      </div>
    );
  }

  return (
    <div className="gauge-container" role="img" aria-label={`${label}: ${Math.round(score)} out of 100`}>
      <svg viewBox="0 0 200 100" className="gauge-svg" preserveAspectRatio="xMidYMid meet">
        {/* background track */}
        <path
          d="M20,100 A80,80 0 0,1 180,100"
          fill="none"
          stroke="#e6efe9"
          strokeWidth="16"
          strokeLinecap="round"
        />

        {/* foreground indicator (same path) */}
        <path
          ref={fgRef}
          d="M20,100 A80,80 0 0,1 180,100"
          fill="none"
          stroke="url(#g)"
          strokeWidth="16"
          strokeLinecap="round"
          transform="translate(0,0)"
        />

        <defs>
          <linearGradient id="g" x1="0%" x2="100%" y1="0%" y2="0%">
            <stop offset="0%" stopColor="#2f8f5b" />
            <stop offset="100%" stopColor="#27a85f" />
          </linearGradient>
        </defs>

        {/* center text */}
        <text x="100" y="60" textAnchor="middle" className="gauge-score" aria-hidden>
          {Math.round(score)}
        </text>
        <text x="100" y="82" textAnchor="middle" className="gauge-scale" aria-hidden>
          /100
        </text>
      </svg>
      <div className="gauge-meta">
        <div className="gauge-label">{label}</div>
        {impact && <div className="gauge-impact">{impact}</div>}
      </div>
    </div>
  );
}
