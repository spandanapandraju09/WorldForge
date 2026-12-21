import { Gauge, Pause, Play, RotateCcw } from 'lucide-react';
import Button from './Button';
import { formatSimTime } from '../utils/storage';

const SPEED_PRESETS = [
  { label: '0.5×', ms: 800 },
  { label: '1×', ms: 400 },
  { label: '2×', ms: 200 },
];

/**
 * Play / Pause / Reset simulation toolbar with speed presets and live telemetry pills.
 */
export default function SimulationControls({
  status,
  frameCount,
  simTimeSeconds,
  tickRateMs = 400,
  onChangeTickRate,
  onPlay,
  onPause,
  onReset,
}) {
  const isRunning = status === 'Running';
  const fpsValue = (1000 / tickRateMs).toFixed(1);

  return (
    <div className="wf-sim-controls">
      <div className="wf-sim-controls__buttons">
        <Button
          variant={!isRunning ? 'primary' : 'secondary'}
          size="sm"
          onClick={onPlay}
          disabled={isRunning}
          aria-label={status === 'Paused' ? 'Resume Simulation' : 'Play Simulation'}
        >
          <Play size={15} aria-hidden="true" />
          {status === 'Paused' ? 'Resume' : 'Play'}
        </Button>

        <Button
          variant={isRunning ? 'primary' : 'secondary'}
          size="sm"
          onClick={onPause}
          disabled={!isRunning}
          aria-label="Pause Simulation"
        >
          <Pause size={15} aria-hidden="true" />
          Pause
        </Button>

        <Button
          variant="secondary"
          size="sm"
          onClick={onReset}
          aria-label="Reset Simulation"
        >
          <RotateCcw size={15} aria-hidden="true" />
          Reset
        </Button>

        {onChangeTickRate && (
          <div className="wf-speed-group" role="group" aria-label="Demo playback speed">
            <Gauge size={13} style={{ color: 'var(--text-secondary)' }} aria-hidden="true" />
            {SPEED_PRESETS.map((preset) => (
              <button
                key={preset.ms}
                type="button"
                className={`wf-speed-btn ${tickRateMs === preset.ms ? 'is-active' : ''}`}
                onClick={() => onChangeTickRate(preset.ms)}
                aria-pressed={tickRateMs === preset.ms}
              >
                {preset.label}
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="wf-sim-controls__telemetry">
        <span className="wf-telemetry-pill">
          Frame <strong>#{frameCount}</strong>
        </span>
        <span className="wf-telemetry-pill">
          Time <strong>{formatSimTime(simTimeSeconds)}</strong>
        </span>
        <span className="wf-telemetry-pill">
          Rate <strong>{isRunning ? `${fpsValue} FPS` : '0.0 FPS'}</strong>
        </span>
      </div>
    </div>
  );
}
