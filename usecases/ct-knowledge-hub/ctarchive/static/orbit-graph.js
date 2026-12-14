const PALETTE = ["#76adff", "#62d5ae", "#c2a0ff", "#ffd584", "#ff98ad", "#7bdef1", "#badf80", "#f2ad86"];
function hash(value) { let h = 2166136261; for (const c of String(value)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
function spherical(index, count, radius) {
  const y = 1 - 2 * (index + .5) / Math.max(count, 1), r = Math.sqrt(Math.max(0, 1 - y * y)), theta = index * 2.399963229728653;
  return {x: Math.cos(theta) * r * radius, y: y * radius, z: Math.sin(theta) * r * radius};
}

/** Deterministic projection of supplied source-backed nodes. No invented data. */
export class OrbitGraph {
  constructor(canvas, tooltip, onSelect) {
    this.canvas = canvas; this.tooltip = tooltip; this.onSelect = onSelect;
    this.ctx = canvas.getContext("2d"); this.nodes = []; this.edges = []; this.projected = [];
    this.yaw = -.25; this.pitch = .17; this.zoom = 1; this.width = 800; this.height = 520;
    this.handlers = [];
    this.bind("pointerdown", e => { if (e.button !== 0) return; this.drag = {x: e.clientX, y: e.clientY, startX: e.clientX, startY: e.clientY, moved: false}; canvas.setPointerCapture?.(e.pointerId); });
    this.bind("pointermove", e => {
      if (this.drag) {
        const dx = e.clientX - this.drag.x, dy = e.clientY - this.drag.y;
        this.yaw += dx * .006; this.pitch = Math.max(-1.3, Math.min(1.3, this.pitch + dy * .006));
        this.drag.x = e.clientX; this.drag.y = e.clientY;
        if (Math.hypot(e.clientX - this.drag.startX, e.clientY - this.drag.startY) > 5) this.drag.moved = true;
        this.tooltip.hidden = true; this.draw(); return;
      }
      const rect = canvas.getBoundingClientRect(), x = e.clientX - rect.left, y = e.clientY - rect.top, node = this.hit(x, y);
      canvas.style.cursor = node ? "pointer" : "grab";
      if (node !== this.hovered) { this.hovered = node; this.draw(); }
      this.tooltip.hidden = !node;
      if (node) { this.tooltip.textContent = node.data.label + (Number.isFinite(node.data.count) ? " · " + node.data.count + " Einträge" : ""); this.tooltip.style.left = Math.min(x + 14, this.width - 230) + "px"; this.tooltip.style.top = Math.max(12, y - 40) + "px"; }
    });
    this.bind("pointerup", e => {
      const drag = this.drag; this.drag = null; canvas.releasePointerCapture?.(e.pointerId);
      if (!drag?.moved) { const rect = canvas.getBoundingClientRect(); const node = this.hit(e.clientX - rect.left, e.clientY - rect.top); if (node) this.onSelect(node.data); }
    });
    this.bind("pointercancel", () => { this.drag = null; });
    this.bind("pointerleave", () => { if (!this.drag) { this.hovered = null; this.tooltip.hidden = true; this.draw(); } });
    this.bind("wheel", e => { e.preventDefault(); this.scale(e.deltaY < 0 ? 1.1 : 1 / 1.1); }, {passive: false});
    this.bind("keydown", e => {
      const moves = {ArrowLeft: [-.12,0], ArrowRight: [.12,0], ArrowUp: [0,-.12], ArrowDown: [0,.12]};
      if (moves[e.key]) { e.preventDefault(); this.yaw += moves[e.key][0]; this.pitch = Math.max(-1.3,Math.min(1.3,this.pitch+moves[e.key][1])); this.draw(); }
      else if (["+", "="].includes(e.key)) { e.preventDefault(); this.scale(1.2); }
      else if (e.key === "-") { e.preventDefault(); this.scale(1/1.2); }
      else if (e.key === "Home") { e.preventDefault(); this.reset(); }
    });
    this.resizeObserver = new ResizeObserver(() => this.resize()); this.resizeObserver.observe(canvas); this.resize();
  }
  bind(name, fn, options) { this.canvas.addEventListener(name, fn, options); this.handlers.push([name,fn,options]); }
  destroy() { this.resizeObserver?.disconnect(); for (const [name,fn,options] of this.handlers) this.canvas.removeEventListener(name,fn,options); }
  resize() {
    const r = this.canvas.getBoundingClientRect(); if (!r.width || !r.height) return;
    this.width = r.width; this.height = r.height; const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.canvas.width = Math.round(r.width*dpr); this.canvas.height = Math.round(r.height*dpr); this.ctx?.setTransform(dpr,0,0,dpr,0,0); this.draw();
  }
  setData(data) {
    const source = Array.isArray(data.nodes) ? data.nodes : [];
    const topics = source.filter(n => n.kind === "topic").sort((a,b) => String(a.id).localeCompare(String(b.id)));
    const topicMap = new Map(topics.map((n,i) => [String(n.id), {...spherical(i,topics.length,205),color:/^#[0-9a-f]{6}$/i.test(n.color||"")?n.color:PALETTE[i%PALETTE.length]}]));
    const articleTopics = new Map();
    for (const edge of data.edges || []) {
      const a = String(edge.source), b = String(edge.target);
      if (topicMap.has(a) && !articleTopics.has(b)) articleTopics.set(b,a);
      if (topicMap.has(b) && !articleTopics.has(a)) articleTopics.set(a,b);
    }
    this.nodes = source.map((data,index) => {
      const id = String(data.id), seed = hash(id), isTopic = data.kind === "topic", isRoot = data.kind === "root";
      let p;
      if (isRoot) p = {x:0,y:0,z:0,color:"#88b8ff"};
      else if (isTopic) p = topicMap.get(id);
      else {
        const parent = topicMap.get(articleTopics.get(id));
        const angle = (seed%360)*Math.PI/180, inclination = ((seed>>>8)%180)*Math.PI/180;
        const radius = 35 + (seed%55);
        p = parent ? {x:parent.x+Math.cos(angle)*Math.sin(inclination)*radius,y:parent.y+Math.cos(inclination)*radius,z:parent.z+Math.sin(angle)*Math.sin(inclination)*radius,color:parent.color} : {...spherical(index,source.length,270),color:"#a1afca"};
      }
      return {id,data,...p,radius:isRoot?21:isTopic?9:3.2};
    });
    const ids = new Set(this.nodes.map(n => n.id));
    this.edges = (data.edges || []).filter(e => ids.has(String(e.source)) && ids.has(String(e.target)));
    this.hovered = null; this.tooltip.hidden = true; this.draw();
  }
  scale(factor) { this.zoom = Math.max(.45,Math.min(2.4,this.zoom*factor)); this.draw(); }
  reset() { this.yaw = -.25; this.pitch = .17; this.zoom = 1; this.draw(); }
  project(p) {
    const yCos = Math.cos(this.yaw), ySin = Math.sin(this.yaw), xCos = Math.cos(this.pitch), xSin = Math.sin(this.pitch);
    const x = p.x*yCos+p.z*ySin, z0 = -p.x*ySin+p.z*yCos, y=p.y*xCos-z0*xSin, z=p.y*xSin+z0*xCos;
    const screenScale = Math.min(this.width/760,this.height/590)*this.zoom, perspective = 680/(680+z);
    return {...p,sx:this.width/2+x*perspective*screenScale,sy:this.height/2+y*perspective*screenScale,z,scale:perspective*screenScale};
  }
  hit(x,y) { return [...this.projected].sort((a,b)=>a.z-b.z).find(p=>Math.hypot(x-p.sx,y-p.sy)<Math.max(9,p.radius*p.scale+5)); }
  draw() {
    const c=this.ctx;if(!c)return;const w=this.width,h=this.height;
    c.clearRect(0,0,w,h);c.fillStyle="#090f1d";c.fillRect(0,0,w,h);
    const glow=c.createRadialGradient(w/2,h/2,0,w/2,h/2,Math.max(w,h)*.55);glow.addColorStop(0,"#142b4b");glow.addColorStop(1,"#090f1d");c.fillStyle=glow;c.fillRect(0,0,w,h);
    c.strokeStyle="#a9c7ff0c";c.lineWidth=1;
    for(let i=0;i<5;i++){c.beginPath();c.ellipse(w/2,h/2,(75+i*45)*Math.min(w/760,h/590)*this.zoom,(23+i*15)*Math.min(w/760,h/590)*this.zoom,-.15,0,Math.PI*2);c.stroke();}
    this.projected=this.nodes.map(n=>this.project(n));const map=new Map(this.projected.map(n=>[n.id,n]));
    for(const edge of this.edges){const a=map.get(String(edge.source)),b=map.get(String(edge.target));const active=this.hovered&&(a.id===this.hovered.id||b.id===this.hovered.id);c.strokeStyle=active?"#a3c6ff8c":"#8eb6e82a";c.lineWidth=active?1.4:.6;c.beginPath();c.moveTo(a.sx,a.sy);c.lineTo(b.sx,b.sy);c.stroke();}
    for(const p of [...this.projected].sort((a,b)=>b.z-a.z)){
      const r=Math.max(2,p.radius*p.scale),root=p.data.kind==="root",topic=p.data.kind==="topic",hover=this.hovered?.id===p.id;
      if(root||topic||hover){const g=c.createRadialGradient(p.sx,p.sy,0,p.sx,p.sy,r*3.1);g.addColorStop(0,p.color+"50");g.addColorStop(1,p.color+"00");c.fillStyle=g;c.beginPath();c.arc(p.sx,p.sy,r*3.1,0,Math.PI*2);c.fill();}
      c.fillStyle=p.color;c.globalAlpha=topic||root?1:Math.max(.4,Math.min(.9,p.scale));c.beginPath();c.arc(p.sx,p.sy,r,0,Math.PI*2);c.fill();c.globalAlpha=1;
      if(root){c.fillStyle="#0f203c";c.beginPath();c.arc(p.sx,p.sy,r*.74,0,Math.PI*2);c.fill();c.strokeStyle="#a9cdff";c.lineWidth=.9;c.beginPath();for(let j=0;j<6;j++){const a=j*Math.PI/3;c.moveTo(p.sx,p.sy);c.lineTo(p.sx+Math.cos(a)*r*.8,p.sy+Math.sin(a)*r*.8);}c.stroke();}
      if(topic||root||hover){c.fillStyle=hover?"#ffffff":root?"#b8d5ff":"#d3dff1";c.font=(root?"700 12px":"500 10px")+" system-ui";c.textAlign="center";let label=String(p.data.label||p.id);if(label.length>28)label=label.slice(0,26)+"…";c.fillText(label,p.sx,p.sy+r+16);if(topic&&Number.isFinite(p.data.count)){c.fillStyle="#7890ae";c.font="9px system-ui";c.fillText(String(p.data.count)+" Einträge",p.sx,p.sy+r+29);}}
    }
  }
}
