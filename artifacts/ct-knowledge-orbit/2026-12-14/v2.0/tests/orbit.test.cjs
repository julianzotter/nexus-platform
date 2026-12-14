"use strict";

/* Logic/lifecycle tests with explicit Canvas/DOM stubs, NOT browser/layout QA. */
const test = require("node:test");
const assert = require("node:assert/strict");
const {NexusOrbit, OrbitMath: math} = require("../src/orbit.js");

class Events {
  constructor() { this.events = new Map(); }
  addEventListener(name, fn) { if (!this.events.has(name)) this.events.set(name, new Set()); this.events.get(name).add(fn); }
  removeEventListener(name, fn) { this.events.get(name)?.delete(fn); }
  emit(name, event = {}) { for (const fn of [...this.events.get(name) || []]) fn(event); }
}

function fixture(reduced = false, dimensions = {width: 800, height: 600}) {
  const callbacks = {select: [], hover: [], stats: []};
  const frames = new Map(), drawCalls = [], globalEvents = new Events(), doc = new Events();
  let serial = 0;
  const context = new Proxy({
    measureText(text) { return {width: Array.from(text).length * 7.2}; },
    createRadialGradient() { return {addColorStop() {}}; }
  }, {get(target, prop) { return prop in target ? target[prop] : (...args) => drawCalls.push([prop, ...args]); }});
  doc.hidden = false;
  const motion = new Events(); motion.matches = reduced;
  global.devicePixelRatio = 3;
  global.matchMedia = () => motion;
  global.addEventListener = globalEvents.addEventListener.bind(globalEvents);
  global.removeEventListener = globalEvents.removeEventListener.bind(globalEvents);
  global.requestAnimationFrame = fn => { frames.set(++serial, fn); return serial; };
  global.cancelAnimationFrame = id => frames.delete(id);
  const observers = [];
  global.ResizeObserver = class { constructor(fn) { this.fn = fn; observers.push(this); } observe() {} disconnect() { this.disconnected = true; } };
  global.IntersectionObserver = class { constructor(fn) { this.fn = fn; observers.push(this); } observe() {} disconnect() { this.disconnected = true; } };
  const canvas = new Events();
  canvas.ownerDocument = doc;
  canvas.style = {display: "inline", width: "", height: "", touchAction: "", cursor: ""};
  canvas.attributes = new Map();
  canvas.getAttribute = key => canvas.attributes.get(key) ?? null;
  canvas.setAttribute = (key, value) => canvas.attributes.set(key, value);
  canvas.removeAttribute = key => canvas.attributes.delete(key);
  canvas.getContext = name => name === "2d" ? context : null;
  canvas.getBoundingClientRect = () => ({left: 20, top: 30, ...dimensions});
  canvas.capture = new Set();
  canvas.setPointerCapture = id => canvas.capture.add(id);
  canvas.releasePointerCapture = id => canvas.capture.delete(id);
  canvas.hasPointerCapture = id => canvas.capture.has(id);
  const orbit = new NexusOrbit(canvas, {
    onSelect: (...args) => callbacks.select.push(args),
    onHover: (...args) => callbacks.hover.push(args),
    onStats: value => callbacks.stats.push(value)
  });
  const flush = (time = 100) => {
    const queued = [...frames.entries()];
    for (const [id, fn] of queued) { frames.delete(id); fn(time); }
  };
  return {orbit, canvas, context, frames, drawCalls, globalEvents, doc, motion, callbacks, observers, dimensions, flush};
}

function graph() {
  return {
    nodes: [
      {id: "root:nexus", label: "NEXUS", kind: "root"},
      {id: "topic:rag", label: "RAG & Wissen", kind: "topic", weight: 32, color: "#79e5ce"},
      {id: "topic:agents", label: "Agenten", kind: "topic", weight: 17},
      {id: "ct:2601:a", label: "Quellengebundene Suche", kind: "article", groupId: "topic:rag", priority: "P0"},
      {id: "resource:csv", label: "Artikelindex", kind: "resource", groupId: "topic:rag"},
      {id: "brand:claude", label: "Claude", kind: "brand", groupId: "topic:agents"}
    ],
    edges: [
      {source: "root:nexus", target: "topic:rag", kind: "contains"},
      {source: "root:nexus", target: "topic:agents", kind: "contains"},
      {source: "topic:rag", target: "ct:2601:a", kind: "classified"},
      {source: "topic:rag", target: "resource:csv", kind: "source"},
      {source: "topic:agents", target: "brand:claude", kind: "mentions"}
    ]
  };
}

function pointEvent(orbit, id, type, extra = {}) {
  const point = orbit.projected.find(node => node.id === id);
  return {pointerId: 7, button: 0, isPrimary: true, clientX: point.x + 20, clientY: point.y + 30, type, ...extra};
}

test("layout seed is deterministic, bounded, and not a file-hash claim", () => {
  assert.equal(math.hash32("ct:123"), math.hash32("ct:123"));
  assert.notEqual(math.hash32("ct:123"), math.hash32("ct:124"));
  for (let i = 0; i < 200; i++) assert.ok(math.unitSeed("n" + i) >= 0 && math.unitSeed("n" + i) < 1);
});

test("unsafe colors cannot enter canvas styles", () => {
  assert.equal(math.safeColor("#12aBfF", "topic"), "#12aBfF");
  assert.equal(math.safeColor("url(javascript:alert(1))", "article"), "#b0c9e8");
});

test("rotation preserves point norm", () => {
  const point = {x: 30, y: -14, z: 28};
  const result = math.rotatePoint(point, 0.63, -0.37);
  assert.ok(Math.abs(Math.hypot(point.x, point.y, point.z) - Math.hypot(result.x, result.y, result.z)) < 1e-10);
});

test("perspective maps origin to center and near points larger", () => {
  const center = math.projectPoint({x: 0, y: 0, z: 0}, 800, 600, 1, 0, 0);
  assert.equal(center.x, 400); assert.equal(center.y, 300);
  const near = math.projectPoint({x: 100, y: 0, z: -100}, 800, 600, 1, 0, 0);
  const far = math.projectPoint({x: 100, y: 0, z: 100}, 800, 600, 1, 0, 0);
  assert.ok(near.x > far.x && near.perspective > far.perspective);
});

test("graph normalization rejects duplicate identities and dangling endpoints", () => {
  const input = graph(); input.nodes.push(input.nodes[0], {id: "", label: "invalid"});
  input.edges.push(input.edges[0], {source: "missing", target: "topic:rag"}, {source: "root:nexus", target: "root:nexus"});
  const normalized = math.normalizeGraph(input);
  assert.equal(normalized.nodes.length, 6); assert.equal(normalized.edges.length, 5);
});

test("typed relationships are retained, no synthetic edges are generated", () => {
  const input = graph(); input.edges.push({source: "root:nexus", target: "topic:rag", kind: "different"});
  const normalized = math.normalizeGraph(input);
  assert.equal(normalized.edges.length, 6);
  assert.equal(math.normalizeGraph({nodes: input.nodes, edges: []}).edges.length, 0);
});

test("positioning is deterministic and does not mutate supplied evidence", () => {
  const input = math.normalizeGraph(graph()).nodes, before = JSON.stringify(input);
  const first = math.positionNodes(input), second = math.positionNodes(input);
  assert.deepEqual(first, second); assert.equal(JSON.stringify(input), before);
  assert.deepEqual(first.find(n => n.kind === "root").position, {x: 0, y: 0, z: 0});
});

test("article groupId maps to full topic id", () => {
  const nodes = math.positionNodes(math.normalizeGraph(graph()).nodes);
  const article = nodes.find(n => n.id === "ct:2601:a").position;
  const topic = nodes.find(n => n.id === "topic:rag").position;
  assert.ok(Math.hypot(article.x - topic.x, article.y - topic.y, article.z - topic.z) <= 54.001);
});

test("unicode labels truncate without breaking characters", () => {
  const context = {measureText: text => ({width: Array.from(text).length * 10})};
  assert.equal(math.truncateLabel(context, "📚Wissen", 40), "📚Wi…");
});

test("constructor explicitly rejects missing canvas and context", () => {
  assert.throws(() => new NexusOrbit(null), TypeError);
  assert.throws(() => new NexusOrbit({getContext: () => null}), /Canvas2D/);
});

test("high DPI is capped at two and accessibility help is present", () => {
  const env = fixture();
  assert.equal(env.canvas.width, 1600); assert.equal(env.canvas.height, 1200);
  assert.equal(env.canvas.getAttribute("tabindex"), "0");
  assert.match(env.canvas.getAttribute("aria-label"), /Ergebnisliste/);
  env.orbit.destroy();
});

test("reduced motion initializes paused", () => {
  const env = fixture(true); assert.equal(env.orbit.paused, true); env.orbit.destroy();
});

test("graph render produces only supplied nodes and relationships", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  assert.equal(env.orbit.nodes.length, 6); assert.equal(env.orbit.edges.length, 5);
  assert.equal(env.orbit.projected.length, 6);
  assert.equal(env.callbacks.stats.at(-1).layout, "DERIVED_VISUALIZATION");
  assert.equal(env.callbacks.stats.at(-1).nodes, 6);
  env.orbit.destroy();
});

test("paused graph has no recurring animation frame", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  assert.equal(env.frames.size, 0); env.orbit.destroy();
});

test("unpaused graph schedules frames and advances yaw with elapsed time", () => {
  const env = fixture(false); env.orbit.setGraph(graph()); env.flush(100);
  const before = env.orbit.yaw; assert.equal(env.frames.size, 1); env.flush(140);
  assert.ok(env.orbit.yaw > before); env.orbit.setPaused(true); env.flush(180);
  assert.equal(env.frames.size, 0); env.orbit.destroy();
});

test("zero sized canvas does not animate and resumes after resize", () => {
  const env = fixture(false, {width: 0, height: 0}); env.orbit.setGraph(graph());
  assert.equal(env.frames.size, 0);
  env.dimensions.width = 700; env.dimensions.height = 500; env.orbit.resize();
  assert.equal(env.frames.size, 1); env.orbit.destroy();
});

test("hidden page cancels animation and visible page resumes", () => {
  const env = fixture(false); env.orbit.setGraph(graph()); env.flush();
  env.doc.hidden = true; env.doc.emit("visibilitychange"); assert.equal(env.frames.size, 0);
  env.doc.hidden = false; env.doc.emit("visibilitychange"); assert.equal(env.frames.size, 1);
  env.orbit.destroy();
});

test("offscreen canvas cancels animation", () => {
  const env = fixture(false); env.orbit.setGraph(graph()); env.flush();
  env.observers[1].fn([{isIntersecting: false}]); assert.equal(env.frames.size, 0);
  env.observers[1].fn([{isIntersecting: true}]); assert.equal(env.frames.size, 1);
  env.orbit.destroy();
});

test("click on actual projected node selects its source id", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  env.canvas.emit("pointerdown", pointEvent(env.orbit, "root:nexus", "pointerdown"));
  env.canvas.emit("pointerup", pointEvent(env.orbit, "root:nexus", "pointerup"));
  assert.equal(env.callbacks.select.length, 1);
  assert.equal(env.callbacks.select[0][0], "root:nexus");
  assert.equal(env.callbacks.select[0][1].id, "root:nexus");
  assert.equal(env.canvas.capture.size, 0); env.orbit.destroy();
});

test("drag rotates without firing a selection", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  const start = pointEvent(env.orbit, "root:nexus", "pointerdown"), before = env.orbit.yaw;
  env.canvas.emit("pointerdown", start);
  env.canvas.emit("pointermove", {...start, clientX: start.clientX + 30});
  env.canvas.emit("pointerup", {...start, clientX: start.clientX + 30});
  assert.notEqual(env.orbit.yaw, before); assert.equal(env.callbacks.select.length, 0); env.orbit.destroy();
});

test("release displacement prevents click even if move event was coalesced away", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  const root = pointEvent(env.orbit, "root:nexus", "pointerdown");
  env.canvas.emit("pointerdown", {...root, clientX: root.clientX + 25});
  env.canvas.emit("pointerup", root);
  assert.equal(env.callbacks.select.length, 0); env.orbit.destroy();
});

test("pointer cancellation never selects a node", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  env.canvas.emit("pointerdown", pointEvent(env.orbit, "root:nexus", "pointerdown"));
  env.canvas.emit("pointercancel", {pointerId: 7});
  assert.equal(env.callbacks.select.length, 0); assert.equal(env.canvas.capture.size, 0); env.orbit.destroy();
});

test("nonprimary or secondary-button pointers are ignored", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  const event = pointEvent(env.orbit, "root:nexus", "pointerdown");
  env.canvas.emit("pointerdown", {...event, button: 2}); assert.equal(env.orbit._drag, null);
  env.canvas.emit("pointerdown", {...event, isPrimary: false}); assert.equal(env.orbit._drag, null);
  env.orbit.destroy();
});

test("hover callback exposes actual node and canvas coordinates", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  env.canvas.emit("pointermove", pointEvent(env.orbit, "root:nexus", "pointermove"));
  assert.equal(env.callbacks.hover.at(-1)[0].id, "root:nexus");
  assert.deepEqual(env.callbacks.hover.at(-1)[1], {x: 400, y: 300});
  env.canvas.emit("pointerleave"); assert.equal(env.callbacks.hover.at(-1)[0], null); env.orbit.destroy();
});

test("wheel zoom is local, bounded, and does not hijack browser ctrl-zoom", () => {
  const env = fixture(true); let prevented = 0;
  env.canvas.emit("wheel", {deltaY: -120, deltaMode: 0, preventDefault: () => prevented++});
  assert.ok(env.orbit.zoomLevel > 1); assert.equal(prevented, 1);
  const before = env.orbit.zoomLevel;
  env.canvas.emit("wheel", {deltaY: -120, ctrlKey: true, preventDefault: () => prevented++});
  assert.equal(env.orbit.zoomLevel, before); assert.equal(prevented, 1);
  env.orbit.zoom(100); assert.equal(env.orbit.zoomLevel, 2.8);
  env.orbit.zoom(0.001); assert.equal(env.orbit.zoomLevel, 0.52);
  env.orbit.zoom(NaN); assert.equal(env.orbit.zoomLevel, 0.52);
  env.orbit.destroy();
});

test("keyboard controls rotate, reset and pause, preserving other shortcuts", () => {
  const env = fixture(true); let prevented = 0;
  const emit = key => env.canvas.emit("keydown", {key, preventDefault: () => prevented++});
  emit("ArrowLeft"); assert.ok(env.orbit.yaw < 0.18);
  emit("+"); assert.ok(env.orbit.zoomLevel > 1);
  emit("Home"); assert.equal(env.orbit.zoomLevel, 1); assert.equal(env.orbit.yaw, 0.18);
  emit(" "); assert.equal(env.orbit.paused, false);
  emit("Tab"); assert.equal(prevented, 4); env.orbit.destroy();
});

test("selection cannot point at a removed or nonexistent record", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.orbit.setSelected("ct:2601:a");
  assert.equal(env.orbit.selectedId, "ct:2601:a");
  env.orbit.setSelected("absent"); assert.equal(env.orbit.selectedId, null);
  env.orbit.setSelected("ct:2601:a"); env.orbit.setGraph({nodes: [], edges: []});
  assert.equal(env.orbit.selectedId, null); assert.equal(env.orbit.projected.length, 0);
  env.orbit.destroy();
});

test("system motion preference change pauses running animation", () => {
  const env = fixture(false); env.motion.emit("change", {matches: true});
  assert.equal(env.orbit.paused, true); env.orbit.destroy();
});

test("destroy releases capture, observers, listeners and restores element state", () => {
  const env = fixture(true); env.orbit.setGraph(graph()); env.flush();
  env.canvas.emit("pointerdown", pointEvent(env.orbit, "root:nexus", "pointerdown"));
  env.orbit.destroy(); env.orbit.destroy();
  assert.equal(env.frames.size, 0); assert.equal(env.canvas.capture.size, 0);
  assert.ok(env.observers.every(observer => observer.disconnected));
  assert.equal([...env.canvas.events.values()].reduce((sum, listeners) => sum + listeners.size, 0), 0);
  assert.equal(env.canvas.style.display, "inline"); assert.equal(env.canvas.getAttribute("tabindex"), null);
});

test("no graph callbacks or frames occur after destruction", () => {
  const env = fixture(true); env.orbit.destroy(); const stats = env.callbacks.stats.length;
  env.orbit.setGraph(graph()); env.orbit.setSelected("root:nexus"); env.orbit.setPaused(false); env.orbit.zoom(2); env.orbit.reset();
  assert.equal(env.frames.size, 0); assert.equal(env.callbacks.stats.length, stats);
});
