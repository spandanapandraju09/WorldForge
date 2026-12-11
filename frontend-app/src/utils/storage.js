/**
 * Local storage and session persistence utilities for WorldForge Week 1 frontend.
 * Handles uploaded environment image metadata, simulation settings, and safe quota fallback.
 */

const STORAGE_KEYS = {
  ENVIRONMENT: 'worldforge_environment_v1',
  SETTINGS: 'worldforge_settings_v1',
};

export const DEFAULT_SETTINGS = {
  showHudOverlay: true,
  enableMotionPreview: true,
  tickRateMs: 400,
  projectName: 'world-sim-01',
};

/**
 * Format file size in bytes into a human-readable string (KB / MB).
 * @param {number} bytes
 * @returns {string}
 */
export function formatFileSize(bytes) {
  if (!Number.isFinite(bytes) || bytes <= 0) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

/**
 * Format a timestamp into HH:MM:SS for the simulation activity log.
 * @param {Date} [date]
 * @returns {string}
 */
export function formatTimestamp(date = new Date()) {
  const pad = (n) => String(n).padStart(2, '0');
  return `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`;
}

/**
 * Format elapsed simulation seconds into MM:SS.s display.
 * @param {number} totalSeconds
 * @returns {string}
 */
export function formatSimTime(totalSeconds) {
  const safe = Math.max(0, totalSeconds);
  const mins = Math.floor(safe / 60);
  const secs = (safe % 60).toFixed(1).padStart(4, '0');
  return `${String(mins).padStart(2, '0')}:${secs}`;
}

/**
 * Persist the uploaded environment object to sessionStorage and localStorage (best effort).
 * @param {object|null} envData
 * @returns {boolean} True if persisted to browser storage, false if skipped due to quota
 */
export function saveEnvironment(envData) {
  try {
    if (!envData) {
      sessionStorage.removeItem(STORAGE_KEYS.ENVIRONMENT);
      localStorage.removeItem(STORAGE_KEYS.ENVIRONMENT);
      return true;
    }
    const serialized = JSON.stringify(envData);
    sessionStorage.setItem(STORAGE_KEYS.ENVIRONMENT, serialized);
    try {
      localStorage.setItem(STORAGE_KEYS.ENVIRONMENT, serialized);
    } catch {
      // localStorage may have stricter quota; sessionStorage succeeded
    }
    return true;
  } catch {
    return false;
  }
}

/**
 * Load persisted environment data from sessionStorage or localStorage.
 * @returns {object|null}
 */
export function loadEnvironment() {
  try {
    const raw =
      sessionStorage.getItem(STORAGE_KEYS.ENVIRONMENT) ||
      localStorage.getItem(STORAGE_KEYS.ENVIRONMENT);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed.dataUrl === 'string') {
      return parsed;
    }
    return null;
  } catch {
    return null;
  }
}

/**
 * Persist dashboard preferences to localStorage.
 * @param {object} settings
 */
export function saveSettings(settings) {
  try {
    localStorage.setItem(STORAGE_KEYS.SETTINGS, JSON.stringify(settings));
  } catch {
    // Ignore storage errors in restricted browsing modes
  }
}

/**
 * Load dashboard preferences from localStorage.
 * @returns {object}
 */
export function loadSettings() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.SETTINGS);
    if (!raw) return DEFAULT_SETTINGS;
    return { ...DEFAULT_SETTINGS, ...JSON.parse(raw) };
  } catch {
    return DEFAULT_SETTINGS;
  }
}
