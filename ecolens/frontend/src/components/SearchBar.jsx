export default function SearchBar({ value, onChange, onSearch }) {
  return (
    <form
      className="search-bar"
      onSubmit={(event) => {
        event.preventDefault();
        onSearch();
      }}
    >
      <input
        type="search"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Search by product name, brand, category, or barcode"
        aria-label="Search products"
      />
      <button type="submit">Search</button>
    </form>
  );
}
