import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Activity,
  Columns2,
  Cpu,
  Film,
  Gamepad2,
  Gauge,
  ImagePlus,
  Menu,
  RefreshCw,
  Sliders,
  Trash2,
} from 'lucide-react';
import Sidebar from '../components/Sidebar';
import MetricCard from '../components/MetricCard';
import EnvironmentPreview from '../components/EnvironmentPreview';
import SimulationControls from '../components/SimulationControls';
import KeyboardControls from '../components/KeyboardControls';
import ActivityLog from '../components/ActivityLog';
import Button from '../components/Button';
import ImageUploader from '../components/ImageUploader';
import { useSimulation } from '../hooks/useSimulation';
import { CONTROL_ACTIONS, useKeyboardControls } from '../hooks/useKeyboardControls';
import { formatFileSize, formatSimTime } from '../utils/storage';

/**
 * WorldForge Simulation Dashboard — Bright pastel AI simulation workspace with spacious preview,
 * four telemetry cards, tactile keyboard/mouse controls, timeline log, and workspace tabs.
 */
export default function DashboardPage() {
  const navigate = useNavigate();
  const [activeSection, setActiveSection] = useState('overview');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [isPreviewExpanded, setIsPreviewExpanded] = useState(false);

  const {
    uploadedEnv,
    currentEnvironment,
    hasUploadedEnv,
    setEnvironment,
    clearEnvironment,
    settings,
    updateSettings,
    status,
    frameCount,
    actionCount,
    simTimeSeconds,
    activeAction,
    lastAction,
    pressedKey,
    pressedKeys,
    actionOffset,
    activityLog,
    startSimulation,
    pauseSimulation,
    resetSimulation,
    triggerActionStart,
    triggerActionEnd,
  } = useSimulation();

  useKeyboardControls({
    enabled: true,
    onKeyPress: triggerActionStart,
    onKeyRelease: triggerActionEnd,
  });

  const statusBadgeClass =
    status === 'Running'
      ? 'wf-badge wf-badge--running'
      : status === 'Paused'
        ? 'wf-badge wf-badge--paused'
        : 'wf-badge wf-badge--lavender';

  const statusIndicator =
    status === 'Running' ? 'running' : status === 'Paused' ? 'paused' : 'ready';

  const tickRateMs = settings.tickRateMs || 400;
  const simulationFps = status === 'Running' ? (1000 / tickRateMs).toFixed(1) : '0.0';
  const targetFps = (1000 / tickRateMs).toFixed(1);

  const renderMainContent = () => {
    if (activeSection === 'environment') {
      return (
        <div className="wf-card wf-subpanel wf-page-enter">
          <div className="wf-panel-head">
            <div className="wf-panel-title-wrap">
              <ImagePlus size={19} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
              <h1 className="wf-panel-title">Environment Configuration</h1>
            </div>
            <Button variant="secondary" size="sm" onClick={() => navigate('/upload')}>
              Open Full Upload Page
            </Button>
          </div>

          <p style={{ color: 'var(--text-secondary)', fontSize: '0.93rem' }}>
            Inspect or replace your starting environment frame directly from the workspace.
          </p>

          <ImageUploader
            environment={uploadedEnv}
            onSelectEnvironment={setEnvironment}
            onRemoveEnvironment={clearEnvironment}
          />

          <div className="wf-setting-row">
            <div>
              <div className="wf-setting-row__title">Active World Source</div>
              <div className="wf-setting-row__desc">
                {currentEnvironment.fileName} •{' '}
                {currentEnvironment.isDefault
                  ? 'Built-in sample pastel world'
                  : `${formatFileSize(currentEnvironment.fileSize)} (${currentEnvironment.width} × ${currentEnvironment.height}px)`}
              </div>
            </div>
            {hasUploadedEnv && (
              <Button variant="ghost" size="sm" onClick={clearEnvironment}>
                <RefreshCw size={14} aria-hidden="true" />
                Revert to Sample World
              </Button>
            )}
          </div>
        </div>
      );
    }

    if (activeSection === 'controls') {
      return (
        <div className="wf-workspace-grid wf-page-enter">
          <KeyboardControls
            pressedKey={pressedKey}
            pressedKeys={pressedKeys}
            activeAction={activeAction}
            lastAction={lastAction}
            simulationStatus={status}
            onActionStart={triggerActionStart}
            onActionEnd={triggerActionEnd}
          />

          <section className="wf-card wf-subpanel" aria-label="Control Keybindings Reference">
            <div className="wf-panel-head">
              <div className="wf-panel-title-wrap">
                <Gamepad2 size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
                <h2 className="wf-panel-title">Action Bindings</h2>
              </div>
            </div>
            <p style={{ fontSize: '0.89rem', color: 'var(--text-secondary)' }}>
              Keyboard shortcuts automatically suspend while typing inside text fields. Press or
              click any action key to test real-time state updates.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
              {CONTROL_ACTIONS.map((item) => (
                <div key={item.key} className="wf-setting-row" style={{ padding: '0.72rem 1rem' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--accent-purple)' }}>
                    {item.key}
                  </span>
                  <span style={{ fontSize: '0.89rem', color: 'var(--text-primary)' }}>{item.label}</span>
                </div>
              ))}
            </div>
          </section>
        </div>
      );
    }

    if (activeSection === 'settings') {
      return (
        <section className="wf-card wf-subpanel wf-page-enter" aria-label="Workspace Settings">
          <div className="wf-panel-head">
            <div className="wf-panel-title-wrap">
              <Sliders size={19} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
              <h1 className="wf-panel-title">Simulation Workspace Settings</h1>
            </div>
          </div>

          <div className="wf-setting-row">
            <div>
              <label htmlFor="wf-project-name" className="wf-setting-row__title">
                Current Project Name
              </label>
              <div className="wf-setting-row__desc">
                Displayed in the dashboard header for this simulation session.
              </div>
            </div>
            <input
              id="wf-project-name"
              type="text"
              className="wf-input"
              maxLength={32}
              value={settings.projectName}
              onChange={(e) => updateSettings({ projectName: e.target.value })}
            />
          </div>

          <div className="wf-setting-row">
            <div>
              <div className="wf-setting-row__title">Canvas HUD Reticle Overlay</div>
              <div className="wf-setting-row__desc">
                Display spatial framing guides and action vector indicators over the viewport.
              </div>
            </div>
            <Button
              variant={settings.showHudOverlay ? 'primary' : 'secondary'}
              size="sm"
              onClick={() => updateSettings({ showHudOverlay: !settings.showHudOverlay })}
            >
              {settings.showHudOverlay ? 'Enabled' : 'Disabled'}
            </Button>
          </div>

          <div className="wf-setting-row">
            <div>
              <div className="wf-setting-row__title">Motion Preview Feedback</div>
              <div className="wf-setting-row__desc">
                Apply subtle camera pan/zoom response when pressing WASD controls.
              </div>
            </div>
            <Button
              variant={settings.enableMotionPreview ? 'primary' : 'secondary'}
              size="sm"
              onClick={() => updateSettings({ enableMotionPreview: !settings.enableMotionPreview })}
            >
              {settings.enableMotionPreview ? 'Enabled' : 'Disabled'}
            </Button>
          </div>

          <div className="wf-setting-row">
            <div>
              <label htmlFor="wf-tick-rate" className="wf-setting-row__title">
                Dummy Frame Interval
              </label>
              <div className="wf-setting-row__desc">
                Controls how fast the frontend frame counter increments while running.
              </div>
            </div>
            <select
              id="wf-tick-rate"
              className="wf-input"
              value={tickRateMs}
              onChange={(e) => updateSettings({ tickRateMs: Number(e.target.value) })}
            >
              <option value={200}>Fast (200 ms • 5.0 FPS)</option>
              <option value={400}>Balanced (400 ms • 2.5 FPS)</option>
              <option value={800}>Slow (800 ms • 1.3 FPS)</option>
            </select>
          </div>

          <div className="wf-setting-row">
            <div>
              <div className="wf-setting-row__title">Reset Environment &amp; State</div>
              <div className="wf-setting-row__desc">
                Clear the uploaded image from browser storage and restore the default demo world.
              </div>
            </div>
            <Button
              variant="danger"
              size="sm"
              onClick={() => {
                clearEnvironment();
                resetSimulation();
              }}
            >
              <Trash2 size={14} aria-hidden="true" />
              Clear Saved World
            </Button>
          </div>
        </section>
      );
    }

    const isSimulationFocus = activeSection === 'simulation';

    return (
      <div className="wf-page-enter" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {!isSimulationFocus && (
          <section className="wf-metrics-grid" aria-label="Simulation telemetry metrics">
            <MetricCard
              label="Total Frames"
              value={`#${String(frameCount).padStart(4, '0')}`}
              subtitle={`Elapsed time: ${formatSimTime(simTimeSeconds)}`}
              icon={Film}
              pastel="lavender"
            />
            <MetricCard
              label="Actions Performed"
              value={actionCount}
              subtitle={`Active: ${activeAction} • Last: ${lastAction}`}
              icon={Gamepad2}
              pastel="pink"
            />
            <MetricCard
              label="Simulation FPS"
              value={`${simulationFps} FPS`}
              subtitle={
                status === 'Running'
                  ? `Demo ticker (${tickRateMs} ms)`
                  : `Configured rate: ${targetFps} FPS`
              }
              icon={Gauge}
              pastel="blue"
            />
            <MetricCard
              label="Simulation Status"
              value={status}
              subtitle={`${hasUploadedEnv ? 'Custom' : 'Sample'}: ${currentEnvironment.fileName}`}
              icon={Activity}
              pastel="mint"
              statusIndicator={statusIndicator}
            />
          </section>
        )}

        <div className={`wf-workspace-grid ${isPreviewExpanded ? 'is-expanded' : ''}`}>
          <div className="wf-workspace-col">
            <EnvironmentPreview
              environment={currentEnvironment}
              hasUploadedEnv={hasUploadedEnv}
              status={status}
              frameCount={frameCount}
              simTimeSeconds={simTimeSeconds}
              activeAction={activeAction}
              actionOffset={actionOffset}
              showHudOverlay={settings.showHudOverlay}
              enableMotionPreview={settings.enableMotionPreview}
              isExpanded={isPreviewExpanded}
              onToggleExpand={() => setIsPreviewExpanded((prev) => !prev)}
            >
              <SimulationControls
                status={status}
                frameCount={frameCount}
                simTimeSeconds={simTimeSeconds}
                tickRateMs={tickRateMs}
                onChangeTickRate={(ms) => updateSettings({ tickRateMs: ms })}
                onPlay={startSimulation}
                onPause={pauseSimulation}
                onReset={resetSimulation}
              />
            </EnvironmentPreview>

            {isSimulationFocus && <ActivityLog entries={activityLog} />}
          </div>

          <div className={`wf-workspace-col ${isPreviewExpanded ? 'wf-workspace-col--row' : ''}`}>
            <KeyboardControls
              pressedKey={pressedKey}
              pressedKeys={pressedKeys}
              activeAction={activeAction}
              lastAction={lastAction}
              simulationStatus={status}
              onActionStart={triggerActionStart}
              onActionEnd={triggerActionEnd}
            />

            {!isSimulationFocus && <ActivityLog entries={activityLog} />}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="wf-shell">
      <Sidebar
        activeSection={activeSection}
        onSelectSection={setActiveSection}
        onNavigateRoute={(route) => navigate(route)}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <div className="wf-dash-main">
        <header className="wf-dash-header">
          <div className="wf-dash-header__left">
            <button
              type="button"
              className="wf-dash-mobile-btn"
              aria-label="Open navigation sidebar"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={18} />
            </button>

            <div className="wf-dash-project">
              <span className="wf-dash-project__label">Project</span>
              <span className="wf-dash-project__name">{settings.projectName || 'world-sim-01'}</span>
            </div>

            <span className={statusBadgeClass}>
              <span className={`wf-dot ${status === 'Running' ? 'wf-dot--pulse' : ''}`} />
              {status}
            </span>
          </div>

          <div className="wf-dash-header__right">
            <Button variant="secondary" size="sm" onClick={() => navigate('/upload')}>
              <ImagePlus size={14} aria-hidden="true" />
              New World
            </Button>
            <Button variant="secondary" size="sm" onClick={() => navigate('/comparison')}>
              <Columns2 size={14} aria-hidden="true" />
              Compare
            </Button>

            <div className="wf-user-pill" title="User profile placeholder">
              <span className="wf-user-pill__avatar" aria-hidden="true">
                <Cpu size={13} />
              </span>
              <span className="wf-user-pill__name">Researcher</span>
            </div>
          </div>
        </header>

        <main className="wf-dash-content">{renderMainContent()}</main>
      </div>
    </div>
  );
}
