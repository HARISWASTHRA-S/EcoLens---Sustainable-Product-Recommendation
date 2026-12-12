export default function AboutPage() {
  return (
    <div className="page-container">
      <section className="page-header card">
        <h1>About EcoLens</h1>
        <p className="subtitle">An educational tool for sustainable product awareness</p>
      </section>

      <section className="content-section card">
        <h2>What is EcoLens?</h2>
        <p>
          EcoLens is an educational web application designed to raise awareness about product sustainability and environmental impact.
          Using barcode scanning technology and a transparent environmental scoring system, EcoLens helps users understand the ecological
          implications of their purchasing decisions. This project was created as an educational prototype to demonstrate how technology
          can support sustainable consumer behavior.
        </p>
      </section>

      <section className="content-section card">
        <h2>Why is Product Sustainability Important?</h2>
        <p>
          Every product we consume has an environmental cost—from raw material extraction through manufacturing, packaging, transportation,
          and eventual disposal. According to environmental research:
        </p>
        <ul>
          <li><strong>Packaging waste:</strong> Global plastic consumption has reached crisis levels, with millions of tons ending up in landfills and oceans annually.</li>
          <li><strong>Carbon footprint:</strong> Product manufacturing and transportation significantly contribute to greenhouse gas emissions.</li>
          <li><strong>Resource depletion:</strong> Unsustainable sourcing of raw materials depletes natural resources and damages ecosystems.</li>
          <li><strong>Recyclability challenges:</strong> Products designed with mixed, non-recyclable materials often end up as waste despite recycling infrastructure.</li>
        </ul>
        <p>
          By making informed purchasing decisions, consumers can reduce their environmental footprint and support companies that prioritize sustainability.
        </p>
      </section>

      <section className="content-section card">
        <h2>How Does Barcode Scanning Work?</h2>
        <p>
          EcoLens uses barcode scanning to quickly identify products and retrieve their environmental data. Here's the process:
        </p>
        <ol>
          <li><strong>Scan the barcode:</strong> Use your device's camera or manual barcode entry to scan a product's barcode.</li>
          <li><strong>Barcode lookup:</strong> The barcode (typically 8-14 digits) is sent to the EcoLens backend API.</li>
          <li><strong>Product retrieval:</strong> The system searches the database for a matching product entry.</li>
          <li><strong>Data display:</strong> If found, the product's environmental data is returned and displayed on your device instantly.</li>
          <li><strong>Not found:</strong> If the barcode isn't in the database, the app suggests browsing the product list or trying another product.</li>
        </ol>
        <p className="note">
          <strong>Note:</strong> EcoLens currently uses a demo database of 10 sample products with barcode range 100000000001–100000000010 for educational purposes.
        </p>
      </section>

      <section className="content-section card">
        <h2>How is the Environmental Score Calculated?</h2>
        <p>
          EcoLens uses a transparent, rule-based scoring system that evaluates four key environmental factors:
        </p>
        <div className="scoring-breakdown">
          <div className="scoring-item">
            <h4>🔄 Recyclability (0 to +15 points)</h4>
            <p>
              Scores are based on whether the product is recyclable and its recyclability percentage.
              Fully recyclable products with high recyclability rates receive maximum points, while non-recyclable products
              receive a -15 point penalty.
            </p>
          </div>
          <div className="scoring-item">
            <h4>📦 Packaging Material (−10 to +12 points)</h4>
            <p>
              Different materials have different environmental impacts. Refillable/reusable packaging earns +12 points.
              Eco-friendly materials like molded fiber and paper earn +8 points. Aluminum and glass earn +7 points.
              Recycled plastic earns +4 points. Mixed or single-use plastics incur penalties up to −10 points.
            </p>
          </div>
          <div className="scoring-item">
            <h4>🧴 Plastic Usage (0 to −20 points)</h4>
            <p>
              Products with minimal plastic usage (≤5%) receive no penalty. Plastic usage increases penalties progressively:
              10% usage = −3 points, 20% = −8 points, 30% = −12 points, 40% = −16 points, &gt;40% = −20 points.
            </p>
          </div>
          <div className="scoring-item">
            <h4>☁️ Carbon Footprint (0 to −18 points)</h4>
            <p>
              Estimated carbon footprint (kg CO₂ equivalent) affects the score. Lower footprints (&lt;1 kg CO₂) receive no penalty.
              Higher footprints receive progressively larger penalties up to −18 points for products with &gt;4.5 kg CO₂.
            </p>
          </div>
        </div>
        <p>
          <strong>Base Score:</strong> All products start with a base score of 100. Adjustments are applied based on the four factors above.
          The final score is clamped between 0–100 and converted to a letter rating:
        </p>
        <div className="rating-scale">
          <div className="rating-row rating-a-plus">A+: 90–100 (Excellent)</div>
          <div className="rating-row rating-a">A: 80–89 (Very Good)</div>
          <div className="rating-row rating-b">B: 70–79 (Good)</div>
          <div className="rating-row rating-c">C: 60–69 (Fair)</div>
          <div className="rating-row rating-d">D: 50–59 (Poor)</div>
          <div className="rating-row rating-e">E: 0–49 (Very Poor)</div>
        </div>
      </section>

      <section className="content-section card">
        <h2>How Does EcoLens Help the Environment?</h2>
        <p>
          EcoLens supports environmental conservation in several ways:
        </p>
        <ul>
          <li><strong>Consumer awareness:</strong> By showing environmental impacts at the point of purchase, users become more conscious of their choices.</li>
          <li><strong>Market signal:</strong> When consumers choose products with higher eco ratings, companies respond by improving sustainability practices.</li>
          <li><strong>Educational value:</strong> Users learn what makes products more or less sustainable (packaging, recyclability, carbon footprint).</li>
          <li><strong>Behavioral change:</strong> Transparent scoring encourages users to seek greener alternatives and reduce their consumption.</li>
          <li><strong>Data insights:</strong> Aggregate statistics on product databases can help identify sustainability trends and gaps.</li>
        </ul>
      </section>

      <section className="content-section card">
        <h2>How Does EcoLens Help Consumers?</h2>
        <p>
          EcoLens empowers consumers to make more informed purchasing decisions:
        </p>
        <ul>
          <li><strong>Quick product lookup:</strong> Scan a barcode instantly to learn environmental details without lengthy research.</li>
          <li><strong>Transparent scoring:</strong> See exactly why a product received its score—no black box algorithms.</li>
          <li><strong>Greener alternatives:</strong> Discover sustainable product recommendations to reduce your environmental footprint.</li>
          <li><strong>Educational resources:</strong> Learn about sustainability factors like recyclability, packaging, plastic use, and carbon footprint.</li>
          <li><strong>Dashboard insights:</strong> View aggregate statistics about product sustainability across the catalog.</li>
          <li><strong>Personal alignment:</strong> Make purchasing choices that align with your environmental values.</li>
        </ul>
      </section>

      <section className="content-section card important-disclaimer">
        <h2>⚠️ Important Limitations of This Project</h2>
        <p>
          It is critical to understand the scope and limitations of EcoLens as an educational prototype:
        </p>
        <ul>
          <li><strong>Educational prototype, not certification:</strong> EcoLens scores are estimates for educational purposes only. They are NOT official environmental certifications and should not be cited as such.</li>
          <li><strong>Demo database:</strong> The application uses a small database of 10 sample products with estimated environmental values, not real-world product data.</li>
          <li><strong>Simplified scoring:</strong> The rule-based scoring system is transparent and educational but simplified. Real environmental assessments (Life Cycle Assessments) are far more complex and data-intensive.</li>
          <li><strong>Estimated data:</strong> All product environmental metrics (carbon footprint, plastic usage, recyclability) are estimates based on product category and packaging type, not measured values from manufacturers.</li>
          <li><strong>Geographic variation:</strong> Recyclability and environmental impact vary significantly by region and local infrastructure. EcoLens does not account for geographic differences.</li>
          <li><strong>No official certification:</strong> Products are not officially certified or audited by environmental agencies. Users should refer to certified labels (e.g., FSC, EU Ecolabel, Cradle to Cradle) for authoritative information.</li>
          <li><strong>Third-party dependencies:</strong> Barcode scanning relies on browser camera APIs and @zxing/browser library. Compatibility varies by device and browser.</li>
          <li><strong>Limited product scope:</strong> This demo does not assess all factors relevant to product sustainability (e.g., labor practices, water use, biodiversity impact, social responsibility).</li>
        </ul>
      </section>

      <section className="content-section card">
        <h2>Future Scope & Enhancements</h2>
        <p>
          If EcoLens were further developed, potential enhancements could include:
        </p>
        <ul>
          <li><strong>Real product data:</strong> Integration with actual product databases (e.g., barcode registries, manufacturer APIs) and verified environmental certifications.</li>
          <li><strong>Life Cycle Assessment (LCA):</strong> Advanced environmental modeling based on ISO 14040/14044 LCA standards.</li>
          <li><strong>User accounts & tracking:</strong> Allow users to track their shopping history and calculate personal carbon/waste footprint.</li>
          <li><strong>Product ratings & reviews:</strong> Community-driven feedback on product sustainability and real-world performance.</li>
          <li><strong>Geolocation support:</strong> Tailor recommendations based on local recycling infrastructure and regional environmental priorities.</li>
          <li><strong>Sustainable brand directory:</strong> Curated list of eco-certified brands and products with verified environmental claims.</li>
          <li><strong>Education modules:</strong> Interactive lessons on sustainability topics, product categories, and consumer impact.</li>
          <li><strong>API for retailers:</strong> Integration with e-commerce platforms to display eco ratings at point-of-sale.</li>
          <li><strong>Mobile app:</strong> Native iOS/Android applications with offline barcode scanning capabilities.</li>
          <li><strong>Advanced analytics:</strong> Machine learning models to predict product sustainability and identify outliers.</li>
        </ul>
      </section>

      <section className="content-section card">
        <h2>Disclaimer</h2>
        <p>
          <strong>
            EcoLens is an educational tool designed for learning purposes. Environmental scores, data, and recommendations
            are estimates based on a simplified, rule-based system and do NOT constitute official environmental certifications
            or guarantees. Users should not rely solely on EcoLens for critical environmental or purchasing decisions.
            For authoritative environmental information, consult official product certifications, manufacturer data,
            and recognized environmental agencies (e.g., EU Ecolabel, FSC, Green Seal, Carbon Trust).
          </strong>
        </p>
      </section>
    </div>
  );
}
