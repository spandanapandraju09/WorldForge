import { Pause, Play, RotateCcw } from 'lucide-react';
import Button from './Button';
import { formatSimTime } from '../utils/storage';

/**
 * Play / Pause / Reset simulation toolbar with live frame and time readouts.
 */
export default function SimulationControls({
  status,
  frameCount,
  simTimeSeconds,
  onPlay,
  onPause,
  onReset,
}) {
  const isRunning = status === 'Running';

  return (
    <div className="wf-sim-controls">
      <div className="wf-sim-controls__buttons">
        {!isRunning ? (
          <Button variant="primary" size="sm" onClick={onPlay}>
            <Play size={15} aria-hidden="true" />
            {status === 'Paused' ? 'Resume Simulation' : 'Play Simulation'}
          </Button>
        ) : (
          <Button variant="secondary" size="sm" onClick={onPause}>
            <Pause size={15} aria-hidden="true" />
            Pause Simulation
          </Button>
        )}

        <Button variant="secondary" size="sm" onClick={onReset}>
          <RotateCcw size={15} aria-hidden="true" />
          Reset
        </Button>
      </div>

      <div className="wf-sim-controls__telemetry">
        <span>
          Frame: <strong>#{frameCount}</strong>
        </span>
        <span>
          Elapsed: <strong>{formatSimTime(simTimeSeconds)}</strong>
        </span>
        <span>
          State: <strong>{status}</strong>
        </span>
      </div>
    </div>
  );
}
