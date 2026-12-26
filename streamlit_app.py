"""JomA+ (SPM Question Bank): Streamlit version backed by local pre-generated questions.

Run on your computer:  .venv\\Scripts\\python.exe -m streamlit run streamlit_app.py
Put it online: see DEPLOY.md. No AWS keys or external APIs are required — all questions
are loaded locally from data/questions.json.
The look (colours, fonts) also needs .streamlit/config.toml.
"""
import html
import re
import time
import uuid

import streamlit as st

st.set_page_config(page_title="JomA+ · SPM Question Bank", page_icon="📘", layout="wide", initial_sidebar_state="collapsed")

import jobs  # noqa: E402
import question_bank  # noqa: E402
import textbooks  # noqa: E402
from syllabus import CHAPTERS, FORMS, PAPERS, SUBJECTS, objective_label, written_label  # noqa: E402

LANGUAGES = ["English", "Bahasa Melayu"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]
DIFF_LABELS = {"Easy": "🟢 Easy", "Medium": "🟡 Medium", "Hard": "🔴 Hard"}
COUNTS = [1, 3, 5, 10, 20]
# Subject -> (icon, short name, colour 1, colour 2)
STYLE = {
    "Bahasa Melayu": ("📝", "Bahasa Melayu", "#e11d48", "#fb7185"),
    "English": ("🔤", "English", "#0284c7", "#38bdf8"),
    "Sejarah": ("🏛️", "Sejarah", "#b45309", "#f59e0b"),
    "Pendidikan Islam": ("🕌", "Pend. Islam", "#047857", "#10b981"),
    "Pendidikan Moral": ("🤝", "Pend. Moral", "#6d28d9", "#a78bfa"),
    "Mathematics (Matematik)": ("➗", "Mathematics", "#ea580c", "#fb923c"),
    "Additional Mathematics (Matematik Tambahan)": ("📐", "Add Maths", "#dc2626", "#f87171"),
    "Physics (Fizik)": ("⚛️", "Physics", "#4338ca", "#818cf8"),
    "Chemistry (Kimia)": ("🧪", "Chemistry", "#0f766e", "#2dd4bf"),
    "Biology (Biologi)": ("🧬", "Biology", "#15803d", "#4ade80"),
    "Science (Sains)": ("🔬", "Science", "#0e7490", "#22d3ee"),
    "Prinsip Perakaunan (Accounting)": ("📊", "Accounting", "#334155", "#94a3b8"),
    "Ekonomi (Economics)": ("💹", "Ekonomi", "#4d7c0f", "#a3e635"),
    "Perniagaan (Business)": ("💼", "Perniagaan", "#a21caf", "#e879f9"),
    "Geografi (Geography)": ("🌏", "Geografi", "#115e59", "#5eead4"),
    "Sains Komputer (Computer Science)": ("💻", "Sains Komputer", "#1d4ed8", "#60a5fa"),
}
TIPS = [
    "💡 Read the command word first: 'Nyatakan / State' needs a short fact, 'Terangkan / Explain' needs a reason.",
    "💡 For MCQs, cross out the options you know are wrong before choosing.",
    "💡 Show your working in calculations. You can still earn method marks if the final answer is wrong.",
    "💡 Match the number of points to the marks: a [3 marks] part usually needs 3 separate points.",
    "💡 Got one wrong? Read why each option is wrong. That is where most of the learning happens.",
    "💡 Use the textbook's exact terms and definitions. Examiners look for key words.",
]


def style_of(subject: str):
    return STYLE.get(subject, ("📘", subject, "#4f46e5", "#818cf8"))


# ---------- look and feel ----------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root { --ink:#1e1b4b; --muted:#6b6b8f; --line:#e7e4f8; --c1:#4f46e5; --c2:#818cf8; }
.stApp {
  background:
    radial-gradient(900px 520px at -5% -10%, rgba(129,140,248,.30), transparent 60%),
    radial-gradient(800px 480px at 105% 0%, rgba(244,114,182,.22), transparent 55%),
    radial-gradient(900px 600px at 50% 115%, rgba(45,212,191,.18), transparent 60%),
    #f6f5ff;
}
header[data-testid="stHeader"] { background:transparent; }
.block-container { padding-top:1.1rem; max-width:1280px; }

/* header */
.hero { position:relative; overflow:hidden; border-radius:26px; padding:26px 30px; color:#fff; margin-bottom:6px;
        background:linear-gradient(120deg,#3730a3,#6d28d9,#c026d3,#f59e0b); background-size:300% 300%;
        animation:heroShift 16s ease infinite; box-shadow:0 18px 40px rgba(67,56,202,.28); }
@keyframes heroShift { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
.hero::after { content:""; position:absolute; inset:0; pointer-events:none;
               background:radial-gradient(520px 260px at 82% 0%, rgba(255,255,255,.25), transparent 60%); }
.hero .row { position:relative; z-index:1; display:flex; gap:18px; align-items:center; }
.hero .logo { width:66px; height:66px; flex:none; border-radius:20px; display:grid; place-items:center; font-size:34px;
              background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.35); }
.hero .kicker { font-size:.72rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; opacity:.85; }
.hero h1 { font-family:'Outfit',sans-serif; font-size:2.15rem; font-weight:800; margin:2px 0 4px; padding:0; color:#fff;
           line-height:1.08; letter-spacing:-.01em; }
.hero p { margin:0; opacity:.93; font-size:1rem; }
.hero .stats { display:flex; flex-wrap:wrap; gap:8px; margin-top:14px; }
.hero .stats span { padding:6px 12px; border-radius:999px; font-size:.8rem; font-weight:700;
                    background:rgba(255,255,255,.17); border:1px solid rgba(255,255,255,.3); }
.floaters span { position:absolute; z-index:0; font-size:34px; opacity:.38; animation:floaty 7s ease-in-out infinite; }
.floaters span:nth-child(1) { right:4%; top:14%; }
.floaters span:nth-child(2) { right:12%; bottom:12%; animation-delay:1.2s; }
.floaters span:nth-child(3) { right:20%; top:12%; animation-delay:2.4s; }
.floaters span:nth-child(4) { right:24%; bottom:30%; animation-delay:3.6s; font-size:28px; }
.floaters span:nth-child(5) { right:9%; bottom:46%; animation-delay:4.8s; font-size:26px; }
@media (max-width:1100px) { .floaters { display:none; } }
@keyframes floaty { 0%,100% { transform:translateY(0) rotate(0); } 50% { transform:translateY(-12px) rotate(9deg); } }

/* builder card (left column) */
.st-key-builder { background:rgba(255,255,255,.9); border:1px solid var(--line); border-radius:24px;
                  box-shadow:0 14px 36px rgba(30,27,75,.09); padding:20px 18px 14px; position:relative; overflow:hidden; }
.st-key-builder::before { content:""; position:absolute; left:0; right:0; top:0; height:6px;
                          background:linear-gradient(90deg,#6366f1,#a855f7,#ec4899,#f59e0b); }
.btitle { font-family:'Outfit',sans-serif; font-size:1.35rem; font-weight:800; color:var(--ink); }
.bsub { color:var(--muted); font-size:.88rem; margin-top:2px; }
.stepline { display:flex; align-items:center; gap:10px; font-weight:800; color:var(--ink); margin:6px 0 -4px; font-size:.95rem; }
.stepline .num { width:26px; height:26px; border-radius:50%; display:grid; place-items:center; font-size:.8rem; color:#fff;
                 background:linear-gradient(135deg,#6366f1,#a855f7); box-shadow:0 4px 10px rgba(99,102,241,.35); }
.subject-chip { display:flex; align-items:center; gap:10px; padding:10px 12px; border-radius:16px; color:#fff; font-weight:800;
                background:linear-gradient(135deg,var(--c1),var(--c2)); box-shadow:0 8px 18px rgba(30,27,75,.15); }
.subject-chip .ico { font-size:22px; }
.subject-chip small { display:block; font-weight:600; opacity:.9; font-size:.75rem; }

/* main buttons */
.st-key-go button, [class*="st-key-again_"] button, [class*="st-key-submit_"] button {
  background:linear-gradient(135deg,#4f46e5,#9333ea 55%,#db2777) !important; border:0 !important; color:#fff !important;
  font-weight:800 !important; border-radius:16px !important; min-height:3.1rem;
  box-shadow:0 12px 24px rgba(99,70,229,.33); transition:transform .12s, box-shadow .2s; }
.st-key-go button p, [class*="st-key-again_"] button p, [class*="st-key-submit_"] button p { font-size:1.02rem; font-weight:800; color:#fff; }
.st-key-go button:hover, [class*="st-key-again_"] button:hover, [class*="st-key-submit_"] button:hover {
  transform:translateY(-2px); box-shadow:0 16px 30px rgba(99,70,229,.45); }
.st-key-go button:disabled { opacity:.55; transform:none; }

/* subject tiles */
[class*="st-key-tile_"] button { border:0 !important; color:#fff !important; min-height:84px; border-radius:18px !important;
  transition:transform .15s, box-shadow .2s; }
[class*="st-key-tile_"] button p { color:#fff; font-weight:800; font-size:.95rem; white-space:normal !important;
  overflow:visible !important; text-overflow:clip !important; line-height:1.25; }
[class*="st-key-tile_"] button div { overflow:visible !important; }
[class*="st-key-tile_"] button:hover { transform:translateY(-3px) scale(1.02); }
.sec-title { font-family:'Outfit',sans-serif; font-weight:800; font-size:1.2rem; color:var(--ink); margin:10px 0 2px; }
.sec-sub { color:var(--muted); font-size:.9rem; margin-bottom:6px; }

/* how it works */
.steps { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:14px; margin-top:6px; }
.steps .s { background:rgba(255,255,255,.9); border:1px solid var(--line); border-radius:20px; padding:16px;
            box-shadow:0 8px 20px rgba(30,27,75,.06); }
.steps .ico { width:44px; height:44px; border-radius:14px; display:grid; place-items:center; font-size:22px; color:#fff;
              background:linear-gradient(135deg,var(--a),var(--b)); }
.steps b { display:block; margin:10px 0 2px; color:var(--ink); }
.steps span { color:var(--muted); font-size:.88rem; }
.s1 { --a:#6366f1; --b:#a855f7; } .s2 { --a:#ec4899; --b:#f97316; } .s3 { --a:#10b981; --b:#06b6d4; }

/* results */
.rhead { display:flex; gap:18px; align-items:center; padding:20px 22px; border-radius:24px; background:#fff;
         border:1px solid var(--line); box-shadow:0 14px 36px rgba(30,27,75,.09); position:relative; overflow:hidden; }
.rhead::before { content:""; position:absolute; left:0; top:0; bottom:0; width:8px; background:linear-gradient(180deg,var(--c1),var(--c2)); }
.rhead .big { width:58px; height:58px; flex:none; border-radius:18px; display:grid; place-items:center; font-size:30px;
              background:linear-gradient(135deg,var(--c1),var(--c2)); box-shadow:0 8px 18px rgba(30,27,75,.18); }
.rhead .main { flex:1; min-width:0; }
.eyebrow { font-size:.72rem; font-weight:800; letter-spacing:.08em; text-transform:uppercase; color:var(--c1); }
.rtitle { font-family:'Outfit',sans-serif; font-size:1.35rem; font-weight:800; margin:2px 0 8px; color:var(--ink); }
.chip { display:inline-block; padding:4px 11px; margin:0 6px 6px 0; border-radius:999px; font-size:.75rem; font-weight:700;
        background:#f1f0fb; color:#5b5b80; white-space:nowrap; }
.chip.book { background:#f1ecff; color:#6d28d9; } .chip.ok { background:#e6f7ee; color:#15803d; }
.chip.fixed { background:#fff4dd; color:#b45309; } .chip.warn { background:#fdecec; color:#dc2626; }
.chip.lv-knowledge { background:#e0f2fe; color:#0369a1; } .chip.lv-understanding { background:#ecfccb; color:#4d7c0f; }
.chip.lv-application { background:#fef3c7; color:#b45309; } .chip.lv-hots { background:#fce7f3; color:#be185d; }
.ring { position:relative; width:104px; height:104px; flex:none; border-radius:50%;
        background:conic-gradient(var(--rc) var(--p), #eeedf8 0); box-shadow:0 8px 20px rgba(30,27,75,.10); }
.ring::before { content:""; position:absolute; inset:11px; border-radius:50%; background:#fff; }
.ring .txt { position:absolute; inset:0; z-index:1; display:grid; place-content:center; text-align:center; line-height:1.15; }
.ring .txt b { font-family:'Outfit',sans-serif; font-size:1.45rem; font-weight:800; color:var(--ink); }
.ring .txt span { font-size:.72rem; color:var(--muted); font-weight:700; }
.pbar { margin:12px 2px 4px; }
.pbar .lbl { display:flex; justify-content:space-between; font-size:.82rem; color:var(--muted); font-weight:700; margin-bottom:6px; }
.pbar .track { height:12px; border-radius:999px; background:#ebe9fb; overflow:hidden; }
.pbar .fill { height:100%; border-radius:999px; background:linear-gradient(90deg,var(--c1),var(--c2)); transition:width .5s ease; }
.pbar .fill.w0 { width:0; }

[class*="st-key-q_"] { background:#fff; border:1px solid var(--line); border-radius:22px; padding:18px 18px 14px 22px;
  box-shadow:0 10px 26px rgba(30,27,75,.07); position:relative; overflow:hidden; animation:rise .35s ease both; }
[class*="st-key-q_"]::before { content:""; position:absolute; left:0; top:0; bottom:0; width:6px;
  background:linear-gradient(180deg,var(--c1),var(--c2)); }
@keyframes rise { from { opacity:0; transform:translateY(10px); } to { opacity:1; transform:none; } }
.qnum { display:inline-grid; place-items:center; width:34px; height:34px; border-radius:11px; margin-right:8px; color:#fff;
        font-family:'Outfit',sans-serif; font-weight:800; vertical-align:middle;
        background:linear-gradient(135deg,var(--c1),var(--c2)); box-shadow:0 6px 14px rgba(30,27,75,.18); }
.q-text { white-space:pre-wrap; font-size:1.04rem; font-weight:600; line-height:1.6; margin:10px 0 4px; color:var(--ink);
          overflow-wrap:anywhere; }

[class*="st-key-opts_"] button { justify-content:flex-start !important; text-align:left !important; background:#fff !important;
  border:1.5px solid var(--line) !important; border-radius:14px !important; min-height:3rem; padding:.5rem .8rem !important;
  transition:transform .15s, border-color .15s, background .15s; }
[class*="st-key-opts_"] button > div, [class*="st-key-opts_"] button [data-testid="stMarkdownContainer"] {
  width:100%; justify-content:flex-start !important; text-align:left !important; }
[class*="st-key-opts_"] button p { text-align:left !important; margin:0; color:var(--ink); font-weight:500; }
[class*="st-key-opts_"] button strong { display:inline-grid; place-items:center; width:30px; height:30px; margin-right:10px;
  border-radius:10px; color:#fff; font-weight:800; background:linear-gradient(135deg,var(--c1),var(--c2)); }
[class*="st-key-opts_"] button:hover { border-color:var(--c1) !important; background:#f7f5ff !important; transform:translateX(4px); }

.opt { display:flex; gap:10px; align-items:flex-start; padding:10px 12px; border:1.5px solid var(--line); border-radius:14px;
       margin-bottom:8px; background:#fff; }
.opt .letter { flex:none; width:30px; height:30px; border-radius:10px; display:grid; place-items:center; font-weight:800; background:#f1f0fb; }
.opt .txt { white-space:pre-wrap; padding-top:3px; overflow-wrap:anywhere; }
.opt.correct { border-color:#16a34a; background:#ebf9f0; } .opt.correct .letter { background:#16a34a; color:#fff; }
.opt.wrong { border-color:#dc2626; background:#fdeeee; } .opt.wrong .letter { background:#dc2626; color:#fff; }
.opt.dim { opacity:.5; }
.explain { white-space:pre-wrap; padding:14px 16px; border-radius:16px; background:#f8f8fe; border-left:5px solid var(--c1);
           margin-top:6px; overflow-wrap:anywhere; animation:rise .3s ease both; }
.explain.good { border-left-color:#16a34a; background:#f3fbf6; } .explain.bad { border-left-color:#dc2626; background:#fef6f6; }
.verdict { font-weight:800; margin-bottom:4px; white-space:normal; font-size:1.02rem; }
.verdict.good { color:#15803d; } .verdict.bad { color:#dc2626; }
.note { padding:10px 12px; border-radius:12px; margin-top:10px; white-space:pre-wrap; overflow-wrap:anywhere; }
.note.book { background:#f1ecff; color:#4c1d95; } .note.fix { background:#fff4dd; color:#7c4a03; }

.finish { text-align:center; padding:26px 20px; border-radius:24px; color:#fff; box-shadow:0 16px 36px rgba(30,27,75,.18);
          animation:rise .4s ease both; }
.finish.great { background:linear-gradient(135deg,#16a34a,#06b6d4); } .finish.good { background:linear-gradient(135deg,#4f46e5,#a855f7); }
.finish.ok { background:linear-gradient(135deg,#f59e0b,#ef4444); } .finish.low { background:linear-gradient(135deg,#64748b,#334155); }
.finish .big { font-size:3rem; } .finish h3 { font-family:'Outfit',sans-serif; margin:4px 0; color:#fff; font-size:1.5rem; }
.finish div.msg { opacity:.92; }

.answer-label { font-weight:800; color:var(--ink); margin-top:4px; }
.mark-top { display:flex; gap:18px; align-items:center; }
.mark-top .fb { flex:1; min-width:0; }
.lists { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; margin-top:12px; }
.lists .box { border-radius:16px; padding:12px 14px; }
.lists .good { background:#ebf9f0; } .lists .bad { background:#fff4dd; }
.lists h4 { margin:0 0 6px; font-size:.95rem; color:var(--ink); }
.mlist { margin:4px 0 0; padding-left:20px; }
.small { color:var(--muted); font-size:.82rem; }
[data-testid="stExpander"] details { border-radius:16px !important; background:rgba(255,255,255,.85); }

@media (max-width:640px) {
  .hero { padding:20px 18px; } .hero h1 { font-size:1.55rem; } .floaters { display:none; }
  .hero .logo { width:50px; height:50px; font-size:26px; }
  .rhead { flex-wrap:wrap; padding:18px 16px 18px 22px; } .rhead .big { display:none; }
  .rhead .main { flex:1 1 100%; } .ring { width:86px; height:86px; } .ring::before { inset:9px; }
  .mark-top { flex-direction:column; align-items:flex-start; }
}
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation:none !important; transition:none !important; } }
</style>
"""


def tile_css(selected: str) -> str:
    rules = []
    for i, subj in enumerate(SUBJECTS):
        _, _, c1, c2 = style_of(subj)
        ring = (f"box-shadow:0 0 0 3px #fff, 0 0 0 6px {c1}, 0 12px 24px {c1}55 !important;"
                if subj == selected else f"box-shadow:0 8px 18px {c1}44;")
        rules.append(f".st-key-tile_{i} button {{ background:linear-gradient(135deg,{c1},{c2}) !important; {ring} }}")
    return "<style>" + "\n".join(rules) + "</style>"


def subject_vars(subject: str) -> str:
    _, _, c1, c2 = style_of(subject)
    return f"<style>:root {{ --c1:{c1}; --c2:{c2}; }}</style>"


_MD_SPECIAL = re.compile(r"([\\`*_{}\[\]()#+\-.!|$~<>])")


def md(text: str) -> str:
    """Escape question text for places that render Markdown (button labels, status lines)."""
    return _MD_SPECIAL.sub(r"\\\1", str(text)).replace("\n", "  \n")


def esc(text) -> str:
    return html.escape(str(text))


def chip(text: str, cls: str = "") -> str:
    return f'<span class="chip {cls}">{esc(text)}</span>'


def level_cls(level: str) -> str:
    low = level.lower()
    for key, words in [("hots", ("hots", "kbat")), ("knowledge", ("knowledge", "pengetahuan")),
                       ("understanding", ("understanding", "kefahaman")), ("application", ("application", "aplikasi"))]:
        if any(w in low for w in words):
            return "lv-" + key
    return ""


def pages_text(pages) -> str:
    if not pages:
        return ""
    p = sorted(pages)
    consecutive = all(b == a + 1 for a, b in zip(p, p[1:]))
    return "p. " + (str(p[0]) if len(p) == 1 else f"{p[0]}–{p[-1]}" if consecutive else ", ".join(map(str, p)))


def ring_html(value: int, total: int, label: str) -> str:
    """Score ring drawn with a CSS conic gradient (no SVG, which the page would strip out)."""
    frac = value / total if total else 0
    color = "#16a34a" if frac >= .8 else "#7c3aed" if frac >= .5 else "#f59e0b" if frac > 0 else "#c7c5e8"
    return (f'<div class="ring" data-score="{value}/{total}" style="--p:{frac * 360:.1f}deg;--rc:{color}">'
            f'<div class="txt"><b>{round(frac * 100)}%</b><span>{esc(label)}</span></div></div>')


def hero():
    st.html('<div class="hero"><div class="floaters"><span>📚</span><span>🧪</span><span>📐</span><span>🌏</span>'
            '<span>✏️</span></div><div class="row"><div class="logo">📘</div><div>'
            '<div class="kicker">SPM Question Bank · KSSM Form 4 &amp; 5</div><h1>JomA+</h1>'
            "<p>Pre-generated SPM-style questions with instant feedback. <b>Jom berlatih!</b></p>"
            '<div class="stats"><span>📚 16 subjects</span><span>🎯 Objective questions</span>'
            "<span>✍️ Written answers &amp; schemes</span><span>⚡ Instant offline bank</span></div>"
            "</div></div></div>")


# ---------- local loading helpers ----------

def _check_pages(item: dict, page_range) -> None:
    start, end = page_range
    pages = item.get("source_pages") or []
    item["page_warning"] = not pages or any(p < start or p > end for p in pages)


def _load_mcq(ctx, count, check):
    truncated, page_range = ctx.pop("_truncated", False), ctx.pop("_range", None)
    out = question_bank.make_mcq_set(count, check=check, **ctx)
    if page_range:
        for q in out["questions"]:
            _check_pages(q, page_range)
    return {**out, "truncated": truncated, "textbook": bool(page_range), "checked": check}


def _load_subjective(ctx, check):
    truncated, page_range = ctx.pop("_truncated", False), ctx.pop("_range", None)
    q = question_bank.generate_subjective(**ctx)
    changes = [] if check else None
    supported = bool(q.get("source_pages")) if page_range else None
    if page_range:
        _check_pages(q, page_range)
    return {**q, "changes": changes, "textbook_supported": supported, "checked": check,
            "textbook": bool(page_range), "truncated": truncated}


# ---------- the builder (left column) ----------

def _pick_subject(subject: str) -> None:
    st.session_state.subject = subject


def _section_changed():
    pdf, i = st.session_state.get("pdf"), st.session_state.get("pdf_section", 0)
    if pdf and i:
        sec = pdf["sections"][i - 1]
        st.session_state.page_from, st.session_state.page_to = sec["start"], sec["end"]


def step(n: int, title: str) -> None:
    st.html(f'<div class="stepline"><span class="num">{n}</span>{esc(title)}</div>')


def textbook_picker() -> dict | None:
    up = st.file_uploader("Your textbook PDF", type=["pdf"],
                          help="Download your KSSM textbook with your DELIMa account. The file is only kept in "
                               "memory while you use the app. It is never saved or shared.")
    if not up:
        st.caption("📖 Local questions will be matched to the pages you choose, showing relevant page numbers.")
        return None
    pdf = st.session_state.get("pdf")
    if not pdf or pdf["id"] != up.file_id:
        try:
            with st.spinner("Reading the PDF..."):
                reader = textbooks.open_pdf_bytes(up.getvalue())
                pdf = {"id": up.file_id, "name": up.name, "reader": reader, "pages": len(reader.pages),
                       "sections": textbooks.sections_of(reader)}
        except textbooks.TextbookError as e:
            st.error(str(e))
            return None
        st.session_state.pdf = pdf
        st.session_state.pdf_section = 0
        st.session_state.page_from, st.session_state.page_to = 1, min(pdf["pages"], 10)
    labels = ["Choose pages myself"] + [f"{s['title']} (p. {s['start']}–{s['end']})" for s in pdf["sections"]]
    st.selectbox("Chapter in the PDF", range(len(labels)), format_func=lambda i: labels[i], key="pdf_section",
                 on_change=_section_changed,
                 help=None if pdf["sections"] else "This PDF has no chapter bookmarks, so enter the pages yourself.")
    c1, c2 = st.columns(2)
    start = c1.number_input("From page", min_value=1, max_value=pdf["pages"], step=1, key="page_from")
    end = c2.number_input("To page", min_value=1, max_value=pdf["pages"], step=1, key="page_to")
    st.caption(f"{pdf['pages']} pages · use the page numbers your PDF viewer shows")
    return {"pdf": pdf, "start": int(start), "end": int(end)}


def builder() -> dict:
    with st.container(key="builder"):
        st.html('<div class="btitle">🛠️ Build your practice</div>'
                '<div class="bsub">Choose what to revise from the pre-generated KSSM question bank.</div>')
        step(1, "Subject and chapter")
        subject = st.selectbox("Subject", SUBJECTS, key="subject", label_visibility="collapsed",
                               format_func=lambda s: f"{style_of(s)[0]}  {s}")
        icon, short, c1, c2 = style_of(subject)
        form = st.segmented_control("Form", FORMS, default=FORMS[0], key="form") or FORMS[0]
        st.html(f'<div class="subject-chip" style="--c1:{c1};--c2:{c2}"><span class="ico">{icon}</span>'
                f"<div>{esc(short)}<small>{esc(form)} · KSSM</small></div></div>")
        # One chapter box per subject and form, so a chapter from another subject can never be selected.
        chapter = st.selectbox("Chapter", [""] + CHAPTERS[subject][form], format_func=lambda c: c or "Any chapter (mixed)",
                               key=f"chapter|{subject}|{form}")
        step(2, "Question style")
        mode_label = st.segmented_control("Question type", ["🎯 Objective", "✍️ Subjective"],
                                          default="🎯 Objective", key="mode") or "🎯 Objective"
        mode = "mcq" if "Objective" in mode_label else "subjective"
        count = 5
        if mode == "mcq" and PAPERS.get(subject, ("", ""))[0] is None:
            st.caption(f"ℹ️ SPM {short} has no objective questions. These are extra practice on the same "
                       f"content. Choose ✍️ Subjective for {written_label(subject)}-style questions.")
        if mode == "mcq":
            count = st.segmented_control("How many questions?", COUNTS, default=5, key="count") or 5
        difficulty = st.segmented_control("Difficulty", DIFFICULTIES, default="Medium", key="difficulty",
                                          format_func=DIFF_LABELS.get) or "Medium"
        language = st.segmented_control("Language", LANGUAGES, default="English", key="language") or "English"
        step(3, "Questions based on")
        source = st.segmented_control("Questions based on", ["🎓 Syllabus", "📖 My textbook"], default="🎓 Syllabus",
                                      key="source", label_visibility="collapsed") or "🎓 Syllabus"
        book = textbook_picker() if "textbook" in source.lower() else None
        with st.expander("⚙️ More options"):
            topic = st.text_input("Focus on a subtopic (optional)", max_chars=150, key="topic",
                                  placeholder="e.g. Newton's Second Law, Rumusan, Malayan Union")
        label = (f"✨ Load {count} question{'s' if count > 1 else ''}" if mode == "mcq"
                 else "✨ Load a subjective question")
        go = st.button(label, type="primary", width="stretch", key="go")
        st.caption("⚡ Instant · loaded from local question bank")
    return {"subject": subject, "form": form, "chapter": chapter, "topic": topic.strip()[:150], "mode": mode,
            "count": count, "difficulty": difficulty, "language": language, "book": book, "check": True, "go": go}


# ---------- loading questions ----------

def start_generation(s: dict) -> None:
    t0 = time.time()
    ctx = {"subject": s["subject"], "form": s["form"], "chapter": s["chapter"],
           "topic": s["topic"], "language": s["language"], "difficulty": s["difficulty"],
           "source_text": None, "source_label": ""}
    book = s["book"]
    if book:
        try:
            with st.spinner("Reading the chosen pages..."):
                text, truncated = textbooks.text_of(book["pdf"]["reader"], book["start"], book["end"])
        except textbooks.TextbookError as e:
            st.session_state.error = str(e)
            return
        ctx.update(source_text=text, source_label=f"{book['pdf']['name']}, PDF pages {book['start']}-{book['end']}",
                   _truncated=truncated, _range=(book["start"], book["end"]))
    shown = {k: v for k, v in s.items() if k not in ("go", "book")}
    shown["book_label"] = f"{book['pdf']['name']} · p. {book['start']}–{book['end']}" if book else ""
    try:
        data = _load_mcq(ctx, s["count"], s["check"]) if s["mode"] == "mcq" else _load_subjective(ctx, s["check"])
    except Exception as e:  # noqa: BLE001
        st.session_state.update(result=None, mark=None, error=jobs.friendly_error(e))
        return
    st.session_state.update(
        mark=None, error=None,
        result={"kind": s["mode"], "data": data, "settings": shown,
                "rid": uuid.uuid4().hex[:12], "secs": time.time() - t0})


# ---------- results (right column) ----------

def result_head(kind: str, s: dict, d: dict, ring: str) -> None:
    icon = style_of(s["subject"])[0]
    chips = chip(DIFF_LABELS.get(s["difficulty"], s["difficulty"])) + chip(f"🗣️ {s['language']}")
    chips += chip(f"📖 {s['book_label']}", "book") if s.get("book_label") else chip("🎓 KSSM syllabus")
    chips += chip("📚 Local question bank", "ok")
    st.html(f'<div class="rhead"><div class="big">{icon}</div><div class="main">'
            f'<div class="eyebrow">{esc(kind)} · {esc(s["form"])} · {esc(s["subject"])}</div>'
            f'<div class="rtitle">{esc(s["chapter"] or "Mixed chapters")}</div>{chips}</div>{ring}</div>')


def notices(d: dict, what: str) -> None:
    if d.get("truncated"):
        st.warning("The chosen pages had more text than could be indexed at once, so only the first part was used.")
    for e in d.get("errors") or []:
        st.warning(e)
    if d.get("changes"):
        with st.expander(f"🛠 Notes for the {what}"):
            st.html('<ul class="mlist">' + "".join(f"<li>{esc(c)}</li>" for c in d["changes"]) + "</ul>")


def _answer(rid: str, i: int, letter: str) -> None:
    st.session_state.setdefault("answers", {}).setdefault(rid, {}).setdefault(i, letter)


def show_mcq(res: dict) -> None:
    d, s, rid = res["data"], res["settings"], res["rid"]
    qs = d["questions"]
    answers = st.session_state.setdefault("answers", {}).setdefault(rid, {})
    correct = sum(answers.get(i) == q["answer"] for i, q in enumerate(qs))
    result_head(f"Objective · {objective_label(s['subject'])}", s, d, ring_html(correct, len(qs), f"{correct}/{len(qs)} correct"))
    pct = round(len(answers) / max(1, len(qs)) * 100)
    st.html(f'<div class="pbar"><div class="lbl"><span>{len(answers)} of {len(qs)} answered</span>'
            f'<span>{correct} correct</span></div><div class="track"><div class="fill" style="width:{pct}%"></div>'
            f"</div></div>")
    notices(d, "questions")
    for i, q in enumerate(qs):
        with st.container(key=f"q_{rid}_{i}"):
            top = f'<span class="qnum">{i + 1}</span>'
            if q.get("level"):
                top += chip(q["level"], level_cls(q["level"]))
            if d.get("textbook"):
                if q.get("source_pages"):
                    top += chip(f"📖 Textbook {pages_text(q['source_pages'])}", "book")
                if q.get("page_warning"):
                    top += chip("⚠️ Page not in your chosen pages", "warn")
            if q.get("check") == "ok":
                top += chip("✓ Verified", "ok")
            st.html(top + f'<div class="q-text">{esc(q["question"])}</div>')
            chosen = answers.get(i)
            if chosen is None:
                with st.container(key=f"opts_{rid}_{i}"):
                    for k in "ABCD":
                        st.button(f"**{k}** {md(q['options'][k])}", key=f"{rid}_{i}_{k}", width="stretch",
                                  on_click=_answer, args=(rid, i, k))
                continue
            opts = ""
            for k in "ABCD":
                cls = "correct" if k == q["answer"] else "wrong" if k == chosen else "dim"
                mark = " ✓" if k == q["answer"] else " ✗" if k == chosen else ""
                opts += (f'<div class="opt {cls}"><span class="letter">{k}</span>'
                         f'<span class="txt">{esc(q["options"][k])}{mark}</span></div>')
            right = chosen == q["answer"]
            verdict = "🎉 Correct! Well done." if right else f"💡 Not quite. The answer is {q['answer']}."
            extra = ""
            if q.get("textbook_point"):
                where = f" ({pages_text(q['source_pages'])})" if q.get("source_pages") else ""
                extra += f'<div class="note book">📖 From your textbook{esc(where)}: {esc(q["textbook_point"])}</div>'
            st.html(opts + f'<div class="explain {"good" if right else "bad"}"><div class="verdict {"good" if right else "bad"}">'
                    f'{esc(verdict)}</div>{esc(q["explanation"])}{extra}</div>')
    if len(answers) == len(qs) and qs:
        pct = round(correct / len(qs) * 100)
        cls, emoji, title, msg = (("great", "🏆", "Cemerlang! Excellent work", "You are ready for this chapter. Try a harder set next.")
                                  if pct >= 80 else
                                  ("good", "👍", "Good job", "Read the explanations for the ones you missed, then try another set.")
                                  if pct >= 60 else
                                  ("ok", "💪", "Keep going", "Revise this chapter in your textbook, then try again.")
                                  if pct >= 40 else
                                  ("low", "📚", "Time to revise", "Go through the explanations carefully. Every mistake now is one less in SPM."))
        st.html(f'<div class="finish {cls}"><div class="big">{emoji}</div><h3>{esc(title)}: {correct}/{len(qs)} ({pct}%)</h3>'
                f'<div class="msg">{esc(msg)}</div></div>')
        if st.button("✨ Load another set", type="primary", width="stretch", key=f"again_{rid}"):
            st.session_state.regen = True
            st.rerun()
        if not st.session_state.get(f"cheered_{rid}") and pct >= 80:
            st.session_state[f"cheered_{rid}"] = True
            st.balloons()


def show_subjective(res: dict) -> None:
    d, s, rid = res["data"], res["settings"], res["rid"]
    mark = st.session_state.get("mark")
    mark = mark if mark and mark["rid"] == rid else None
    score = mark["data"]["score"] if mark else 0
    result_head(f"Subjective · {written_label(s['subject'])}", s, d,
                ring_html(score, d["total_marks"], f"{score}/{d['total_marks']} marks" if mark else f"{d['total_marks']} marks"))
    notices(d, "question or marking scheme")
    with st.container(key=f"q_{rid}_s"):
        top = chip(f"📝 {d['total_marks']} marks")
        if d.get("textbook"):
            if d.get("source_pages"):
                top += chip(f"📖 Textbook {pages_text(d['source_pages'])}", "book")
            if d.get("page_warning"):
                top += chip("⚠️ Page not in your chosen pages", "warn")
        if d.get("checked"):
            top += chip("✓ Verified", "ok")
        st.html(top + f'<div class="q-text">{esc(d["question"])}</div>')
        if mark:
            st.html(f'<div class="answer-label">Your answer</div><div class="explain">{esc(mark["answer"])}</div>')
        else:
            answer = st.text_area("✍️ Your answer", key=f"ans_{rid}", height=260, max_chars=10000,
                                  placeholder="Write your answer here, labelled by part:\n(a) ...\n(b) ...")
            words = len(answer.split())
            st.caption(f"{words} word{'s' if words != 1 else ''} · Tip: match the number of points to the marks")
            if st.button("📤 Submit for marking", type="primary", key=f"submit_{rid}", width="stretch"):
                if not answer.strip():
                    st.warning("Write your answer first.")
                else:
                    t0 = time.time()
                    result = question_bank.mark_subjective(
                        s["subject"], s["form"], s["language"], d, answer.strip()[:10000]
                    )
                    st.session_state.mark = {
                        "rid": rid, "data": result, "answer": answer.strip(), "secs": time.time() - t0
                    }
                    st.rerun()
    if mark:
        show_mark(mark, d)


def show_mark(mark: dict, q: dict) -> None:
    m = mark["data"]
    with st.container(key=f"q_{mark['rid']}_m"):
        parts = "".join(chip(p) for p in m.get("part_scores") or [])
        got = "".join(f"<li>{esc(p)}</li>" for p in m["points_earned"]) or "<li>–</li>"
        missed = "".join(f"<li>{esc(p)}</li>" for p in m["points_missed"]) or "<li>–</li>"
        ring = ring_html(m["score"], m["total_marks"], f"{m['score']}/{m['total_marks']}")
        st.html(f'<div class="mark-top">{ring}'
                f'<div class="fb"><div class="eyebrow">Examiner\'s feedback</div><div class="q-text">{esc(m["feedback"])}</div>'
                f"</div></div><div>{parts}</div>"
                f'<div class="lists"><div class="box good"><h4>✓ Points you got</h4><ul class="mlist">{got}</ul></div>'
                f'<div class="box bad"><h4>✗ Points you missed</h4><ul class="mlist">{missed}</ul></div></div>')
        with st.expander("📋 Marking scheme"):
            st.html('<ul class="mlist">' + "".join(f"<li>{esc(p)}</li>" for p in q.get("marking_scheme", [])) + "</ul>")
        with st.expander("⭐ Model answer"):
            st.html(f'<div class="q-text">{esc(q.get("model_answer", ""))}</div>')


def landing(selected: str) -> None:
    st.html('<div class="sec-title">👆 Tap a subject to start</div>'
            '<div class="sec-sub">Then press <b>Load</b> in the builder. You can change everything else there too.</div>')
    st.markdown(tile_css(selected), unsafe_allow_html=True)
    cols = st.columns(4)
    for i, subj in enumerate(SUBJECTS):
        icon, short, _, _ = style_of(subj)
        cols[i % 4].button(f"{icon}  {short}", key=f"tile_{i}", width="stretch", on_click=_pick_subject, args=(subj,))
    st.html('<div class="sec-title">✨ How it works</div><div class="steps">'
            '<div class="s s1"><div class="ico">🛠️</div><b>1. Build</b><span>Pick a subject, chapter and '
            "difficulty, or match against your own textbook PDF.</span></div>"
            '<div class="s s2"><div class="ico">🎯</div><b>2. Practise</b><span>Answer objective questions with instant '
            "feedback, or write a full answer to a written question.</span></div>"
            '<div class="s s3"><div class="ico">🏆</div><b>3. Improve</b><span>Every option is explained, and your '
            "written answers are checked against an SPM marking scheme.</span></div></div>")


# ---------- page ----------

PHONE_RESULTS_FIRST = """<style>@media (max-width:640px) {
  .st-key-layout [data-testid="stColumn"]:nth-of-type(2), .st-key-layout [data-testid="column"]:nth-of-type(2) { order:-1; }
}</style>"""


def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    hero()
    layout = st.container(key="layout")
    left, right = layout.columns([0.4, 0.6], gap="large")
    with left:
        s = builder()
    if st.session_state.pop("regen", False):
        s["go"] = True
    res = st.session_state.get("result")
    st.markdown(subject_vars(res["settings"]["subject"] if res else s["subject"]), unsafe_allow_html=True)
    if res or s["go"]:
        st.markdown(PHONE_RESULTS_FIRST, unsafe_allow_html=True)  # on phones, show questions above the builder
    with right:
        if s["go"]:
            start_generation(s)
        if st.session_state.get("error"):
            st.error(st.session_state.error)
        res = st.session_state.get("result")
        if res:
            show_mcq(res) if res["kind"] == "mcq" else show_subjective(res)
        else:
            landing(s["subject"])
    st.caption("Pre-generated SPM KSSM practice questions. Check anything that looks unclear with your "
               "teacher or textbook.")


main()
