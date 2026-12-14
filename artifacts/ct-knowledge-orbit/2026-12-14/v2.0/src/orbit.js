/*
 * NEXUS Orbit — dependency-free perspective-3D graph view.
 * Graph data and relationships are supplied by the caller, never generated here.
 * Decorative orbital guides/stars are not records or evidence of live services.
 * Design reuse: the user's domain-planet / central-core / source-inspector layout.
 * No source-template scripts, random records, sample hashes, or backend states reused.
 */
(function (root) {
  "use strict";

  const TAU = Math.PI * 2;
  const KINDS = new Set(["root", "topic", "article", "resource", "brand"]);
  const FALLBACK = {
    root: "#70e1e8", topic: "#8eafff", article: "#b0c9e8",
    resource: "#e9b86f", brand: "#c99cff"
  };
  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

  function hash32(value) {
    // Layout seed only — this is deliberately not a source/file checksum.
    let result = 2166136261;
    for (const char of String(value)) {
      result = Math.imul(result ^ char.codePointAt(0), 16777619);
    }
    result ^= result >>> 16;
    result = Math.imul(result, 0x85ebca6b);
    result ^= result >>> 13;
    result = Math.imul(result, 0xc2b2ae35);
    return (result ^ (result >>> 16)) >>> 0;
  }

  function unitSeed(value) {
    return hash32(value) / 4294967296;
  }

  function safeColor(value, kind) {
    return typeof value === "string" && /^#[0-9a-f]{6}$/i.test(value)
      ? value : FALLBACK[kind] || FALLBACK.article;
  }

  function rotatePoint(point, yaw, pitch) {
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const cx = Math.cos(pitch), sx = Math.sin(pitch);
    const x = point.x * cy - point.z * sy;
    const z = point.x * sy + point.z * cy;
    return {x, y: point.y * cx - z * sx, z: point.y * sx + z * cx};
  }

  function projectPoint(point, width, height, zoom, yaw, pitch) {
    const rotated = rotatePoint(point, yaw, pitch);
    const perspective = 1200 / Math.max(450, 1200 + rotated.z);
    const unit = Math.min(width / 790, height / 610) * zoom;
    return {
      x: width / 2 + rotated.x * unit * perspective,
      y: height / 2 + rotated.y * unit * perspective,
      z: rotated.z,
      perspective,
      unit
    };
  }

  function normalizeGraph(graph) {
    const map = new Map(), nodes = [], edges = [], keys = new Set();
    for (const input of Array.isArray(graph?.nodes) ? graph.nodes : []) {
      if (!input || typeof input.id !== "string" || !input.id || map.has(input.id)) continue;
      const kind = KINDS.has(input.kind) ? input.kind : "article";
      const node = {
        ...input, kind, label: String(input.label || input.id),
        color: safeColor(input.color, kind),
        weight: Number.isFinite(Number(input.weight)) ? Math.max(0, Number(input.weight)) : 0,
        groupId: typeof input.groupId === "string" ? input.groupId : null
      };
      nodes.push(node);
      map.set(node.id, node);
    }
    for (const input of Array.isArray(graph?.edges) ? graph.edges : []) {
      if (!input || !map.has(input.source) || !map.has(input.target) || input.source === input.target) continue;
      const kind = String(input.kind || "related");
      const key = JSON.stringify([input.source, input.target, kind]);
      if (!keys.has(key)) {
        keys.add(key);
        edges.push({source: input.source, target: input.target, kind});
      }
    }
    return {nodes, edges};
  }

  function nodeRadius(node) {
    if (node.kind === "root") return 20;
    if (node.kind === "topic") return 9 + Math.min(7, Math.log2(node.weight + 1));
    if (node.kind === "resource") return 6;
    if (node.kind === "brand") return 7;
    return node.priority === "P0" ? 5 : 3.4;
  }

  function positionNodes(nodes) {
    const anchors = new Map();
    const topics = nodes.filter(node => node.kind === "topic")
      .slice().sort((a, b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
    topics.forEach((node, index) => {
      const angle = TAU * index / Math.max(1, topics.length) - Math.PI / 2;
      anchors.set(node.id, {
        x: Math.cos(angle) * 245,
        y: Math.sin(angle) * 174,
        z: Math.cos(angle * 2 + 0.6) * 68
      });
    });
    return nodes.map(node => {
      let position = anchors.get(node.id);
      if (node.kind === "root") position = {x: 0, y: 0, z: 0};
      if (!position) {
        const anchor = anchors.get(node.groupId);
        const angle = TAU * unitSeed(node.id + ":angle");
        const vertical = 2 * unitSeed(node.id + ":vertical") - 1;
        const radius = anchor ? 25 + 29 * unitSeed(node.id + ":radius") : 246 + 40 * unitSeed(node.id + ":radius");
        const horizontal = Math.sqrt(1 - vertical * vertical);
        position = anchor ? {
          x: anchor.x + radius * horizontal * Math.cos(angle),
          y: anchor.y + radius * horizontal * Math.sin(angle),
          z: anchor.z + radius * vertical
        } : {
          x: radius * Math.cos(angle), y: radius * 0.65 * Math.sin(angle), z: vertical * 105
        };
      }
      return {...node, position, radius: nodeRadius(node)};
    });
  }

  function intersects(a, b) {
    return a.x < b.x + b.w + 3 && a.x + a.w + 3 > b.x &&
      a.y < b.y + b.h + 3 && a.y + a.h + 3 > b.y;
  }

  function truncateLabel(context, value, maxWidth) {
    if (context.measureText(value).width <= maxWidth) return value;
    const chars = Array.from(value);
    while (chars.length > 1 && context.measureText(chars.join("") + "…").width > maxWidth) chars.pop();
    return chars.join("") + "…";
  }

  class NexusOrbit {
    constructor(canvas, callbacks = {}) {
      if (!canvas || typeof canvas.getContext !== "function") throw new TypeError("Ein Canvas-Element ist erforderlich.");
      this.canvas = canvas;
      this.context = canvas.getContext("2d", {alpha: false});
      if (!this.context) throw new Error("Canvas2D ist in diesem Browser nicht verfügbar.");
      this.document = canvas.ownerDocument || root.document;
      this.callbacks = callbacks;
      this.nodes = [];
      this.edges = [];
      this.byId = new Map();
      this.neighbors = new Map();
      this.projected = [];
      this.selectedId = null;
      this.hoveredId = null;
      this.width = 0;
      this.height = 0;
      this.dpr = 1;
      this.yaw = 0.18;
      this.pitch = -0.15;
      this.zoomLevel = 1;
      this._motion = typeof root.matchMedia === "function" ? root.matchMedia("(prefers-reduced-motion: reduce)") : null;
      this._paused = Boolean(this._motion?.matches);
      this._inViewport = true;
      this._hasSize = false;
      this._dirty = true;
      this._destroyed = false;
      this._raf = null;
      this._lastTick = null;
      this._lastDraw = 0;
      this._drag = null;
      this._statsKey = "";
      this._listeners = [];
      this._oldStyle = Object.fromEntries(["display", "width", "height", "touchAction", "cursor"].map(key => [key, canvas.style[key]]));
      this._oldTabIndex = canvas.getAttribute("tabindex");
      this._oldLabel = canvas.getAttribute("aria-label");
      this._setup();
    }

    get paused() { return this._paused; }

    _setup() {
      Object.assign(this.canvas.style, {display: "block", width: "100%", height: "100%", touchAction: "none", cursor: "grab"});
      if (this._oldTabIndex === null) this.canvas.setAttribute("tabindex", "0");
      if (this._oldLabel === null) this.canvas.setAttribute("aria-label", "Interaktiver 3D-Wissensgraph. Ziehen oder Pfeiltasten zum Drehen, Plus und Minus zum Zoomen, Leertaste für Pause. Artikel sind auch in der Ergebnisliste erreichbar.");
      this._listen(this.canvas, "pointerdown", event => this._pointerDown(event));
      this._listen(this.canvas, "pointermove", event => this._pointerMove(event));
      this._listen(this.canvas, "pointerup", event => this._pointerUp(event, false));
      this._listen(this.canvas, "pointercancel", event => this._pointerUp(event, true));
      this._listen(this.canvas, "lostpointercapture", event => this._pointerUp(event, true));
      this._listen(this.canvas, "pointerleave", () => { if (!this._drag) this._setHover(null, null); });
      this._listen(this.canvas, "wheel", event => this._wheel(event), {passive: false});
      this._listen(this.canvas, "keydown", event => this._keyDown(event));
      this._listen(this.document, "visibilitychange", () => { this._lastTick = null; this._invalidate(); });
      this._listen(root, "resize", () => this.resize());
      if (this._motion?.addEventListener) this._listen(this._motion, "change", event => { if (event.matches) this.setPaused(true); });
      if (typeof root.ResizeObserver === "function") {
        this._resizer = new root.ResizeObserver(() => this.resize());
        this._resizer.observe(this.canvas);
      }
      if (typeof root.IntersectionObserver === "function") {
        this._intersection = new root.IntersectionObserver(entries => {
          this._inViewport = entries[0]?.isIntersecting !== false;
          this._lastTick = null;
          this._invalidate();
        });
        this._intersection.observe(this.canvas);
      }
      this.resize();
    }

    _listen(target, event, handler, options) {
      if (!target?.addEventListener) return;
      target.addEventListener(event, handler, options);
      this._listeners.push([target, event, handler, options]);
    }

    setGraph(graph) {
      if (this._destroyed) return;
      const normalized = normalizeGraph(graph);
      this.nodes = positionNodes(normalized.nodes);
      this.edges = normalized.edges;
      this.projected = [];
      this.byId = new Map(this.nodes.map(node => [node.id, node]));
      this.neighbors = new Map(this.nodes.map(node => [node.id, new Set()]));
      for (const edge of this.edges) {
        this.neighbors.get(edge.source).add(edge.target);
        this.neighbors.get(edge.target).add(edge.source);
      }
      if (!this.byId.has(this.selectedId)) this.selectedId = null;
      this._setHover(null, null);
      this._invalidate();
      this._emitStats();
    }

    setSelected(id) {
      if (this._destroyed) return;
      this.selectedId = this.byId.has(id) ? id : null;
      this._invalidate();
      this._emitStats();
    }

    setPaused(value) {
      if (this._destroyed) return;
      this._paused = Boolean(value);
      this._lastTick = null;
      this._invalidate();
      this._emitStats();
    }

    reset() {
      if (this._destroyed) return;
      this.yaw = 0.18;
      this.pitch = -0.15;
      this.zoomLevel = 1;
      this._invalidate();
      this._emitStats();
    }

    zoom(factor) {
      if (!Number.isFinite(factor) || factor <= 0 || this._destroyed) return;
      this.zoomLevel = clamp(this.zoomLevel * factor, 0.52, 2.8);
      this._invalidate();
      this._emitStats();
    }

    resize() {
      if (this._destroyed) return;
      const rectangle = this.canvas.getBoundingClientRect();
      this._hasSize = rectangle.width > 0 && rectangle.height > 0;
      if (!this._hasSize) { this._cancelFrame(); return; }
      this.width = rectangle.width;
      this.height = rectangle.height;
      this.dpr = clamp(Number(root.devicePixelRatio) || 1, 1, 2);
      const width = Math.round(this.width * this.dpr), height = Math.round(this.height * this.dpr);
      if (this.canvas.width !== width) this.canvas.width = width;
      if (this.canvas.height !== height) this.canvas.height = height;
      this._invalidate();
    }

    _isVisible() {
      return this._hasSize && this._inViewport && !this.document?.hidden;
    }

    _invalidate() {
      this._dirty = true;
      if (this._destroyed || !this._isVisible()) { this._cancelFrame(); return; }
      if (this._raf === null) this._raf = root.requestAnimationFrame(time => this._tick(time));
    }

    _cancelFrame() {
      if (this._raf !== null) root.cancelAnimationFrame(this._raf);
      this._raf = null;
      this._lastTick = null;
    }

    _tick(time) {
      this._raf = null;
      if (this._destroyed || !this._isVisible()) return;
      const running = !this._paused && !this._drag && this.nodes.length > 0;
      const elapsed = this._lastTick === null ? 0 : clamp(time - this._lastTick, 0, 100);
      this._lastTick = time;
      if (running) this.yaw = (this.yaw + elapsed * 0.000035) % TAU;
      if (this._dirty || time - this._lastDraw >= 1000 / 30) {
        this._render();
        this._lastDraw = time;
        this._dirty = false;
      }
      if (running) this._raf = root.requestAnimationFrame(next => this._tick(next));
    }

    _point(event) {
      const rect = this.canvas.getBoundingClientRect();
      return {x: event.clientX - rect.left, y: event.clientY - rect.top};
    }

    _pointerDown(event) {
      if (this._drag || (event.button !== undefined && event.button !== 0) || event.isPrimary === false) return;
      const point = this._point(event);
      this._drag = {id: event.pointerId, start: point, last: point, distance: 0};
      try { this.canvas.setPointerCapture(event.pointerId); } catch (_) { /* Detached or unsupported capture. */ }
      this.canvas.style.cursor = "grabbing";
      this._setHover(null, null);
      this._invalidate();
    }

    _pointerMove(event) {
      const point = this._point(event);
      if (this._drag && event.pointerId === this._drag.id) {
        this.yaw += (point.x - this._drag.last.x) * 0.005;
        this.pitch = clamp(this.pitch + (point.y - this._drag.last.y) * 0.004, -1.2, 1.2);
        this._drag.distance = Math.max(this._drag.distance, Math.hypot(point.x - this._drag.start.x, point.y - this._drag.start.y));
        this._drag.last = point;
        this._invalidate();
      } else if (!this._drag) {
        const node = this._hitTest(point);
        this._setHover(node, point);
        this.canvas.style.cursor = node ? "pointer" : "grab";
      }
    }

    _pointerUp(event, cancelled) {
      if (!this._drag || this._drag.id !== event.pointerId) return;
      const drag = this._drag;
      this._drag = null;
      this.canvas.style.cursor = "grab";
      try {
        if (this.canvas.hasPointerCapture?.(event.pointerId)) this.canvas.releasePointerCapture(event.pointerId);
      } catch (_) { /* Browser may have already released capture. */ }
      const point = cancelled ? null : this._point(event);
      const distance = point ? Math.max(drag.distance, Math.hypot(point.x - drag.start.x, point.y - drag.start.y)) : Infinity;
      if (!cancelled && distance < 6) {
        const node = this._hitTest(point);
        if (node) {
          this.setSelected(node.id);
          if (typeof this.callbacks.onSelect === "function") this.callbacks.onSelect(node.id, this.byId.get(node.id));
        }
      }
      this._lastTick = null;
      this._invalidate();
    }

    _setHover(node, position) {
      const id = node?.id || null;
      const changed = this.hoveredId !== id;
      this.hoveredId = id;
      if (typeof this.callbacks.onHover === "function") this.callbacks.onHover(id ? this.byId.get(id) : null, position);
      if (changed) this._invalidate();
    }

    _hitTest(point) {
      let nearest = null, best = Infinity;
      for (const node of this.projected) {
        const distance = Math.hypot(point.x - node.x, point.y - node.y);
        const target = Math.max(11, node.screenRadius + 5);
        if (distance <= target && distance / target < best) {
          nearest = node;
          best = distance / target;
        }
      }
      return nearest;
    }

    _wheel(event) {
      if (event.ctrlKey || !Number.isFinite(event.deltaY)) return;
      event.preventDefault();
      const multiplier = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? this.height : 1;
      this.zoom(Math.exp(-clamp(event.deltaY * multiplier, -220, 220) * 0.0014));
    }

    _keyDown(event) {
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      let handled = true;
      if (event.key === "ArrowLeft") this.yaw -= 0.12;
      else if (event.key === "ArrowRight") this.yaw += 0.12;
      else if (event.key === "ArrowUp") this.pitch = clamp(this.pitch - 0.10, -1.2, 1.2);
      else if (event.key === "ArrowDown") this.pitch = clamp(this.pitch + 0.10, -1.2, 1.2);
      else if (event.key === "+" || event.key === "=") this.zoom(1.15);
      else if (event.key === "-") this.zoom(1 / 1.15);
      else if (event.key === " ") this.setPaused(!this._paused);
      else if (event.key === "Home") this.reset();
      else handled = false;
      if (handled) { event.preventDefault(); this._invalidate(); }
    }

    _project(point) {
      return projectPoint(point, this.width, this.height, this.zoomLevel, this.yaw, this.pitch);
    }

    _render() {
      const context = this.context;
      context.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      this._background();
      this._guides();
      this.projected = this.nodes.map(node => {
        const projected = this._project(node.position);
        return {...node, ...projected, screenRadius: node.radius * clamp(projected.perspective * (0.8 + this.zoomLevel * 0.2), 0.7, 1.65)};
      }).sort((a, b) => b.z - a.z);
      const index = new Map(this.projected.map(node => [node.id, node]));
      const activeId = this.hoveredId || this.selectedId;
      this._drawEdges(index, activeId);
      for (const node of this.projected) this._drawNode(node, activeId);
      this._drawLabels(activeId);
      this._emitStats();
    }

    _background() {
      const context = this.context;
      const radius = Math.max(this.width, this.height) * 0.72;
      const gradient = context.createRadialGradient(this.width / 2, this.height * 0.48, 0, this.width / 2, this.height * 0.48, radius);
      gradient.addColorStop(0, "#12223c");
      gradient.addColorStop(0.55, "#0b172a");
      gradient.addColorStop(1, "#070f1c");
      context.fillStyle = gradient;
      context.fillRect(0, 0, this.width, this.height);
      context.fillStyle = "#adbedb";
      for (let index = 0; index < 68; index++) {
        context.globalAlpha = 0.12 + unitSeed("star-alpha:" + index) * 0.23;
        const x = unitSeed("star-x:" + index) * this.width;
        const y = unitSeed("star-y:" + index) * this.height;
        const size = index % 8 === 0 ? 1.25 : 0.7;
        context.fillRect(x, y, size, size);
      }
      context.globalAlpha = 1;
    }

    _guides() {
      const context = this.context;
      context.lineWidth = 0.8;
      context.strokeStyle = "#679bb4";
      context.globalAlpha = 0.15;
      for (const radius of [108, 254, 303]) {
        context.beginPath();
        for (let step = 0; step <= 100; step++) {
          const angle = TAU * step / 100;
          const point = this._project({x: Math.cos(angle) * radius, y: Math.sin(angle) * radius * 0.65, z: Math.sin(angle * 2) * 26});
          if (step === 0) context.moveTo(point.x, point.y);
          else context.lineTo(point.x, point.y);
        }
        context.stroke();
      }
      context.globalAlpha = 1;
    }

    _drawEdges(index, activeId) {
      const context = this.context;
      for (const edge of this.edges) {
        const source = index.get(edge.source), target = index.get(edge.target);
        if (!source || !target) continue;
        const highlighted = activeId && (source.id === activeId || target.id === activeId);
        context.strokeStyle = highlighted ? (source.kind === "topic" ? source.color : target.color) : "#4e789f";
        context.globalAlpha = highlighted ? 0.82 : activeId ? 0.10 : 0.25;
        context.lineWidth = highlighted ? 1.6 : 0.75;
        context.beginPath();
        context.moveTo(source.x, source.y);
        context.lineTo(target.x, target.y);
        context.stroke();
      }
      context.globalAlpha = 1;
    }

    _nodePath(node, radius) {
      const context = this.context;
      context.beginPath();
      if (node.kind === "brand") {
        context.moveTo(node.x, node.y - radius * 1.2);
        context.lineTo(node.x + radius, node.y);
        context.lineTo(node.x, node.y + radius * 1.2);
        context.lineTo(node.x - radius, node.y);
        context.closePath();
      } else if (node.kind === "resource") {
        context.rect(node.x - radius * 0.85, node.y - radius * 0.85, radius * 1.7, radius * 1.7);
      } else context.arc(node.x, node.y, radius, 0, TAU);
    }

    _drawNode(node, activeId) {
      if (node.x < -40 || node.y < -40 || node.x > this.width + 40 || node.y > this.height + 40) return;
      const context = this.context;
      const active = node.id === activeId;
      const related = active || this.neighbors.get(activeId)?.has(node.id);
      const faded = activeId && !related && node.kind !== "root" && node.kind !== "topic";
      const radius = node.screenRadius;
      context.globalAlpha = faded ? 0.28 : 1;
      context.shadowBlur = node.kind === "root" ? 24 : active ? 16 : node.kind === "topic" ? 10 : 0;
      context.shadowColor = node.color;
      this._nodePath(node, radius);
      context.fillStyle = node.color;
      context.fill();
      context.shadowBlur = 0;
      context.strokeStyle = "#f2f7ff";
      context.lineWidth = active ? 2 : 0.65;
      if (node.kind !== "article" || active) context.stroke();
      if (node.kind === "root") this._drawCore(node);
      if (active || node.id === this.selectedId) {
        context.globalAlpha = 0.9;
        context.strokeStyle = "#f2fbff";
        context.lineWidth = 1.25;
        context.beginPath();
        context.arc(node.x, node.y, radius + 5, 0, TAU);
        context.stroke();
      }
      context.globalAlpha = 1;
    }

    _drawCore(node) {
      const context = this.context, radius = node.screenRadius;
      context.strokeStyle = "#08192b";
      context.globalAlpha = 0.5;
      context.lineWidth = 1.2;
      for (const angle of [-0.65, 0.65]) {
        context.beginPath();
        context.ellipse(node.x, node.y, radius * 0.95, radius * 0.32, angle, 0, TAU);
        context.stroke();
      }
      context.globalAlpha = 1;
    }

    _drawLabels(activeId) {
      const context = this.context, occupied = [];
      context.font = "500 14px system-ui, -apple-system, Segoe UI, sans-serif";
      context.textBaseline = "middle";
      const candidates = this.projected.filter(node => node.id === activeId || node.id === this.selectedId || node.kind === "root" || node.kind === "topic");
      const rank = node => node.id === activeId ? 0 : node.id === this.selectedId ? 1 : node.kind === "root" ? 2 : 3;
      candidates.sort((a, b) => rank(a) - rank(b) || a.z - b.z);
      for (const node of candidates) {
        if (node.x < 0 || node.y < 0 || node.x > this.width || node.y > this.height) continue;
        const maxWidth = Math.min(node.kind === "article" ? 250 : 198, this.width - 30);
        const label = truncateLabel(context, node.label, maxWidth);
        const width = context.measureText(label).width + 16, height = 28;
        const rectangle = this._labelRectangle(node, width, height, occupied);
        if (!rectangle) continue;
        occupied.push(rectangle);
        context.fillStyle = "rgba(8,19,35,0.94)";
        context.fillRect(rectangle.x, rectangle.y, width, height);
        context.strokeStyle = node.id === activeId ? node.color : "#29425e";
        context.lineWidth = node.id === activeId ? 1.2 : 0.6;
        context.strokeRect(rectangle.x, rectangle.y, width, height);
        context.fillStyle = node.kind === "topic" ? node.color : "#f0f6ff";
        context.fillText(label, rectangle.x + 8, rectangle.y + height / 2);
      }
    }

    _labelRectangle(node, width, height, occupied) {
      const radius = node.screenRadius + 7;
      const positions = [
        {x: node.x - width / 2, y: node.y + radius},
        {x: node.x - width / 2, y: node.y - radius - height},
        {x: node.x + radius, y: node.y - height / 2},
        {x: node.x - radius - width, y: node.y - height / 2}
      ].map(point => ({x: clamp(point.x, 6, Math.max(6, this.width - width - 6)), y: clamp(point.y, 6, Math.max(6, this.height - height - 6)), w: width, h: height}));
      const available = positions.find(rectangle => occupied.every(previous => !intersects(rectangle, previous)));
      return available || ((node.id === this.hoveredId || node.id === this.selectedId) ? positions[0] : null);
    }

    _emitStats() {
      if (this._destroyed || typeof this.callbacks.onStats !== "function") return;
      const stats = {
        nodes: this.nodes.length, edges: this.edges.length,
        visibleNodes: this.projected.filter(node => node.x >= 0 && node.y >= 0 && node.x <= this.width && node.y <= this.height).length,
        paused: this._paused, selectedId: this.selectedId,
        zoom: Math.round(this.zoomLevel * 100) / 100,
        renderer: "Canvas2D / perspective3D", layout: "DERIVED_VISUALIZATION"
      };
      const key = JSON.stringify(stats);
      if (key !== this._statsKey) { this._statsKey = key; this.callbacks.onStats(stats); }
    }

    destroy() {
      if (this._destroyed) return;
      this._destroyed = true;
      this._cancelFrame();
      this._resizer?.disconnect();
      this._intersection?.disconnect();
      try {
        if (this._drag && this.canvas.hasPointerCapture?.(this._drag.id)) this.canvas.releasePointerCapture(this._drag.id);
      } catch (_) { /* Capture may already have ended. */ }
      this._drag = null;
      for (const [target, event, handler, options] of this._listeners) target.removeEventListener(event, handler, options);
      Object.assign(this.canvas.style, this._oldStyle);
      for (const [attribute, value] of [["tabindex", this._oldTabIndex], ["aria-label", this._oldLabel]]) {
        if (value === null) this.canvas.removeAttribute(attribute);
        else this.canvas.setAttribute(attribute, value);
      }
      this.nodes = [];
      this.edges = [];
      this.projected = [];
      this.byId.clear();
      this.neighbors.clear();
      this._listeners = [];
    }
  }

  const OrbitMath = {clamp, hash32, unitSeed, safeColor, rotatePoint, projectPoint, normalizeGraph, positionNodes, intersects, truncateLabel};
  root.NexusOrbit = NexusOrbit;
  root.OrbitMath = OrbitMath;
  if (typeof module !== "undefined" && module.exports) module.exports = {NexusOrbit, OrbitMath};
})(typeof window !== "undefined" ? window : globalThis);
