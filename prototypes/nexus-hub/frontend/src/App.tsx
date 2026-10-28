import { useState } from "react";

// Mockup: Pace-Layer-Spalten + Agent-Panel mit Browser-Voice. Backend: uvicorn mcp_hub.server:app --port 8800
const MCP = "http://localhost:8800/mcp";

async function callTool(name: string, args: Record<string, unknown> = {}) {
  const r = await fetch(MCP, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name, arguments: args } }),
  });
  return (await r.json()).result;
}

const LAYERS = [
  { id: "fast", title: "Schnell", items: ["UI", "Prompts", "Voice-Experimente"] },
  { id: "medium", title: "Mittel", items: ["Agenten", "Skills", "MCP-Tools"] },
  { id: "slow", title: "Langsam", items: ["Markdown + SQLite", "MCP-Protokoll", "Prinzipien"] },
];

export default function App() {
  const [input, setInput] = useState("");
  const [out, setOut] = useState("");

  const dictate = () => {
    const R = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!R) return setOut("Spracherkennung: bitte Chrome oder Edge nutzen.");
    const r = new R();
    r.lang = "de-DE";
    r.onresult = (e: any) => setInput(e.results[0][0].transcript);
    r.start();
  };
  const speak = () => {
    speechSynthesis.cancel();
    speechSynthesis.speak(Object.assign(new SpeechSynthesisUtterance(out), { lang: "de-DE" }));
  };
  const search = async () => setOut(JSON.stringify(await callTool("kb_search", { query: input }), null, 2));

  return (
    <>
      <a className="skip" href="#main">Zum Inhalt springen</a>
      <header><h1>🧠 NEXUS Studio</h1></header>
      <main id="main">
        <section aria-label="Pace-Layer" className="layers">
          {LAYERS.map((l) => (
            <article key={l.id} className={`layer ${l.id}`} aria-labelledby={`h-${l.id}`}>
              <h2 id={`h-${l.id}`}>{l.title}</h2>
              <ul>{l.items.map((i) => <li key={i}>{i}</li>)}</ul>
            </article>
          ))}
        </section>
        <section aria-label="Agent" className="agent">
          <label htmlFor="in">Frage an die Knowledge Base</label>
          <input id="in" value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => e.key === "Enter" && search()} />
          <div className="row">
            <button onClick={dictate} aria-label="Diktat starten">🎤 Diktat</button>
            <button onClick={search}>Suchen</button>
            <button onClick={speak} aria-label="Antwort vorlesen">🔊 Vorlesen</button>
          </div>
          <pre aria-live="polite">{out}</pre>
        </section>
      </main>
    </>
  );
}
