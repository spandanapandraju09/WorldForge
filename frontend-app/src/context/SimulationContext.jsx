import { useCallback, useEffect, useRef, useState } from 'react';
import defaultWorldSvg from '../assets/default-world.svg';
import { CONTROL_ACTIONS } from '../hooks/useKeyboardControls';
import { SimulationContext } from '../hooks/useSimulation';
import {
  DEFAULT_SETTINGS,
  formatTimestamp,
  loadEnvironment,
  loadSettings,
  saveEnvironment,
  saveSettings,
} from '../utils/storage';

const DEFAULT_ENVIRONMENT = {
  dataUrl: defaultWorldSvg,
  fileName: 'sample-atrium-world.svg',
  fileSize: 0,
  fileType: 'image/svg+xml',
  width: 1280,
  height: 720,
  isDefault: true,
  initializedAt: null,
};

function createLogEntry(message, type = 'info') {
  return {
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
    timestamp: formatTimestamp(new Date()),
    message,
    type,
  };
}

export function SimulationProvider({ children }) {
  const [uploadedEnv, setUploadedEnv] = useState(() => loadEnvironment());
  const [settings, setSettings] = useState(() => loadSettings() || DEFAULT_SETTINGS);

  const [status, setStatus] = useState('Idle'); // 'Idle' | 'Running' | 'Paused'
  const [frameCount, setFrameCount] = useState(0);
  const [actionCount, setActionCount] = useState(0);
  const [simTimeSeconds, setSimTimeSeconds] = useState(0);
  const [lastAction, setLastAction] = useState('None');
  const [pressedKeys, setPressedKeys] = useState([]);
  const [actionOffset, setActionOffset] = useState({ x: 0, y: 0, zoom: 1, pulse: false });
  const [storageWarning, setStorageWarning] = useState(false);

  const pressedKey = pressedKeys[pressedKeys.length - 1] || null;
  const activeAction =
    (pressedKey && CONTROL_ACTIONS.find((a) => a.key === pressedKey)?.label) || 'Idle';

  const [activityLog, setActivityLog] = useState(() => [
    createLogEntry(
      loadEnvironment()
        ? 'Environment loaded from session storage.'
        : 'Default sample environment loaded.',
      'system'
    ),
  ]);

  const pulseTimeoutRef = useRef(null);

  const appendLog = useCallback((message, type = 'info') => {
    setActivityLog((prev) => [createLogEntry(message, type), ...prev].slice(0, 60));
  }, []);

  const currentEnvironment = uploadedEnv || DEFAULT_ENVIRONMENT;

  const setEnvironment = useCallback(
    (envData) => {
      setUploadedEnv(envData);
      const saved = saveEnvironment(envData);
      setStorageWarning(Boolean(envData && !saved));
      setFrameCount(0);
      setActionCount(0);
      setSimTimeSeconds(0);
      setStatus('Idle');
      setLastAction('None');
      setPressedKeys([]);
      setActionOffset({ x: 0, y: 0, zoom: 1, pulse: false });
      appendLog(
        envData ? `Environment initialized: ${envData.fileName}.` : 'Restored default sample environment.',
        'system'
      );
    },
    [appendLog]
  );

  const clearEnvironment = useCallback(() => {
    setEnvironment(null);
  }, [setEnvironment]);

  const updateSettings = useCallback((partial) => {
    setSettings((prev) => {
      const next = { ...prev, ...partial };
      saveSettings(next);
      return next;
    });
  }, []);

  // Periodic dummy simulation ticker when status === 'Running'
  useEffect(() => {
    if (status !== 'Running') return undefined;

    const tickMs = settings.tickRateMs || 400;
    const interval = setInterval(() => {
      setFrameCount((prev) => prev + 1);
      setSimTimeSeconds((prev) => +(prev + tickMs / 1000).toFixed(2));
    }, tickMs);

    return () => clearInterval(interval);
  }, [status, settings.tickRateMs]);

  const startSimulation = useCallback(() => {
    setStatus((prev) => {
      if (prev === 'Running') return prev;
      appendLog(prev === 'Paused' ? 'Simulation resumed.' : 'Simulation started.', 'status');
      return 'Running';
    });
  }, [appendLog]);

  const pauseSimulation = useCallback(() => {
    setStatus((prev) => {
      if (prev !== 'Running') return prev;
      appendLog('Simulation paused.', 'status');
      return 'Paused';
    });
  }, [appendLog]);

  const toggleSimulation = useCallback(() => {
    setStatus((prev) => {
      if (prev === 'Running') {
        appendLog('Simulation paused.', 'status');
        return 'Paused';
      }
      appendLog(prev === 'Paused' ? 'Simulation resumed.' : 'Simulation started.', 'status');
      return 'Running';
    });
  }, [appendLog]);

  const resetSimulation = useCallback(() => {
    setStatus('Idle');
    setFrameCount(0);
    setActionCount(0);
    setSimTimeSeconds(0);
    setLastAction('None');
    setPressedKeys([]);
    setActionOffset({ x: 0, y: 0, zoom: 1, pulse: false });
    appendLog('Simulation reset to Idle state.', 'system');
  }, [appendLog]);

  const canReset =
    status !== 'Idle' ||
    frameCount > 0 ||
    actionCount > 0 ||
    lastAction !== 'None' ||
    actionOffset.x !== 0 ||
    actionOffset.y !== 0 ||
    actionOffset.zoom !== 1;

  const triggerActionStart = useCallback(
    (actionObj) => {
      if (!actionObj) return;
      setPressedKeys((prev) => (prev.includes(actionObj.key) ? prev : [...prev, actionObj.key]));

      if (actionObj.key === 'Space') {
        setLastAction('Pause / Resume');
        toggleSimulation();
        return;
      }

      setActionCount((prev) => prev + 1);
      setLastAction(actionObj.label);
      appendLog(`Action detected: ${actionObj.label}.`, 'action');

      // Apply subtle bounded spatial transform for frontend preview feedback
      setActionOffset((prev) => {
        const clamp = (val, min, max) => Math.max(min, Math.min(max, val));
        if (actionObj.key === 'W') {
          return { ...prev, zoom: clamp(+(prev.zoom + 0.025).toFixed(3), 0.92, 1.14) };
        }
        if (actionObj.key === 'S') {
          return { ...prev, zoom: clamp(+(prev.zoom - 0.025).toFixed(3), 0.92, 1.14) };
        }
        if (actionObj.key === 'A') {
          return { ...prev, x: clamp(prev.x + 12, -48, 48) };
        }
        if (actionObj.key === 'D') {
          return { ...prev, x: clamp(prev.x - 12, -48, 48) };
        }
        if (actionObj.key === 'E') {
          if (pulseTimeoutRef.current) clearTimeout(pulseTimeoutRef.current);
          pulseTimeoutRef.current = setTimeout(() => {
            setActionOffset((curr) => ({ ...curr, pulse: false }));
          }, 550);
          return { ...prev, pulse: true };
        }
        return prev;
      });
    },
    [appendLog, toggleSimulation]
  );

  const triggerActionEnd = useCallback((actionObj) => {
    setPressedKeys((prev) => (actionObj?.key ? prev.filter((k) => k !== actionObj.key) : []));
  }, []);

  useEffect(() => {
    return () => {
      if (pulseTimeoutRef.current) clearTimeout(pulseTimeoutRef.current);
    };
  }, []);

  const value = {
    uploadedEnv,
    currentEnvironment,
    hasUploadedEnv: Boolean(uploadedEnv),
    storageWarning,
    setEnvironment,
    clearEnvironment,
    settings,
    updateSettings,
    status,
    canReset,
    frameCount,
    actionCount,
    simTimeSeconds,
    activeAction,
    lastAction,
    pressedKey,
    pressedKeys,
    actionOffset,
    activityLog,
    appendLog,
    startSimulation,
    pauseSimulation,
    toggleSimulation,
    resetSimulation,
    triggerActionStart,
    triggerActionEnd,
  };

  return <SimulationContext.Provider value={value}>{children}</SimulationContext.Provider>;
}
