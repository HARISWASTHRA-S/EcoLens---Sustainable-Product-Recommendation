export default function Navigation({ activePage, onNavigate }) {
  return (
    <header className="topbar">
      <div>
        <p className="eyebrow">EcoLens</p>
        <p className="topbar-subtitle">Sustainable Product Scanner</p>
      </div>

      <nav className="nav-links" aria-label="Primary navigation">
        <button className={activePage === 'home' ? 'nav-link active' : 'nav-link'} onClick={() => onNavigate('home')}>
          Home
        </button>
        <button className={activePage === 'scan' ? 'nav-link active' : 'nav-link'} onClick={() => onNavigate('scan')}>
          Scan Product
        </button>
        <button className={activePage === 'dashboard' ? 'nav-link active' : 'nav-link'} onClick={() => onNavigate('dashboard')}>
          Dashboard
        </button>
        <button className={activePage === 'about' ? 'nav-link active' : 'nav-link'} onClick={() => onNavigate('about')}>
          About
        </button>
      </nav>
    </header>
  );
}
