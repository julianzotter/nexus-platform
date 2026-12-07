// T13 regression (#151): a changed static panel revision must not overwrite WORK lists.
// Harness derived from the ID03 reproducer in #151 (Node VM, original timer and loadData path,
// synthetic inputs, no network). Run: node --test apps/control-panel/site/tests/t13-loaddata.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SITE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const FILES = ['freshness.js', 'uicommand.js', 'proof.js', 'datapoint.js', 'app.js'];
const order = id => [id, 'P0', 'fixture', 'test', 'ID03', 'ID02', 'YELLOW', 'ACK'];
const report = id => [id, 'fixture', 'https://example.invalid/report'];
const staticData = { schemaVersion: '4.2.0', asOf: '2026-11-26T12:00:00Z', projects: [], orders: [order('STATIC-1')], reports: [report('STATIC-1')] };

function panel() {
  const nodes = new Map();
  const intervals = [];
  const env = { response: staticData };
  const node = id => {
    if (!nodes.has(id)) nodes.set(id, { innerHTML: '', textContent: '', value: '', disabled: false, dataset: {}, addEventListener() {}, classList: { add() {}, remove() {}, toggle() {} } });
    return nodes.get(id);
  };
  const bytes = value => new TextEncoder().encode(JSON.stringify(value)).buffer;
  const window = { addEventListener() {} };
  const ctx = vm.createContext({
    window, localStorage: { getItem: () => null, setItem() {} },
    document: { querySelector: k => (k === '.proof' || k === '.point-index') ? null : node(k), querySelectorAll: () => [], hidden: false, addEventListener() {}, body: { dataset: {} } },
    location: { hash: '#reports' }, crypto: crypto.webcrypto, TextDecoder, TextEncoder, AbortSignal, URL, Intl, Date,
    setTimeout: () => 0, clearInterval() {}, setInterval: (cb, ms) => { intervals.push([cb, ms]); return intervals.length; },
    fetch: async url => url === 'control-data.json' ? { ok: true, status: 200, arrayBuffer: async () => bytes(env.response) } : { ok: false, status: 401, headers: { get: () => null } },
  });
  for (const file of FILES) vm.runInContext(fs.readFileSync(path.join(SITE, file), 'utf8'), ctx, { filename: file });
  const exec = src => vm.runInContext(src, ctx);
  const tick = async () => { intervals.find(([, ms]) => ms === 10000)[0](); await exec('pendingRead'); };
  const lists = () => JSON.parse(exec('JSON.stringify([state.data.orders[0][0], state.data.reports[0][0]])'));
  return { ctx, env, exec, tick, lists, node };
}
const settle = () => new Promise(resolve => setImmediate(resolve));
const changedStatic = { ...staticData, asOf: '2026-11-27T01:00:00Z', orders: [order('STATIC-2')], reports: [report('STATIC-2')] };

test('T13 ID03 scenario: WORK lists set on state.data survive a changed static revision', async () => {
  const p = panel(); await settle();
  await p.exec('loadData()');
  assert.equal(p.exec('state.data.orders[0][0]'), 'STATIC-1');
  p.ctx.wo = order('WORK-NEW'); p.ctx.rr = report('WORK-NEW');
  p.exec('state.data={...state.data,orders:[wo],reports:[rr]};render()');
  await p.tick();
  assert.deepEqual(p.lists(), ['WORK-NEW', 'WORK-NEW'], 'unchanged static revision keeps WORK');
  p.env.response = changedStatic;
  await p.tick();
  assert.deepEqual(p.lists(), ['WORK-NEW', 'WORK-NEW'], 'T13: WORK lists must survive changed static revision');
  assert.equal(p.exec('state.data.asOf'), '2026-11-27T01:00:00Z', 'non-WORK fields follow the new static revision');
  assert.ok(!p.node('#app').innerHTML.includes('STATIC-2'), 'stale static report must not be rendered');
});

test('T13 API: applyWorkLists overlays only the given list and survives static changes', async () => {
  const p = panel(); await settle();
  await p.exec('loadData()');
  p.ctx.wo = order('WORK-API');
  p.exec('applyWorkLists({orders:[wo]})');
  assert.equal(p.node('#orderCount').textContent, 1);
  p.env.response = { ...changedStatic, orders: [order('STATIC-2'), order('STATIC-3')] };
  await p.tick();
  assert.deepEqual(p.lists(), ['WORK-API', 'STATIC-2'], 'orders from WORK, reports from new static revision');
  assert.equal(p.node('#orderCount').textContent, 1, 'order count reflects displayed (WORK) orders');
});

test('T13 control: without WORK overlay a changed static revision still updates the lists', async () => {
  const p = panel(); await settle();
  await p.exec('loadData()');
  p.env.response = changedStatic;
  await p.tick();
  assert.deepEqual(p.lists(), ['STATIC-2', 'STATIC-2']);
  assert.match(p.node('#app').innerHTML, /STATIC-2/);
});
