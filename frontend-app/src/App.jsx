import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { SimulationProvider } from './context/SimulationContext';
import LandingPage from './pages/LandingPage';
import UploadPage from './pages/UploadPage';
import DashboardPage from './pages/DashboardPage';
import ComparisonPage from './pages/ComparisonPage';

/**
 * Root application router and shared simulation state provider.
 */
export default function App() {
  return (
    <SimulationProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/simulator" element={<Navigate to="/dashboard" replace />} />
          <Route path="/comparison" element={<ComparisonPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </SimulationProvider>
  );
}
