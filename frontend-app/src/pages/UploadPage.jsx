import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, ArrowRight, Check, Play, ShieldCheck, Sparkles } from 'lucide-react';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import Button from '../components/Button';
import ImageUploader from '../components/ImageUploader';
import { useSimulation } from '../hooks/useSimulation';

/**
 * Dedicated page for uploading, validating, and previewing the starting environment image.
 */
export default function UploadPage() {
  const navigate = useNavigate();
  const { uploadedEnv, setEnvironment, clearEnvironment, storageWarning } = useSimulation();
  const [validationMessage, setValidationMessage] = useState('');

  const handleSelectEnvironment = (envData) => {
    setValidationMessage('');
    setEnvironment(envData);
  };

  const handleRemoveEnvironment = () => {
    setValidationMessage('');
    clearEnvironment();
  };

  const handleInitializeSimulation = () => {
    if (!uploadedEnv) {
      setValidationMessage(
        'Please upload an environment image (PNG, JPG, JPEG, or WEBP) before initializing the simulation.'
      );
      return;
    }
    navigate('/dashboard');
  };

  return (
    <div className="wf-page-enter">
      <Navbar />

      <main className="wf-upload-page">
        <div className="wf-container">
          <div className="wf-upload-header">
            <span className="wf-badge wf-badge--lavender">STEP 01 • ENVIRONMENT SETUP</span>
            <h1 className="wf-upload-header__title">Initialize Your World</h1>
            <p className="wf-upload-header__desc">
              Upload an environment image and prepare your world for simulation.
            </p>
          </div>

          <div className="wf-upload-layout">
            <div>
              <ImageUploader
                environment={uploadedEnv}
                onSelectEnvironment={handleSelectEnvironment}
                onRemoveEnvironment={handleRemoveEnvironment}
              />

              {validationMessage && (
                <div className="wf-alert wf-alert--warning" role="alert">
                  <AlertTriangle size={18} aria-hidden="true" />
                  <span>{validationMessage}</span>
                </div>
              )}

              {storageWarning && (
                <div className="wf-alert wf-alert--info" role="status">
                  <ShieldCheck size={18} aria-hidden="true" />
                  <span>
                    Image loaded in active session memory. It exceeds browser storage quota for
                    full-reload persistence, so it will remain active while navigating between pages.
                  </span>
                </div>
              )}

              <div className="wf-upload-cta">
                <Button
                  variant="secondary"
                  onClick={() => navigate('/dashboard')}
                  title="Preview the dashboard using the built-in sample environment"
                >
                  Open Demo Without Upload
                </Button>

                <Button variant="primary" size="lg" onClick={handleInitializeSimulation}>
                  <Play size={16} aria-hidden="true" />
                  Initialize Simulation
                  <ArrowRight size={16} aria-hidden="true" />
                </Button>
              </div>
            </div>

            <aside className="wf-upload-guide" aria-label="Environment guidelines">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
                <Sparkles size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
                <h2 className="wf-upload-guide__title">Environment Guidelines</h2>
              </div>

              <ul className="wf-upload-guide__list">
                <li className="wf-upload-guide__item">
                  <span className="wf-upload-guide__icon" aria-hidden="true">
                    <Check size={13} />
                  </span>
                  <span>Use clear environment images.</span>
                </li>
                <li className="wf-upload-guide__item">
                  <span className="wf-upload-guide__icon" aria-hidden="true">
                    <Check size={13} />
                  </span>
                  <span>Prefer images with visible objects and depth.</span>
                </li>
                <li className="wf-upload-guide__item">
                  <span className="wf-upload-guide__icon" aria-hidden="true">
                    <Check size={13} />
                  </span>
                  <span>Landscape images are recommended.</span>
                </li>
                <li className="wf-upload-guide__item">
                  <span className="wf-upload-guide__icon" aria-hidden="true">
                    <Check size={13} />
                  </span>
                  <span>Uploaded images remain in local browser storage.</span>
                </li>
              </ul>
            </aside>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
