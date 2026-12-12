import { useEffect, useState } from 'react';
import ProductCard from '../components/ProductCard';
import ProductDetails from '../components/ProductDetails';
import SearchBar from '../components/SearchBar';

export default function ProductsPage() {
  const [products, setProducts] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchLoading, setSearchLoading] = useState(false);
  const [error, setError] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [hasSearched, setHasSearched] = useState(false);

  useEffect(() => {
    const loadProducts = async () => {
      try {
        const response = await fetch('/api/products');
        if (!response.ok) {
          throw new Error('Could not load products.');
        }

        const data = await response.json();
        setProducts(data);
        setSelectedProduct(data[0] ?? null);
      } catch (fetchError) {
        setError('Could not load product data from the backend.');
      } finally {
        setLoading(false);
      }
    };

    loadProducts();
  }, []);

  const runSearch = async () => {
    const trimmedSearchTerm = searchTerm.trim();

    if (!trimmedSearchTerm) {
      setError('');
      setHasSearched(false);
      setLoading(true);

      try {
        const response = await fetch('/api/products');
        if (!response.ok) {
          throw new Error('Could not load products.');
        }

        const data = await response.json();
        setProducts(data);
        setSelectedProduct(data[0] ?? null);
      } catch (fetchError) {
        setError('Could not load product data from the backend.');
      } finally {
        setLoading(false);
      }

      return;
    }

    setSearchLoading(true);
    setError('');
    setHasSearched(true);

    try {
      const response = await fetch(`/api/search?q=${encodeURIComponent(trimmedSearchTerm)}`);
      if (!response.ok) {
        throw new Error('Could not search products.');
      }

      const data = await response.json();
      setProducts(data);
      setSelectedProduct(data[0] ?? null);
    } catch (fetchError) {
      setError('Could not search products from the backend.');
    } finally {
      setSearchLoading(false);
    }
  };

  return (
    <section className="products-layout">
      <div className="products-intro card">
        <p className="section-label">Products</p>
        <h1>EcoLens Product List</h1>
        <p className="subtitle">These are the demo products coming from the Flask API at /api/products.</p>
        <SearchBar value={searchTerm} onChange={setSearchTerm} onSearch={runSearch} />
      </div>

      {loading && <div className="card status-card">Loading products...</div>}
      {searchLoading && <div className="card status-card">Searching products...</div>}
      {error && <div className="card status-card error">{error}</div>}

      {!loading && !searchLoading && !error && products.length === 0 && hasSearched && (
        <div className="card status-card empty-state">No products found</div>
      )}

      {!loading && !searchLoading && !error && products.length > 0 && (
        <div className="products-grid-layout">
          <div className="products-grid">
            {products.map((product) => (
              <ProductCard
                key={product.id}
                product={product}
                onViewDetails={setSelectedProduct}
                isSelected={selectedProduct?.id === product.id}
              />
            ))}
          </div>

          <ProductDetails product={selectedProduct} />
        </div>
      )}
    </section>
  );
}
