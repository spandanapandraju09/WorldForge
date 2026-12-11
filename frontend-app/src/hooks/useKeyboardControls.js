import { useEffect, useRef } from 'react';

/**
 * Action mapping for WorldForge keyboard & mouse controls.
 */
export const CONTROL_ACTIONS = [
  { key: 'W', code: 'KeyW', label: 'Move Forward', shortLabel: 'Forward', vector: [0, -1] },
  { key: 'A', code: 'KeyA', label: 'Move Left', shortLabel: 'Left', vector: [-1, 0] },
  { key: 'S', code: 'KeyS', label: 'Move Backward', shortLabel: 'Backward', vector: [0, 1] },
  { key: 'D', code: 'KeyD', label: 'Move Right', shortLabel: 'Right', vector: [1, 0] },
  { key: 'E', code: 'KeyE', label: 'Interact / Pick Object', shortLabel: 'Interact', vector: [0, 0] },
  { key: 'Space', code: 'Space', label: 'Pause / Resume', shortLabel: 'Toggle Run', vector: [0, 0] },
];

const KEY_TO_ACTION = {
  w: CONTROL_ACTIONS[0],
  a: CONTROL_ACTIONS[1],
  s: CONTROL_ACTIONS[2],
  d: CONTROL_ACTIONS[3],
  e: CONTROL_ACTIONS[4],
  ' ': CONTROL_ACTIONS[5],
};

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
 * Prevents Space from scrolling the page and ignores input fields.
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

    const handleKeyDown = (event) => {
      if (isEditableTarget(event.target)) return;
      if (event.ctrlKey || event.metaKey || event.altKey) return;

      const normalized = event.key === ' ' || event.code === 'Space' ? ' ' : event.key.toLowerCase();
      const action = KEY_TO_ACTION[normalized];
      if (!action) return;

      if (action.key === 'Space') {
        event.preventDefault();
      }

      // Avoid repeated firing while a key is held down
      if (pressedKeysRef.current.has(action.key)) return;
      pressedKeysRef.current.add(action.key);
      onKeyPressRef.current?.(action);
    };

    const handleKeyUp = (event) => {
      const normalized = event.key === ' ' || event.code === 'Space' ? ' ' : event.key.toLowerCase();
      const action = KEY_TO_ACTION[normalized];
      if (!action) return;

      if (pressedKeysRef.current.has(action.key)) {
        pressedKeysRef.current.delete(action.key);
        onKeyReleaseRef.current?.(action);
      }
    };

    const handleBlur = () => {
      if (pressedKeysRef.current.size === 0) return;
      pressedKeysRef.current.forEach((key) => {
        const lookup = key === 'Space' ? ' ' : key.toLowerCase();
        const action = KEY_TO_ACTION[lookup];
        if (action) onKeyReleaseRef.current?.(action);
      });
      pressedKeysRef.current.clear();
    };

    window.addEventListener('keydown', handleKeyDown);
    window.addEventListener('keyup', handleKeyUp);
    window.addEventListener('blur', handleBlur);

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('keyup', handleKeyUp);
      window.removeEventListener('blur', handleBlur);
    };
  }, [enabled]);
}
