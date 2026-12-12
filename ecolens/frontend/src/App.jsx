import { useState } from 'react';
import Navigation from './components/Navigation';
import HomePage from './pages/HomePage';
import AboutPage from './pages/AboutPage';
import ScanProductPage from './pages/ScanProductPage';
import DashboardPage from './pages/DashboardPage';
import { ProductProvider } from './contexts/ProductContext';

export default function App() {
  const [activePage, setActivePage] = useState('home');

  return (
    <ProductProvider>
      <div className="app-shell">
        <Navigation activePage={activePage} onNavigate={setActivePage} />

        <main className="page">
          {activePage === 'home' && <HomePage onGoToScan={() => setActivePage('scan')} />}
          {activePage === 'scan' && <ScanProductPage onNavigate={setActivePage} />}
          {activePage === 'dashboard' && <DashboardPage onNavigate={setActivePage} />}
          {activePage === 'about' && <AboutPage />}
        </main>
      </div>
    </ProductProvider>
  );
}
