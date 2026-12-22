import { Gauge, Pause, Play, RotateCcw } from 'lucide-react';
import Button from './Button';
import { useSimulation } from '../hooks/useSimulation';
import { formatSimTime } from '../utils/storage';

const SPEED_PRESETS = [
  { label: '0.5×', ms: 800 },
  { label: '1×', ms: 400 },
  { label: '2×', ms: 200 },
];

/**
 * Simulation Controls deck synchronized directly with SimulationContext via useSimulation().
 * Provides Play/Resume, Pause, Reset, status indicator, and local frame/action counters.
 */
export default function SimulationControls() {
  const {
    status,
    canReset,
    frameCount,
    actionCount,
    simTimeSeconds,
    settings,
    updateSettings,
    startSimulation,
    pauseSimulation,
    resetSimulation,
  } = useSimulation();

  const isRunning = status === 'Running';
  const isPaused = status === 'Paused';
  const tickRateMs = settings.tickRateMs || 400;

  const statusBadgeClass = isRunning
    ? 'wf-badge wf-badge--running'
    : isPaused
      ? 'wf-badge wf-badge--paused'
      : 'wf-badge wf-badge--lavender';

  return (
    <div className="wf-ctrl-deck" role="region" aria-label="Simulation Controls">
      <div className="wf-sim-controls">
        <div className="wf-sim-controls__buttons">
          <span
            className={`${statusBadgeClass} wf-ctrl-status`}
            aria-live="polite"
            title={`Simulation status: ${status}`}
          >
            <span className={`wf-dot ${isRunning ? 'wf-dot--pulse' : ''}`} aria-hidden="true" />
            {status}
          </span>

          <Button
            variant={!isRunning ? 'primary' : 'secondary'}
            size="sm"
            className="wf-ctrl-btn wf-ctrl-btn--play"
            onClick={startSimulation}
            disabled={isRunning}
            aria-label={isPaused ? 'Resume Simulation' : 'Play Simulation'}
          >
            <Play size={15} aria-hidden="true" />
            {isPaused ? 'Resume' : 'Play'}
          </Button>

          <Button
            variant={isRunning ? 'primary' : 'secondary'}
            size="sm"
            className={`wf-ctrl-btn wf-ctrl-btn--pause ${isRunning ? 'is-running-action' : ''}`}
            onClick={pauseSimulation}
            disabled={!isRunning}
            aria-label="Pause Simulation"
          >
            <Pause size={15} aria-hidden="true" />
            Pause
          </Button>

          <Button
            variant="secondary"
            size="sm"
            className="wf-ctrl-btn wf-ctrl-btn--reset"
            onClick={resetSimulation}
            disabled={!canReset}
            aria-label="Reset Simulation to Idle"
          >
            <RotateCcw size={15} aria-hidden="true" />
            Reset
          </Button>
        </div>

        <div className="wf-sim-controls__right">
          <div className="wf-speed-group" role="group" aria-label="Demo step interval">
            <Gauge size={13} style={{ color: 'var(--text-secondary)' }} aria-hidden="true" />
            {SPEED_PRESETS.map((preset) => (
              <button
                key={preset.ms}
                type="button"
                className={`wf-speed-btn ${tickRateMs === preset.ms ? 'is-active' : ''}`}
                onClick={() => updateSettings({ tickRateMs: preset.ms })}
                aria-pressed={tickRateMs === preset.ms}
                title={`Demo tick every ${preset.ms} ms`}
              >
                {preset.label}
              </button>
            ))}
          </div>

          <div className="wf-sim-controls__telemetry">
            <span className="wf-telemetry-pill">
              Frames <strong>#{frameCount}</strong>
            </span>
            <span className="wf-telemetry-pill">
              Actions <strong>{actionCount}</strong>
            </span>
            <span className="wf-telemetry-pill">
              Elapsed <strong>{formatSimTime(simTimeSeconds)}</strong>
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
