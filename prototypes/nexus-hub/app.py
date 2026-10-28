"""NEXUS Hub - Gradio-Zwischenstufe mit 7 Tabs. Start: python app.py -> http://localhost:7860
Lokal only (share=False). Voice: Browser-STT/TTS (Chrome/Edge)."""
import json
import sys
from pathlib import Path

import gradio as gr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agents.orchestrator import a0_route
from core import db, semantic, skills, stack
from evals import run_evals

ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = ROOT.parent / "agent-studio-template"
if not TEMPLATE_DIR.exists():
    TEMPLATE_DIR = ROOT / "prompts"

STT_JS = """() => { const R = window.SpeechRecognition || window.webkitSpeechRecognition;
 if (!R) { alert('Spracherkennung: bitte Chrome oder Edge nutzen'); return; }
 const r = new R(); r.lang = 'de-DE';
 r.onresult = e => { const el = document.querySelector('#chat_in textarea'); el.value = e.results[0][0].transcript;
   el.dispatchEvent(new Event('input', {bubbles: true})); };
 r.start(); }"""
TTS_JS = """() => { const el = document.querySelector('#reply textarea'); if (!el || !el.value) return;
 const u = new SpeechSynthesisUtterance(el.value); u.lang = 'de-DE'; speechSynthesis.cancel(); speechSynthesis.speak(u); }"""


def do_index():
    s = db.index_folder()
    skills.scan()
    return json.dumps(s, indent=2), db.inventory()


def do_search(q):
    hits = db.search(q)
    return [[h["chunk_id"], h["path"], h["layer"], h["heading"], h["snip"]] for h in hits]


def skill_rows():
    return [[s["name"], s["status"], s.get("approved_by") or "", s.get("description", "")[:80]] for s in skills.scan()]


def do_approve(name, who):
    ok = skills.approve(name, who)
    return ("Freigegeben" if ok else "Nicht möglich (Name/Prüfer fehlt)"), skill_rows()


def do_revoke(name):
    skills.revoke(name)
    return "Zurückgesetzt", skill_rows()


def cat_rows():
    return [[e["id"], e["pace"], e["purpose"], e["integrate_when"]] for e in stack.catalog()]


def do_stack(sel):
    return json.dumps({"check": stack.check(sel), "by_pace": stack.by_pace(sel)}, indent=2, ensure_ascii=False)


def do_golden(q, span, sag):
    try:
        g = semantic.golden(q, span, sag)
    except ValueError as e:
        return str(e)
    lv = g["levels"]
    badge = "VERIFIZIERT" if g["verified"] else "NICHT verifiziert"
    return json.dumps({"status": badge, **g}, indent=2, ensure_ascii=False)


def do_evals():
    ok, lines = run_evals.run()
    return f"{ok}/{len(run_evals.TESTS)} bestanden\n" + "\n".join(lines)


def tree(p: Path):
    return "\n".join(str(f.relative_to(p)) for f in sorted(p.rglob("*")) if f.is_file()) or "(leer)"


def chat(msg, history, state):
    if not msg.strip():
        return history, state, "", ""
    role, reply = a0_route(msg, state)
    history = f"{history}\n🧑 {msg}\n🤖 [{role}] {reply}\n".strip()
    return history, state, f"[{role}] {reply}", ""


VERSION = int(gr.__version__.split(".")[0])
demo = gr.Blocks(title="NEXUS Hub") if VERSION >= 6 else gr.Blocks(title="NEXUS Hub")

with demo:
    gr.Markdown("# 🧠 NEXUS Hub\nPace-Layer: **fast** UI/Prompts · **medium** Agenten/Skills · **slow** Daten/Protokolle")
    with gr.Tabs():
        with gr.Tab("1 Index"):
            b = gr.Button("Index starten (Hash-IDs, Chunks, Pace-Layer)", variant="primary")
            st = gr.Code(label="Statistik", language="json")
            inv = gr.Dataframe(headers=["ID", "Pfad", "Layer", "Chunks", "Zeit"], interactive=False)
            b.click(do_index, None, [st, inv])
        with gr.Tab("2 Suche"):
            q = gr.Textbox(label="Suchbegriff (FTS5/BM25)")
            res = gr.Dataframe(headers=["Chunk-ID", "Pfad", "Layer", "Überschrift", "Zitat"], interactive=False)
            gr.Button("Suchen", variant="primary").click(do_search, q, res)
            q.submit(do_search, q, res)
        with gr.Tab("3 Skills (Human-Gate)"):
            sk = gr.Dataframe(value=skill_rows, headers=["Skill", "Status", "Freigabe durch", "Beschreibung"], interactive=False)
            with gr.Row():
                nm = gr.Textbox(label="Skill-Name")
                who = gr.Textbox(label="Freigabe durch (Name)")
            with gr.Row():
                gr.Button("✅ Freigeben").click(do_approve, [nm, who], [gr.Textbox(label="Meldung"), sk])
                gr.Button("↩ Zurücksetzen").click(do_revoke, nm, [gr.Textbox(label="Meldung "), sk])
        with gr.Tab("4 Stack"):
            gr.Dataframe(value=cat_rows, headers=["ID", "Pace", "Zweck", "Wann integrieren"], interactive=False)
            sel = gr.CheckboxGroup([e["id"] for e in stack.catalog()], label="Meine Auswahl", value=["sqlite-fts5", "gradio"])
            out = gr.Code(language="json", label="Check (deterministisch)")
            sel.change(do_stack, sel, out)
        with gr.Tab("5 Check & Nachweis"):
            gr.Markdown("Golden-Fall Parabelseil: **L1** Quelle · **L2** Berechnung + Gegenprobe · **L3** Mensch (Skill `cable-statics` freigeben)")
            with gr.Row():
                q_ = gr.Number(2.0, label="q [kN/m]")
                l_ = gr.Number(100.0, label="L [m]")
                f_ = gr.Number(10.0, label="f [m]")
            g_out = gr.Code(language="json", label="Ergebnis")
            gr.Button("Berechnen", variant="primary").click(do_golden, [q_, l_, f_], g_out)
            ev_out = gr.Textbox(label="Eval-Report", lines=10)
            gr.Button("15 Evals ausführen").click(do_evals, None, ev_out)
        with gr.Tab("6 Template"):
            gr.Markdown(f"Ordner: `{TEMPLATE_DIR}`")
            gr.Textbox(value=tree(TEMPLATE_DIR), lines=14, label="Dateien", interactive=False)
        with gr.Tab("7 Agent & Voice"):
            state = gr.State({})
            hist = gr.Textbox(label="Dialog", lines=10, interactive=False)
            reply = gr.Textbox(label="Letzte Antwort", elem_id="reply", interactive=False)
            msg = gr.Textbox(label="Nachricht (oder 🎤 Diktat)", elem_id="chat_in")
            with gr.Row():
                mic = gr.Button("🎤 Diktat")
                send = gr.Button("Senden", variant="primary")
                say = gr.Button("🔊 Vorlesen")
            mic.click(None, None, None, js=STT_JS)
            say.click(None, None, None, js=TTS_JS)
            send.click(chat, [msg, hist, state], [hist, state, reply, msg])
            msg.submit(chat, [msg, hist, state], [hist, state, reply, msg])

if __name__ == "__main__":
    demo.launch(share=False)
