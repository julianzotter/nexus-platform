// UI command layer (ported from prototypes/adaptive-control-panel, UI-04).
// Whitelisted commands change only local presentation (view, density, order filter).
// Never data, gates or approvals. Flow: preview -> apply -> undo. Persisted in localStorage.
(function (root) {
  'use strict';
  const VIEWS = ['overview', 'orders', 'p205', 'l1', 'ebi', 'system', 'jobs', 'roles', 'governance', 'reports', 'registry', 'live'];
  const ALLOWED = { view: VIEWS, density: ['normal', 'compact'], orderState: ['ALL', 'RED', 'YELLOW', 'GREEN'] };
  const DEFAULTS = Object.freeze({ view: 'overview', density: 'normal', orderState: 'ALL' });
  const COMMANDS = {
    'zeige übersicht': { view: 'overview' }, 'zeige work orders': { view: 'orders' },
    'zeige nur blocker': { view: 'orders', orderState: 'RED' }, 'zeige wartende': { view: 'orders', orderState: 'YELLOW' },
    'zeige erledigte': { view: 'orders', orderState: 'GREEN' }, 'zeige alles': { orderState: 'ALL' },
    'zeige p205': { view: 'p205' }, 'zeige system': { view: 'system' }, 'zeige rollen': { view: 'roles' },
    'zeige registry': { view: 'registry' }, 'zeige reports': { view: 'reports' }, 'zeige live': { view: 'live' },
    'kompakt': { density: 'compact' }, 'normal': { density: 'normal' }
  };

  function patch(current, change) {
    if (!change || typeof change !== 'object' || Array.isArray(change)) throw Error('INVALID_PATCH');
    const keys = Object.keys(change);
    if (Object.getPrototypeOf(change) !== Object.prototype || keys.length === 0) throw Error('INVALID_PATCH');
    for (const key of keys) {
      if (!Object.hasOwn(ALLOWED, key) || !ALLOWED[key].includes(change[key])) throw Error('INVALID_PATCH');
    }
    return Object.freeze({ ...current, ...change });
  }

  function command(text) {
    const key = String(text || '').trim().toLowerCase().replace(/\s+/g, ' ');
    if (!Object.hasOwn(COMMANDS, key)) throw Error('UNKNOWN_COMMAND');
    return COMMANDS[key];
  }

  function restore(raw) {
    try { return patch(DEFAULTS, JSON.parse(raw || '{}')); } catch { return DEFAULTS; }
  }

  const api = { DEFAULTS, COMMANDS, patch, command, restore };
  root.nexusUi = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
