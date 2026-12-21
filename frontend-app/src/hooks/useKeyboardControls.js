import { useEffect, useRef } from 'react';

/**
 * Action mapping for WorldForge keyboard & on-screen pointer controls.
 */
export const CONTROL_ACTIONS = [
  { key: 'W', code: 'KeyW', label: 'Move Forward', shortLabel: 'Forward', vector: [0, -1] },
  { key: 'A', code: 'KeyA', label: 'Move Left', shortLabel: 'Left', vector: [-1, 0] },
  { key: 'S', code: 'KeyS', label: 'Move Backward', shortLabel: 'Backward', vector: [0, 1] },
  { key: 'D', code: 'KeyD', label: 'Move Right', shortLabel: 'Right', vector: [1, 0] },
  { key: 'E', code: 'KeyE', label: 'Interact / Pick Object', shortLabel: 'Interact', vector: [0, 0] },
  { key: 'Space', code: 'Space', label: 'Pause / Resume', shortLabel: 'Toggle Run', vector: [0, 0] },
];

const CODE_TO_ACTION = {
  KeyW: CONTROL_ACTIONS[0],
  KeyA: CONTROL_ACTIONS[1],
  KeyS: CONTROL_ACTIONS[2],
  KeyD: CONTROL_ACTIONS[3],
  KeyE: CONTROL_ACTIONS[4],
  Space: CONTROL_ACTIONS[5],
};

const KEY_TO_ACTION = {
  w: CONTROL_ACTIONS[0],
  a: CONTROL_ACTIONS[1],
  s: CONTROL_ACTIONS[2],
  d: CONTROL_ACTIONS[3],
  e: CONTROL_ACTIONS[4],
  ' ': CONTROL_ACTIONS[5],
};

/**
 * Resolves a KeyboardEvent to a WorldForge action using physical key code first,
 * then falling back to normalized character key.
 * @param {KeyboardEvent} event
 * @returns {object|null}
 */
function resolveAction(event) {
  if (event.code && CODE_TO_ACTION[event.code]) {
    return CODE_TO_ACTION[event.code];
  }
  const normalized = event.key === ' ' ? ' ' : event.key?.toLowerCase();
  return normalized ? KEY_TO_ACTION[normalized] || null : null;
}

/**
 * Determines whether keyboard shortcuts should be suppressed because the user is typing.
 * @param {EventTarget|null} target
 * @returns {boolean}
 */
function isEditableTarget(target) {
  if (!target || !(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return true;
  if (target.isContentEditable) return true;
  return Boolean(target.closest('[contenteditable="true"]'));
}

/**
 * Custom hook to handle keyboard action bindings (W, A, S, D, E, Space).
 * - Prevents Space from scrolling the browser page or triggering focused buttons.
 * - Ignores shortcuts while typing inside inputs, textareas, selects, or contenteditable nodes.
 * - Prevents OS key-repeat events from creating duplicate actions.
 * - Cleans up listeners and any held keys on blur, tab hide, disable, or unmount.
 *
 * @param {object} options
 * @param {boolean} options.enabled - Whether listeners should be active
 * @param {function} options.onKeyPress - Callback invoked with (actionObj) on initial keydown
 * @param {function} options.onKeyRelease - Callback invoked with (actionObj) on keyup
 */
export function useKeyboardControls({ enabled = true, onKeyPress, onKeyRelease }) {
  const pressedKeysRef = useRef(new Set());
  const onKeyPressRef = useRef(onKeyPress);
  const onKeyReleaseRef = useRef(onKeyRelease);

  useEffect(() => {
    onKeyPressRef.current = onKeyPress;
    onKeyReleaseRef.current = onKeyRelease;
  }, [onKeyPress, onKeyRelease]);

  useEffect(() => {
    if (!enabled) return undefined;

    const releaseAll = () => {
      if (pressedKeysRef.current.size === 0) return;
      pressedKeysRef.current.forEach((key) => {
        const action = CONTROL_ACTIONS.find((a) => a.key === key);
        if (action) onKeyReleaseRef.current?.(action);
      });
      pressedKeysRef.current.clear();
    };

    const handleKeyDown = (event) => {
      if (isEditableTarget(event.target)) return;
      if (event.ctrlKey || event.metaKey || event.altKey) return;

      const action = resolveAction(event);
      if (!action) return;

      // Always prevent Space from scrolling the page or clicking a focused button
      if (action.key === 'Space') {
        event.preventDefault();
      }

      // Ignore OS key-repeat events and already-held keys
      if (event.repeat || pressedKeysRef.current.has(action.key)) return;

      pressedKeysRef.current.add(action.key);
      onKeyPressRef.current?.(action);
    };

    const handleKeyUp = (event) => {
      const action = resolveAction(event);
      if (!action) return;

      if (action.key === 'Space' && !isEditableTarget(event.target)) {
        event.preventDefault();
      }

      if (pressedKeysRef.current.has(action.key)) {
        pressedKeysRef.current.delete(action.key);
        onKeyReleaseRef.current?.(action);
      }
    };

    const handleVisibilityChange = () => {
      if (document.hidden) {
        releaseAll();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    window.addEventListener('keyup', handleKeyUp);
    window.addEventListener('blur', releaseAll);
    document.addEventListener('visibilitychange', handleVisibilityChange);

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('keyup', handleKeyUp);
      window.removeEventListener('blur', releaseAll);
      document.removeEventListener('visibilitychange', handleVisibilityChange);
      releaseAll();
    };
  }, [enabled]);
}
