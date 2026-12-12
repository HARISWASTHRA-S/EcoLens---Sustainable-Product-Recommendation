export function formatTaxonomyLabel(value) {
  if (!value) return null;
  // Accept single string like 'en:confectionary_based_spreads' or plain tokens
  const s = String(value).trim();
  if (!s) return null;

  // Remove language prefixes like en:, fr:, de:, es:
  const withoutPrefix = s.replace(/^[a-z]{2}:/i, '');
  // Remove stray payload ids like packaging_text_XX
  const cleaned = withoutPrefix.replace(/packaging_text_[^,\s]+/gi, '').trim();
  // Remove timestamps
  const noTimestamp = cleaned.replace(/\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(.\d+)?/g, '').trim();
  // replace underscores and hyphens with spaces
  const spaced = noTimestamp.replace(/[_\-]+/g, ' ');

  // collapse multi-spaces
  const collapsed = spaced.replace(/\s+/g, ' ').trim();
  if (!collapsed) return null;

  // Title case (simple)
  return collapsed.split(' ').map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
}

export function formatCategoryList(raw) {
  if (!raw) return null;
  let items = [];
  if (Array.isArray(raw)) items = raw.slice();
  else if (typeof raw === 'string') {
    // comma separated
    items = raw.split(/[,;]+/).map((s) => s.trim()).filter(Boolean);
  } else {
    return null;
  }

  const seen = new Set();
  const out = [];
  for (const it of items) {
    const f = formatTaxonomyLabel(it) || it;
    if (!f) continue;
    const key = f.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(f);
    if (out.length >= 3) break;
  }
  return out.length > 0 ? out : null;
}

export function chooseFriendlyCategory(formattedList, detectedCategory) {
  // If the detector provided a specific category label, prefer that
  if (detectedCategory && typeof detectedCategory === 'string') return detectedCategory;
  if (!formattedList) return null;
  // Simple heuristics: if list contains 'Chocolate' or 'Spread' prefer 'Chocolate / Sweet Spread'
  const joined = formattedList.join(' ').toLowerCase();
  if (joined.includes('chocolate') || joined.includes('spread')) return 'Chocolate / Sweet Spread';
  if (joined.includes('chip') || joined.includes('snack')) return 'Snacks';
  if (joined.includes('noodle')) return 'Instant Noodles';
  if (joined.includes('biscuit') || joined.includes('cookie')) return 'Biscuits / Cookies';
  if (joined.includes('soft') && joined.includes('drink')) return 'Soft Drinks';
  if (joined.includes('water')) return 'Bottled Water';
  if (joined.includes('milk') || joined.includes('dairy')) return 'Dairy';
  if (joined.includes('cereal') || joined.includes('grain')) return 'Cereals / Grains';
  if (joined.includes('canned') || joined.includes('can')) return 'Canned Food';
  if (joined.includes('fruit') || joined.includes('vegetable') || joined.includes('fresh')) return 'Fresh Produce';
  // fallback to first formatted value
  return formattedList[0];
}

export function formatPackaging(product, environmental, environmentalData) {
  // Prefer structured `packagings` if present (array of objects)
  const pkgs = product?.packagings || environmental?.packagings || environmentalData?.packagings;
  if (Array.isArray(pkgs) && pkgs.length > 0) {
    const parts = [];
    for (const p of pkgs) {
      if (!p) continue;
      const mat = p.material || p.materials || p.material_type || p.materials_tags || p.material_tag;
      const shape = p.shape || p.packaging || p.type || p.shape_tag;
      const maybe = [];
      if (mat) {
        if (Array.isArray(mat)) maybe.push(mat.map(formatTaxonomyLabel).filter(Boolean).join(' / '));
        else maybe.push(formatTaxonomyLabel(mat));
      }
      if (shape) maybe.push(formatTaxonomyLabel(shape));
      if (maybe.length) parts.push(maybe.join(' + '));
    }
    if (parts.length) return parts.join(' ; ');
  }

  const rawText = product?.packaging || product?.packaging_text || environmental?.packaging || environmentalData?.packaging || product?.packaging_text_entries || null;
  if (rawText && typeof rawText === 'string') {
    const cleaned = rawText.replace(/packaging_text_[^\s,]+/gi, '').replace(/\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?/g, '').trim();
    if (cleaned && cleaned.length > 2 && !/^(test|unknown)$/i.test(cleaned)) {
      const lower = cleaned.toLowerCase();
      if (lower.includes('glass')) return 'Typical glass jar';
      return cleaned;
    }
  }

  const detectedCat = product?.category || environmental?.category || null;
  const catKey = String(detectedCat || '').toLowerCase();
  if (catKey.includes('chocolate') || catKey.includes('spread')) return 'Typical glass jar';
  if (detectedCat) return 'Typical category packaging';

  return 'Data unavailable';
}

export function formatPackagingMaterial(product, environmental, environmentalData) {
  const materialCandidates = [];
  const pkgs = product?.packagings || environmental?.packagings || environmentalData?.packagings;
  if (Array.isArray(pkgs)) {
    for (const p of pkgs) {
      if (!p) continue;
      if (p.material) {
        if (Array.isArray(p.material)) materialCandidates.push(...p.material);
        else materialCandidates.push(p.material);
      }
      if (p.materials) materialCandidates.push(...p.materials);
    }
  }
  if (materialCandidates.length) {
    const uniq = Array.from(new Set(materialCandidates.map((m) => formatTaxonomyLabel(m)).filter(Boolean)));
    if (uniq.length) return uniq.join(' / ');
  }
  const raw = product?.packaging || environmental?.packaging || environmentalData?.packaging;
  if (raw && typeof raw === 'string') {
    const lower = raw.toLowerCase();
    if (lower.includes('glass')) return 'Glass with lid/components';
    const mat = [];
    if (lower.includes('glass')) mat.push('Glass');
    if (lower.includes('plastic')) mat.push('Plastic');
    if (lower.includes('paper') || lower.includes('cardboard')) mat.push('Paper / Cardboard');
    if (mat.length) return mat.join(' / ');
  }
  const detectedCat = product?.category || environmental?.category || null;
  const catKey = String(detectedCat || '').toLowerCase();
  if (catKey.includes('chocolate') || catKey.includes('spread')) return 'Glass with lid/components';
  return 'Data unavailable';
}

const RECYCLING_MAP = [
  { re: /recycle/i, out: 'Recyclable through appropriate sorting/recycling collection' },
  { re: /glass/i, out: 'Recyclable through glass collection' },
  { re: /household-waste|household waste|household/i, out: 'Dispose with household waste' },
  { re: /sorting-bin|sorting bin/i, out: 'Recyclable through appropriate sorting/recycling collection' },
];

export function formatRecycling(raw) {
  if (!raw) return 'Depends on packaging material and local facilities';
  let candidates = [];
  if (Array.isArray(raw)) candidates = raw;
  else if (typeof raw === 'string') candidates = raw.split(/[,;]+/).map((s) => s.trim()).filter(Boolean);
  else return 'Depends on packaging material and local facilities';

  for (const c of candidates) {
    const label = formatTaxonomyLabel(c) || c;
    for (const m of RECYCLING_MAP) {
      if (m.re.test(label)) return m.out;
    }
  }

  return 'Depends on packaging material and local facilities';
}

export function cleanProductDescription(product, formattedCategory) {
  const desc = product?.description || product?.generic_name || product?.product_description || null;
  if (desc && typeof desc === 'string' && desc.trim().length > 3) return desc.trim();
  if (formattedCategory) {
    const key = String(formattedCategory).toLowerCase();
    if (key.includes('chocolate') || key.includes('spread')) {
      return 'Chocolate and hazelnut spread made from sugar, vegetable fat, hazelnuts, cocoa and milk ingredients.';
    }
    return `${formattedCategory} category product.`;
  }
  return 'Product description unavailable.';
}

export function getGreenerAlternativeSuggestion(existingAlt, categoryKey) {
  if (existingAlt && existingAlt !== 'Data unavailable') return existingAlt;
  if (!categoryKey) return 'Choose lower-packaging or refill options when available.';
  const key = String(categoryKey).toLowerCase();
  if (key.includes('spread')) return 'Minimally packaged or refillable chocolate/nut spread where available';
  if (key.includes('snack') || key.includes('chip')) return 'Bulk or minimally packaged snack';
  if (key.includes('noodle')) return 'Bulk or minimally packaged dried noodles';
  if (key.includes('biscuit') || key.includes('cookie')) return 'Choose larger-format or minimally packaged biscuits';
  if (key.includes('soft') && key.includes('drink')) return 'Reusable/refillable beverage option';
  if (key.includes('water')) return 'Use a reusable bottle where safe refill water is available';
  if (key.includes('dairy')) return 'Lower-packaging or locally produced dairy where available';
  return 'Choose lower-packaging or refill options when available.';
}

export function getEnvironmentalProfile(categoryKey) {
  if (!categoryKey) return null;
  const key = String(categoryKey).toLowerCase().trim();
  const normalized = key.replace(/[^a-z0-9]+/g, ' ').trim();

  const profiles = {
    'fresh produce': {
      category: 'Fresh Produce', impactLevel: 'Low–Moderate', carbonLevel: 'Low–Moderate', carbonEstimate: 'Approx. 0.3–1.0 kg CO₂e/kg', packaging: 'Usually minimal or lightweight packaging', material: 'Paper, cardboard or plastic where packaged', recycling: 'Depends on packaging material', factors: ['Agricultural production', 'Irrigation', 'Transportation', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose seasonal and locally available produce with minimal packaging', explanation: 'Seasonal produce with minimal packaging can reduce food and packaging impacts.',
    },
    'fruits vegetables': {
      category: 'Fruits & Vegetables', impactLevel: 'Low–Moderate', carbonLevel: 'Low–Moderate', carbonEstimate: 'Approx. 0.3–1.0 kg CO₂e/kg', packaging: 'Usually minimal or lightweight packaging', material: 'Paper, cardboard or plastic where packaged', recycling: 'Depends on packaging material', factors: ['Agricultural production', 'Transportation', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose seasonal and local produce with minimal packaging', explanation: 'Seasonal and local produce often reduce transport and packaging impacts.',
    },
    'dairy products': {
      category: 'Dairy Products', impactLevel: 'Moderate–High', carbonLevel: 'Moderate–High', carbonEstimate: 'Approx. 1.5–3.0 kg CO₂e/kg', packaging: 'Plastic containers, cartons or bottles', material: 'Plastic / cardboard / multilayer packaging', recycling: 'Depends on packaging material and local facilities', factors: ['Dairy farming', 'Processing', 'Refrigeration', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Consider lower-packaging or suitable plant-based alternatives where appropriate', explanation: 'Dairy can have high production and refrigeration impacts, which vary by product type and packaging.',
    },
    'meat poultry': {
      category: 'Meat & Poultry', impactLevel: 'High', carbonLevel: 'High', carbonEstimate: 'Approx. 3–30+ kg CO₂e/kg depending on product type', packaging: 'Plastic trays, film or vacuum packaging', material: 'Plastic / multilayer packaging', recycling: 'Depends on packaging material', factors: ['Animal production', 'Feed production', 'Processing', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Consider plant-based or lower-impact protein options', explanation: 'Animal protein products often have substantially higher climate impacts than plant-based options.',
    },
    'biscuits cookies': {
      category: 'Biscuits & Cookies', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–2.5 kg CO₂e/kg', packaging: 'Plastic film and cardboard', material: 'Plastic / cardboard', recycling: 'Cardboard is generally recyclable; plastic depends on local facilities', factors: ['Agricultural ingredients', 'Baking', 'Processing', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose products with recyclable or reduced packaging', explanation: 'Baked goods often have moderate impacts from ingredients, processing and packaging.',
    },
    'chips snacks': {
      category: 'Chips & Snacks', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–3 kg CO₂e/kg', packaging: 'Flexible multilayer packaging', material: 'Plastic / multilayer film', recycling: 'Often limited and depends on local collection systems', factors: ['Crop production', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose larger packs, recyclable packaging or minimally packaged snacks', explanation: 'Snack foods often have moderate impacts from processing and difficult-to-recycle multilayer packaging.',
    },
    'chocolate confectionery': {
      category: 'Chocolate & Confectionery', impactLevel: 'Moderate–High', carbonLevel: 'Moderate–High', carbonEstimate: 'Approx. 2–5 kg CO₂e/kg', packaging: 'Plastic film, paper or cardboard packaging', material: 'Paper / cardboard / plastic', recycling: 'Depends on packaging material', factors: ['Cocoa sourcing', 'Sugar production', 'Processing', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose responsibly sourced cocoa and reduced packaging', explanation: 'Chocolate and confectionery products can have notable upstream and packaging-related impacts.',
    },
    'chocolate hazelnut spread': {
      category: 'Chocolate & Hazelnut Spread', impactLevel: 'Moderate–High', carbonLevel: 'Moderate–High', carbonEstimate: 'Approx. 1.5–2.5 kg CO₂e/kg', packaging: 'Typical glass jar', material: 'Glass with lid/components', recycling: 'Depends on packaging material and local facilities', factors: ['Agricultural production', 'Cocoa and hazelnut sourcing', 'Food processing', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose minimally packaged or refillable spread options where available', explanation: 'Spread products can have moderate to high impacts from ingredients, processing and packaging.',
    },
    'breakfast cereals': {
      category: 'Breakfast Cereals', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 0.8–2 kg CO₂e/kg', packaging: 'Cardboard box with inner plastic bag', material: 'Cardboard / plastic', recycling: 'Cardboard is generally recyclable; inner packaging depends on facilities', factors: ['Grain production', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose products with recyclable or minimal packaging', explanation: 'Breakfast cereal footprints are usually driven by grain production and packaging choices.',
    },
    'instant noodles': {
      category: 'Instant Noodles', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–2.5 kg CO₂e/kg', packaging: 'Flexible plastic or multilayer packaging', material: 'Plastic / multilayer film', recycling: 'Often limited depending on local facilities', factors: ['Grain production', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose products with reduced or recyclable packaging', explanation: 'Ultra-processed foods and single-use packaging often increase environmental impact.',
    },
    'rice grains': {
      category: 'Rice & Grains', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–3 kg CO₂e/kg depending on crop and production', packaging: 'Plastic or paper packaging', material: 'Plastic / paper', recycling: 'Depends on packaging material', factors: ['Crop production', 'Water use', 'Processing', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose locally produced grains and reduced packaging', explanation: 'Grain products are generally moderate impact, with the main drivers being agriculture and packaging.',
    },
    'pasta': {
      category: 'Pasta', impactLevel: 'Low–Moderate', carbonLevel: 'Low–Moderate', carbonEstimate: 'Approx. 0.8–1.5 kg CO₂e/kg', packaging: 'Cardboard or plastic packaging', material: 'Cardboard / plastic', recycling: 'Depends on packaging', factors: ['Grain production', 'Processing', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose recyclable cardboard packaging', explanation: 'Pasta is usually lower impact than more processed foods, but packaging still matters.',
    },
    'canned foods': {
      category: 'Canned Foods', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–2.5 kg CO₂e/kg', packaging: 'Metal can', material: 'Steel or aluminium', recycling: 'Metal packaging is widely recyclable where collection exists', factors: ['Agricultural production', 'Processing', 'Canning', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose recyclable metal packaging and appropriate portion sizes', explanation: 'Canned foods can be moderate-impact because of food processing and metal packaging.',
    },
    'frozen foods': {
      category: 'Frozen Foods', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–3 kg CO₂e/kg', packaging: 'Plastic or cardboard packaging', material: 'Plastic / cardboard', recycling: 'Depends on packaging material', factors: ['Agriculture', 'Processing', 'Freezing', 'Cold-chain storage', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose minimally packaged products and efficient storage', explanation: 'Cold-chain storage and packaging add burden to frozen foods.',
    },
    'sauces condiments': {
      category: 'Sauces & Condiments', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–2.5 kg CO₂e/kg', packaging: 'Glass jar or plastic bottle', material: 'Glass / plastic', recycling: 'Depends on packaging material', factors: ['Ingredient production', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose refillable or recyclable packaging', explanation: 'Sauces and condiments often carry a moderate impact from ingredients, processing and packaging.',
    },
    'soft drinks': {
      category: 'Soft Drinks', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 0.5–1.5 kg CO₂e/kg', packaging: 'PET bottle, aluminium can or glass bottle', material: 'Plastic / aluminium / glass', recycling: 'Recyclable where facilities exist', factors: ['Ingredient production', 'Beverage processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose reusable or recyclable containers and avoid unnecessary single-use formats', explanation: 'Beverages are influenced by packaging and transport, especially when sold in single-use containers.',
    },
    'bottled water': {
      category: 'Bottled Water', impactLevel: 'Low–Moderate', carbonLevel: 'Low–Moderate', carbonEstimate: 'Approx. 0.1–0.5 kg CO₂e/kg excluding unusual transport conditions', packaging: 'PET bottle', material: 'PET plastic', recycling: 'PET is recyclable where collection facilities exist', factors: ['Water treatment', 'Bottle production', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Use tap or filtered water with a reusable bottle where safe and practical', explanation: 'Bottled water often has a higher packaging-related burden than tap or refillable water.',
    },
    'coffee': {
      category: 'Coffee', impactLevel: 'Moderate–High', carbonLevel: 'Moderate–High', carbonEstimate: 'Approx. 5–10 kg CO₂e/kg depending on production and preparation', packaging: 'Plastic, foil or composite packaging', material: 'Plastic / aluminium / paper composites', recycling: 'Depends on packaging structure', factors: ['Coffee cultivation', 'Processing', 'Roasting', 'Packaging'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose responsibly sourced coffee and recyclable or reduced packaging', explanation: 'Coffee has a notably higher footprint than many staples because of agricultural production and processing.',
    },
    'tea': {
      category: 'Tea', impactLevel: 'Low–Moderate', carbonLevel: 'Low–Moderate', carbonEstimate: 'Approx. 1–3 kg CO₂e/kg', packaging: 'Paper, cardboard and plastic or composite packaging', material: 'Paper / cardboard / plastic', recycling: 'Depends on packaging structure', factors: ['Tea cultivation', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose loose-leaf or recyclable packaging where practical', explanation: 'Tea is typically lower impact than many processed foods, though packaging still matters.',
    },
    'juice': {
      category: 'Juice', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 0.5–1.5 kg CO₂e/kg', packaging: 'Carton, PET bottle or glass bottle', material: 'Cardboard composite / plastic / glass', recycling: 'Depends on packaging type and local facilities', factors: ['Fruit production', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose seasonal fruit or recyclable and reusable packaging', explanation: 'Fruit juice impacts depend largely on crop production and the type of packaging used.',
    },
    'plant based drinks': {
      category: 'Plant-Based Drinks', impactLevel: 'Low–Moderate', carbonLevel: 'Low–Moderate', carbonEstimate: 'Approx. 0.5–1.5 kg CO₂e/kg', packaging: 'Carton or bottle', material: 'Cardboard composite / plastic', recycling: 'Depends on packaging structure and local facilities', factors: ['Crop production', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose locally available options with recyclable packaging', explanation: 'Plant-based drinks are usually lower impact than animal products, but packaging still matters.',
    },
    'household cleaning products': {
      category: 'Household Cleaning Products', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Category estimate unavailable as a reliable universal range', packaging: 'Plastic bottle or refill pouch', material: 'Plastic', recycling: 'Depends on plastic type and local collection', factors: ['Chemical ingredient production', 'Manufacturing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose concentrated refills or refillable containers', explanation: 'Household cleaners often have moderate impact due to chemical manufacturing and packaging.',
    },
    'personal care products': {
      category: 'Personal Care Products', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Category estimate varies significantly by product', packaging: 'Plastic, glass or composite packaging', material: 'Plastic / glass / mixed materials', recycling: 'Depends on packaging', factors: ['Ingredient production', 'Manufacturing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose refillable or reduced-packaging options', explanation: 'Personal care products vary considerably, but packaging and manufacturing often dominate their impact.',
    },
    'other food products': {
      category: 'Other Food Products', impactLevel: 'Moderate', carbonLevel: 'Moderate', carbonEstimate: 'Approx. 1–3 kg CO₂e/kg depending on product type', packaging: 'Depends on product packaging', material: 'Depends on packaging material', recycling: 'Depends on material and local facilities', factors: ['Ingredient sourcing', 'Processing', 'Packaging', 'Transportation'], status: 'CATEGORY_ESTIMATE', source: 'EcoLens category estimate', greener_alternative: 'Choose minimally packaged or refillable formats where available', explanation: 'This category is intentionally broad because product-level details vary widely.',
    },
    'unknown product': {
      category: 'Unknown / General Product', impactLevel: 'Data unavailable', carbonLevel: 'Data unavailable', carbonEstimate: 'Data unavailable', packaging: 'Product packaging data unavailable', material: 'Data unavailable', recycling: 'Depends on packaging material and local facilities', factors: [], status: 'UNAVAILABLE', source: 'EcoLens', greener_alternative: 'Consider products with minimal packaging and recyclable materials', explanation: 'There is not enough product or category information to estimate a product-specific or category-level footprint.',
    },
  };

  const match = profiles[normalized] || profiles[normalized.replace(/[^a-z0-9]+/g, ' ').trim()];
  if (match) return match;

  if (normalized.includes('chocolate') && normalized.includes('spread')) return profiles['chocolate hazelnut spread'];
  if (normalized.includes('chips') || normalized.includes('snack')) return profiles['chips snacks'];
  if (normalized.includes('noodle')) return profiles['instant noodles'];
  if (normalized.includes('biscuit') || normalized.includes('cookie')) return profiles['biscuits cookies'];
  if (normalized.includes('soft') && normalized.includes('drink')) return profiles['soft drinks'];
  if (normalized.includes('water')) return profiles['bottled water'];
  if (normalized.includes('milk') || normalized.includes('dairy')) return profiles['dairy products'];
  if (normalized.includes('cereal') || normalized.includes('grain')) return profiles['breakfast cereals'];
  if (normalized.includes('canned') || normalized.includes('can')) return profiles['canned foods'];
  if (normalized.includes('fruit') || normalized.includes('vegetable') || normalized.includes('fresh')) return profiles['fresh produce'];
  return null;
}

export function getQuantityFallback(barcode, product) {
  if (!barcode && !product) return 'Data unavailable';
  return product?.quantity || product?.size || product?.quantity_text || 'Data unavailable';
}

export function getImpactLevelFromScore(score) {
  if (score === null || score === undefined) return 'Data unavailable';
  if (score >= 90) return 'Very Low';
  if (score >= 75) return 'Low';
  if (score >= 60) return 'Low–Moderate';
  if (score >= 45) return 'Moderate';
  if (score >= 30) return 'Moderate–High';
  return 'High';
}

export function calculateCategoryEnvironmentalScore(categoryKey) {
  if (!categoryKey) return null;
  const key = String(categoryKey).toLowerCase().trim();
  const normalized = key.replace(/[^a-z0-9]+/g, ' ').trim();

  const categoryScores = {
    'fresh produce': { min: 80, max: 95 },
    'fruits vegetables': { min: 80, max: 95 },
    'rice grains': { min: 65, max: 80 },
    'pasta': { min: 70, max: 85 },
    'bottled water': { min: 60, max: 80 },
    'tea': { min: 60, max: 75 },
    'coffee': { min: 40, max: 60 },
    'biscuits cookies': { min: 50, max: 65 },
    'soft drinks': { min: 50, max: 65 },
    'chips snacks': { min: 45, max: 60 },
    'instant noodles': { min: 45, max: 60 },
    'breakfast cereals': { min: 55, max: 70 },
    'dairy products': { min: 35, max: 55 },
    'chocolate confectionery': { min: 30, max: 50 },
    'chocolate hazelnut spread': { min: 35, max: 50 },
    'meat poultry': { min: 15, max: 40 },
    'seafood': { min: 30, max: 65 },
    'frozen foods': { min: 40, max: 60 },
    'canned foods': { min: 50, max: 70 },
    'sauces condiments': { min: 50, max: 65 },
  };

  const range = categoryScores[normalized];
  if (!range) {
    // Fallback pattern matching
    if (normalized.includes('chocolate') && normalized.includes('spread')) return 43;
    if (normalized.includes('chips') || normalized.includes('snack')) return 53;
    if (normalized.includes('noodle')) return 53;
    if (normalized.includes('biscuit') || normalized.includes('cookie')) return 58;
    if (normalized.includes('soft') && normalized.includes('drink')) return 58;
    if (normalized.includes('water')) return 70;
    if (normalized.includes('milk') || normalized.includes('dairy')) return 45;
    if (normalized.includes('cereal') || normalized.includes('grain')) return 63;
    if (normalized.includes('canned')) return 60;
    if (normalized.includes('fruit') || normalized.includes('vegetable') || normalized.includes('fresh')) return 88;
    return null;
  }

  // Calculate midpoint score
  return Math.round((range.min + range.max) / 2);
}

export function getScoreRangeForCategory(categoryKey) {
  if (!categoryKey) return null;
  const key = String(categoryKey).toLowerCase().trim();
  const normalized = key.replace(/[^a-z0-9]+/g, ' ').trim();

  const categoryScores = {
    'fresh produce': { min: 80, max: 95 },
    'fruits vegetables': { min: 80, max: 95 },
    'rice grains': { min: 65, max: 80 },
    'pasta': { min: 70, max: 85 },
    'bottled water': { min: 60, max: 80 },
    'tea': { min: 60, max: 75 },
    'coffee': { min: 40, max: 60 },
    'biscuits cookies': { min: 50, max: 65 },
    'soft drinks': { min: 50, max: 65 },
    'chips snacks': { min: 45, max: 60 },
    'instant noodles': { min: 45, max: 60 },
    'breakfast cereals': { min: 55, max: 70 },
    'dairy products': { min: 35, max: 55 },
    'chocolate confectionery': { min: 30, max: 50 },
    'chocolate hazelnut spread': { min: 35, max: 50 },
    'meat poultry': { min: 15, max: 40 },
    'seafood': { min: 30, max: 65 },
    'frozen foods': { min: 40, max: 60 },
    'canned foods': { min: 50, max: 70 },
    'sauces condiments': { min: 50, max: 65 },
  };

  const range = categoryScores[normalized];
  if (!range) {
    // Fallback pattern matching
    if (normalized.includes('chocolate') && normalized.includes('spread')) return [35, 50];
    if (normalized.includes('chips') || normalized.includes('snack')) return [45, 60];
    if (normalized.includes('noodle')) return [45, 60];
    if (normalized.includes('biscuit') || normalized.includes('cookie')) return [50, 65];
    if (normalized.includes('soft') && normalized.includes('drink')) return [50, 65];
    if (normalized.includes('water')) return [60, 80];
    if (normalized.includes('milk') || normalized.includes('dairy')) return [35, 55];
    if (normalized.includes('cereal') || normalized.includes('grain')) return [55, 70];
    if (normalized.includes('canned')) return [50, 70];
    if (normalized.includes('fruit') || normalized.includes('vegetable') || normalized.includes('fresh')) return [80, 95];
    return null;
  }

  return [range.min, range.max];
}
