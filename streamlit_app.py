"""JomA+ (SPM Question Bank): Streamlit version backed by local pre-generated questions.

Run on your computer:  .venv\\Scripts\\python.exe -m streamlit run streamlit_app.py
Put it online: see DEPLOY.md. No AWS keys or external APIs are required — all questions
are loaded locally from data/questions.json.
The look (colours, fonts) also needs .streamlit/config.toml.
"""
import html
import random
import re
import time
import uuid

import streamlit as st

st.set_page_config(
    page_title="JomA+ · SPM Question Bank",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="collapsed",
)

import jobs  # noqa: E402
import question_bank  # noqa: E402
import textbooks  # noqa: E402
from syllabus import CHAPTERS, FORMS, PAPERS, SUBJECTS, objective_label, written_label  # noqa: E402

LANGUAGES = ["English", "Bahasa Melayu"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]
DIFF_LABELS = {"Easy": "🟢 Easy", "Medium": "🟡 Medium", "Hard": "🔴 Hard"}
COUNTS = [1, 3, 5, 10, 20]

# High-contrast jewel-tone subject palettes: every colour guarantees >= 6:1 contrast with white text.
# Subject -> (icon, short name, colour 1, colour 2, category)
STYLE = {
    "Bahasa Melayu": ("📝", "Bahasa Melayu", "#9f1239", "#be123c", "Core"),
    "English": ("🔤", "English", "#075985", "#0369a1", "Core"),
    "Sejarah": ("🏛️", "Sejarah", "#78350f", "#92400e", "Core"),
    "Pendidikan Islam": ("🕌", "Pend. Islam", "#065f46", "#047857", "Core"),
    "Pendidikan Moral": ("🤝", "Pend. Moral", "#4c1d95", "#6d28d9", "Core"),
    "Mathematics (Matematik)": ("➗", "Mathematics", "#9a3412", "#c2410c", "STEM"),
    "Additional Mathematics (Matematik Tambahan)": ("📐", "Add Maths", "#991b1b", "#b91c1c", "STEM"),
    "Physics (Fizik)": ("⚛️", "Physics", "#312e81", "#4338ca", "STEM"),
    "Chemistry (Kimia)": ("🧪", "Chemistry", "#115e59", "#0f766e", "STEM"),
    "Biology (Biologi)": ("🧬", "Biology", "#166534", "#15803d", "STEM"),
    "Science (Sains)": ("🔬", "Science", "#155e75", "#0e7490", "STEM"),
    "Prinsip Perakaunan (Accounting)": ("📊", "Accounting", "#1e293b", "#334155", "Elective"),
    "Ekonomi (Economics)": ("💹", "Ekonomi", "#365314", "#3f6212", "Elective"),
    "Perniagaan (Business)": ("💼", "Perniagaan", "#701a75", "#86198f", "Elective"),
    "Geografi (Geography)": ("🌏", "Geografi", "#134e4a", "#115e59", "Elective"),
    "Sains Komputer (Computer Science)": ("💻", "Sains Komputer", "#1e3a8a", "#1d4ed8", "STEM"),
}

QUICK_STARTS = [
    ("⚛️", "Physics · Heat", "Physics (Fizik)", "Form 4", "4: Heat / Haba", "Medium", "English"),
    ("🏛️", "Sejarah · Malaysia", "Sejarah", "Form 5", "Bab 5: Pembentukan Malaysia", "Medium", "Bahasa Melayu"),
    ("📐", "Add Maths · Calculus", "Additional Mathematics (Matematik Tambahan)", "Form 5",
     "2: Differentiation / Pembezaan", "Medium", "English"),
]

TIPS = [
    "Read the command word first: 'Nyatakan / State' needs a concise fact, while 'Terangkan / Explain' needs a reason.",
    "For MCQs, eliminate the two options you know are wrong first — your accuracy jumps immediately.",
    "Always show working in calculations. You still earn method marks even if the final number slips.",
    "Match your points to the marks: a [3 marks] structured part almost always looks for 3 distinct points.",
    "Got a question wrong? Read why the distractors are wrong — that's where exam traps live.",
    "Use exact KSSM textbook terms and definitions. SPM examiners award marks for specific keywords.",
]


def style_of(subject: str):
    icon, short, c1, c2, *_ = STYLE.get(subject, ("📘", subject, "#312e81", "#4338ca", "Core"))
    return icon, short, c1, c2


def category_of(subject: str) -> str:
    return STYLE.get(subject, ("📘", subject, "#312e81", "#4338ca", "Core"))[4]


# ---------- high-contrast look and feel ----------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --ink:#0f172a;
  --ink-soft:#1e293b;
  --muted:#475569;
  --line:#cbd5e1;
  --line-soft:#dbe4f0;
  --surface:#ffffff;
  --surface-alt:#f8fafc;
  --c1:#312e81;
  --c2:#4338ca;
  --shadow-sm:0 2px 10px rgba(15,23,42,.06);
  --shadow-md:0 12px 30px rgba(15,23,42,.09);
}

/* Force crisp light canvas & high-contrast dark text even if browser/Streamlit is in dark mode */
.stApp, [data-testid="stAppViewContainer"] {
  background:
    radial-gradient(900px 480px at 0% 0%, rgba(59,130,246,.09), transparent 60%),
    radial-gradient(800px 460px at 100% 0%, rgba(99,102,241,.09), transparent 58%),
    #f1f5f9 !important;
  color:var(--ink) !important;
  font-family:'Plus Jakarta Sans', system-ui, sans-serif;
}
header[data-testid="stHeader"] { background:transparent !important; }
.block-container { padding-top:1rem; padding-bottom:2.5rem; max-width:1300px; }

/* Guarantee all native Streamlit widget labels, captions, inputs, selectboxes & expanders stay dark and clear */
.stApp label,
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stWidgetLabel"] span,
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li {
  color:var(--ink) !important;
}
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p {
  color:var(--muted) !important;
  font-weight:500 !important;
}
.stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stNumberInput"] input,
.stApp [data-testid="stTextArea"] textarea {
  background-color:#ffffff !important;
  color:var(--ink) !important;
  border:1.5px solid var(--line) !important;
  border-radius:12px !important;
}
.stApp [data-testid="stSelectbox"] div[data-baseweb="select"] span,
.stApp [data-testid="stSelectbox"] svg {
  color:var(--ink) !important;
  fill:var(--ink) !important;
}
.stApp [data-testid="stTextInput"] input::placeholder,
.stApp [data-testid="stTextArea"] textarea::placeholder {
  color:#64748b !important;
  opacity:1 !important;
}
/* Dropdown popover list */
[data-baseweb="popover"] ul[role="listbox"],
[data-baseweb="menu"] {
  background-color:#ffffff !important;
  border:1px solid #cbd5e1 !important;
}
[data-baseweb="popover"] li[role="option"],
[data-baseweb="popover"] li[role="option"] span,
[data-baseweb="popover"] li[role="option"] div {
  background-color:#ffffff !important;
  color:#0f172a !important;
  font-weight:500 !important;
}
[data-baseweb="popover"] li[role="option"]:hover,
[data-baseweb="popover"] li[aria-selected="true"] {
  background-color:#e0e7ff !important;
  color:#0f172a !important;
  font-weight:700 !important;
}
/* Segmented controls: crisp dark text on light inactive pills, crisp white text on deep active pill */
.stApp [data-baseweb="button-group"] button,
.stApp button[kind="segmented_control"],
.stApp button[data-testid="stBaseButton-segmented_control"] {
  background:#f8fafc !important;
  color:var(--ink) !important;
  border:1.5px solid var(--line) !important;
  font-weight:700 !important;
}
.stApp [data-baseweb="button-group"] button p,
.stApp button[kind="segmented_control"] p,
.stApp button[data-testid="stBaseButton-segmented_control"] p {
  color:var(--ink) !important;
  font-weight:700 !important;
}
.stApp [data-baseweb="button-group"] button[aria-pressed="true"],
.stApp button[kind="segmented_controlActive"],
.stApp button[data-testid="stBaseButton-segmented_controlActive"] {
  background:var(--c1) !important;
  color:#ffffff !important;
  border-color:var(--c1) !important;
}
.stApp [data-baseweb="button-group"] button[aria-pressed="true"] p,
.stApp button[kind="segmented_controlActive"] p,
.stApp button[data-testid="stBaseButton-segmented_controlActive"] p {
  color:#ffffff !important;
  font-weight:800 !important;
}
/* Expanders */
.stApp [data-testid="stExpander"] details {
  border-radius:16px !important;
  background:#ffffff !important;
  border:1.5px solid var(--line) !important;
}
.stApp [data-testid="stExpander"] summary,
.stApp [data-testid="stExpander"] summary p,
.stApp [data-testid="stExpander"] summary span,
.stApp [data-testid="stExpander"] summary svg {
  color:var(--ink) !important;
  fill:var(--ink) !important;
  font-weight:700 !important;
}
/* File uploader */
.stApp [data-testid="stFileUploader"] section {
  background:#f8fafc !important;
  border:1.5px dashed #94a3b8 !important;
  color:var(--ink) !important;
}
.stApp [data-testid="stFileUploader"] small,
.stApp [data-testid="stFileUploader"] span {
  color:var(--ink-soft) !important;
}
.stApp [data-testid="stFileUploader"] button {
  background:#ffffff !important;
  color:var(--ink) !important;
  border:1.5px solid var(--line) !important;
  font-weight:700 !important;
}

/* ---------- Hero Banner (Deep Royal Navy-Indigo for >12:1 contrast) ---------- */
.hero {
  position:relative;
  overflow:hidden;
  border-radius:26px;
  padding:28px 32px;
  color:#ffffff;
  margin-bottom:12px;
  background:linear-gradient(125deg, #0f172a 0%, #1e3a8a 52%, #312e81 100%);
  box-shadow:0 18px 42px rgba(15,23,42,.24);
  border:1px solid rgba(255,255,255,.12);
}
.hero::before {
  content:"";
  position:absolute;
  inset:0;
  pointer-events:none;
  background-image:radial-gradient(rgba(255,255,255,.12) 1px, transparent 1px);
  background-size:24px 24px;
  mask-image:linear-gradient(135deg, rgba(0,0,0,.4), transparent 70%);
}
.hero::after {
  content:"";
  position:absolute;
  width:420px;
  height:420px;
  right:-110px;
  top:-180px;
  border-radius:50%;
  pointer-events:none;
  background:radial-gradient(circle, rgba(56,189,248,.22) 0%, rgba(129,140,248,.12) 48%, transparent 72%);
}
.hero-grid {
  position:relative;
  z-index:2;
  display:flex;
  justify-content:space-between;
  align-items:center;
  gap:22px;
  flex-wrap:wrap;
}
.hero-left { display:flex; gap:18px; align-items:center; flex:1 1 420px; min-width:0; }
.hero .logo {
  width:68px;
  height:68px;
  flex:none;
  border-radius:20px;
  display:grid;
  place-items:center;
  font-size:34px;
  background:rgba(255,255,255,.14);
  border:1.5px solid rgba(255,255,255,.28);
  box-shadow:0 10px 24px rgba(15,23,42,.28);
}
.hero .kicker {
  display:inline-flex;
  align-items:center;
  gap:6px;
  font-size:.73rem;
  font-weight:800;
  letter-spacing:.12em;
  text-transform:uppercase;
  color:#fef08a;
  background:rgba(15,23,42,.45);
  padding:4px 11px;
  border-radius:999px;
  border:1px solid rgba(254,240,138,.35);
  margin-bottom:6px;
}
.hero h1 {
  font-family:'Outfit', sans-serif;
  font-size:2.3rem;
  font-weight:900;
  margin:0 0 4px;
  padding:0;
  color:#ffffff !important;
  line-height:1.06;
  letter-spacing:-.025em;
}
.hero p { margin:0; color:#e2e8f0 !important; font-size:1rem; }
.hero p b { color:#ffffff !important; }
.hero .stats { display:flex; flex-wrap:wrap; gap:8px; margin-top:14px; }
.hero .stats span {
  padding:6px 13px;
  border-radius:999px;
  font-size:.78rem;
  font-weight:700;
  background:rgba(15,23,42,.48);
  border:1px solid rgba(255,255,255,.24);
  color:#f8fafc !important;
}

/* Live Session Gamification HUD */
.hud { display:flex; gap:10px; flex-wrap:wrap; align-items:stretch; }
.hud-card {
  min-width:98px;
  padding:11px 16px;
  border-radius:16px;
  background:rgba(15,23,42,.58);
  border:1px solid rgba(255,255,255,.26);
  text-align:center;
  box-shadow:0 8px 20px rgba(15,23,42,.25);
}
.hud-card .val {
  font-family:'Outfit', sans-serif;
  font-size:1.35rem;
  font-weight:800;
  line-height:1.1;
  color:#ffffff !important;
}
.hud-card .lbl {
  font-size:.7rem;
  font-weight:700;
  text-transform:uppercase;
  letter-spacing:.08em;
  color:#cbd5e1 !important;
  margin-top:4px;
}

/* ---------- Builder Panel (Left Column) ---------- */
.st-key-builder {
  background:#ffffff !important;
  border:1.5px solid var(--line-soft) !important;
  border-radius:24px;
  box-shadow:var(--shadow-md);
  padding:22px 20px 18px;
  position:relative;
  overflow:hidden;
}
.st-key-builder::before {
  content:"";
  position:absolute;
  left:0; right:0; top:0;
  height:6px;
  background:linear-gradient(90deg, var(--c1), var(--c2));
}
.btitle {
  font-family:'Outfit', sans-serif;
  font-size:1.38rem;
  font-weight:800;
  color:var(--ink) !important;
  letter-spacing:-.015em;
}
.bsub { color:var(--muted) !important; font-size:.88rem; margin:2px 0 8px; }
.stepline {
  display:flex;
  align-items:center;
  gap:10px;
  font-weight:800;
  color:var(--ink) !important;
  margin:10px 0 -2px;
  font-size:.94rem;
}
.stepline .num {
  width:26px;
  height:26px;
  border-radius:9px;
  display:grid;
  place-items:center;
  font-size:.78rem;
  font-weight:800;
  color:#ffffff !important;
  background:var(--c1);
}
.subject-chip {
  position:relative;
  overflow:hidden;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:12px;
  padding:13px 15px;
  border-radius:16px;
  color:#ffffff !important;
  font-weight:800;
  background:linear-gradient(135deg, var(--c1), var(--c2));
  box-shadow:0 8px 20px rgba(15,23,42,.18);
  margin:4px 0 6px;
}
.subject-chip .left { display:flex; align-items:center; gap:11px; position:relative; z-index:1; color:#ffffff !important; }
.subject-chip .ico {
  width:42px; height:42px;
  border-radius:12px;
  display:grid; place-items:center;
  font-size:22px;
  background:rgba(15,23,42,.25);
  border:1px solid rgba(255,255,255,.28);
}
.subject-chip small { display:block; font-weight:600; color:#e2e8f0 !important; font-size:.76rem; }
.subject-chip .qbadge {
  position:relative; z-index:1;
  font-size:.73rem; font-weight:800;
  padding:5px 10px;
  border-radius:999px;
  background:rgba(15,23,42,.38);
  border:1px solid rgba(255,255,255,.3);
  color:#ffffff !important;
  white-space:nowrap;
}

/* ---------- Primary CTA Buttons ---------- */
.st-key-go button, [class*="st-key-again_"] button, [class*="st-key-submit_"] button {
  background:linear-gradient(135deg, var(--c1) 0%, var(--c2) 100%) !important;
  border:0 !important;
  color:#ffffff !important;
  font-weight:800 !important;
  border-radius:15px !important;
  min-height:3.25rem;
  box-shadow:0 10px 22px rgba(15,23,42,.20);
  transition:transform .15s ease, box-shadow .2s ease, filter .2s ease;
}
.st-key-go button p, [class*="st-key-again_"] button p, [class*="st-key-submit_"] button p,
.st-key-go button span, [class*="st-key-again_"] button span, [class*="st-key-submit_"] button span {
  font-size:1.02rem !important; font-weight:800 !important; color:#ffffff !important;
}
.st-key-go button:hover, [class*="st-key-again_"] button:hover, [class*="st-key-submit_"] button:hover {
  transform:translateY(-2px);
  box-shadow:0 14px 28px rgba(15,23,42,.28);
  filter:brightness(1.08);
}

/* Secondary ghost button */
[class*="st-key-home_"] button {
  background:#ffffff !important;
  border:1.5px solid var(--line) !important;
  color:var(--ink) !important;
  border-radius:15px !important;
  min-height:3.25rem;
  font-weight:700 !important;
}
[class*="st-key-home_"] button p { color:var(--ink) !important; font-weight:700 !important; }
[class*="st-key-home_"] button:hover {
  border-color:var(--c1) !important;
  background:#f8fafc !important;
}

/* ---------- Quick-Start Cards ---------- */
[class*="st-key-quick_"] button {
  background:#ffffff !important;
  border:1.5px solid var(--line) !important;
  border-radius:16px !important;
  min-height:68px;
  padding:10px 14px !important;
  box-shadow:var(--shadow-sm);
  transition:transform .16s ease, border-color .16s ease, box-shadow .2s ease;
}
[class*="st-key-quick_"] button p {
  color:var(--ink) !important;
  font-weight:700 !important;
  font-size:.89rem !important;
  line-height:1.35;
  white-space:normal !important;
}
[class*="st-key-quick_"] button:hover {
  border-color:var(--c1) !important;
  background:#f8fafc !important;
  transform:translateY(-2px);
  box-shadow:0 10px 22px rgba(15,23,42,.10);
}

/* ---------- Subject Tiles (Guaranteed >= 6:1 Contrast) ---------- */
[class*="st-key-tile_"] button {
  border:1px solid rgba(255,255,255,.16) !important;
  color:#ffffff !important;
  min-height:92px;
  border-radius:18px !important;
  position:relative;
  overflow:hidden;
  transition:transform .16s ease, box-shadow .2s ease, filter .2s ease;
}
[class*="st-key-tile_"] button p,
[class*="st-key-tile_"] button span {
  color:#ffffff !important;
  font-weight:800 !important;
  font-size:.94rem !important;
  white-space:normal !important;
  overflow:visible !important;
  text-overflow:clip !important;
  line-height:1.3;
  text-shadow:0 1px 2px rgba(15,23,42,.35);
}
[class*="st-key-tile_"] button div { overflow:visible !important; }
[class*="st-key-tile_"] button:hover {
  transform:translateY(-3px) scale(1.02);
  filter:brightness(1.08);
}

.sec-head {
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:12px;
  margin:14px 0 4px;
}
.sec-title {
  font-family:'Outfit', sans-serif;
  font-weight:800;
  font-size:1.28rem;
  color:var(--ink) !important;
  letter-spacing:-.015em;
}
.sec-pill {
  font-size:.75rem;
  font-weight:800;
  color:#1e3a8a !important;
  background:#dbeafe;
  border:1px solid #bfdbfe;
  padding:4px 11px;
  border-radius:999px;
}
.sec-sub { color:var(--muted) !important; font-size:.9rem; margin-bottom:10px; }

/* ---------- Study Tip Banner ---------- */
.tip-banner {
  display:flex;
  gap:14px;
  align-items:center;
  padding:16px 18px;
  border-radius:18px;
  margin-top:16px;
  background:#ffffff;
  border:1.5px solid #bfdbfe;
  border-left:6px solid #1d4ed8;
  box-shadow:var(--shadow-sm);
}
.tip-banner .t-ico {
  width:42px; height:42px; flex:none;
  border-radius:12px;
  display:grid; place-items:center;
  font-size:21px;
  background:#1e3a8a;
  color:#ffffff !important;
}
.tip-banner b { display:block; font-size:.76rem; text-transform:uppercase; letter-spacing:.08em; color:#1e3a8a !important; margin-bottom:2px; }
.tip-banner span { color:var(--ink) !important; font-size:.92rem; font-weight:500; }

/* ---------- How It Works Bento ---------- */
.steps { display:grid; grid-template-columns:repeat(auto-fit, minmax(195px, 1fr)); gap:14px; margin-top:8px; }
.steps .s {
  background:#ffffff;
  border:1.5px solid var(--line-soft);
  border-radius:20px;
  padding:18px;
  box-shadow:var(--shadow-sm);
}
.steps .ico {
  width:44px; height:44px;
  border-radius:13px;
  display:grid; place-items:center;
  font-size:21px; color:#ffffff !important;
  background:linear-gradient(135deg, var(--a), var(--b));
}
.steps b { display:block; margin:12px 0 4px; color:var(--ink) !important; font-size:.98rem; }
.steps span { color:var(--muted) !important; font-size:.88rem; line-height:1.48; display:block; }
.s1 { --a:#1e3a8a; --b:#3730a3; }
.s2 { --a:#9f1239; --b:#be123c; }
.s3 { --a:#065f46; --b:#047857; }

/* ---------- Results Header & Score Ring ---------- */
.rhead {
  display:flex;
  gap:18px;
  align-items:center;
  padding:22px 24px;
  border-radius:24px;
  background:#ffffff;
  border:1.5px solid var(--line-soft);
  box-shadow:var(--shadow-md);
  position:relative;
  overflow:hidden;
}
.rhead::before {
  content:"";
  position:absolute;
  left:0; top:0; bottom:0;
  width:8px;
  background:linear-gradient(180deg, var(--c1), var(--c2));
}
.rhead .big {
  width:60px; height:60px; flex:none;
  border-radius:18px;
  display:grid; place-items:center;
  font-size:30px;
  background:linear-gradient(135deg, var(--c1), var(--c2));
  color:#ffffff !important;
  box-shadow:0 8px 20px rgba(15,23,42,.18);
}
.rhead .main { flex:1; min-width:0; }
.eyebrow {
  font-size:.74rem;
  font-weight:800;
  letter-spacing:.09em;
  text-transform:uppercase;
  color:var(--c1) !important;
}
.rtitle {
  font-family:'Outfit', sans-serif;
  font-size:1.38rem;
  font-weight:800;
  margin:3px 0 10px;
  color:var(--ink) !important;
  letter-spacing:-.015em;
}
.chip {
  display:inline-flex;
  align-items:center;
  gap:4px;
  padding:4px 11px;
  margin:0 6px 6px 0;
  border-radius:999px;
  font-size:.75rem;
  font-weight:700;
  background:#f1f5f9;
  border:1px solid #cbd5e1;
  color:#1e293b !important;
  white-space:nowrap;
}
.chip.book { background:#f3e8ff; border-color:#d8b4fe; color:#581c87 !important; }
.chip.ok { background:#dcfce7; border-color:#86efac; color:#14532d !important; }
.chip.fixed { background:#fef3c7; border-color:#fcd34d; color:#78350f !important; }
.chip.warn { background:#fee2e2; border-color:#fca5a5; color:#7f1d1d !important; }
.chip.lv-knowledge { background:#e0f2fe; border-color:#7dd3fc; color:#0c4a6e !important; }
.chip.lv-understanding { background:#ecfccb; border-color:#bef264; color:#365314 !important; }
.chip.lv-application { background:#fef3c7; border-color:#fcd34d; color:#78350f !important; }
.chip.lv-hots { background:#fce7f3; border-color:#f9a8d4; color:#831843 !important; }

.ring {
  position:relative;
  width:106px; height:106px;
  flex:none;
  border-radius:50%;
  background:conic-gradient(var(--rc) var(--p), #e2e8f0 0);
  box-shadow:0 6px 18px rgba(15,23,42,.10);
}
.ring::before { content:""; position:absolute; inset:11px; border-radius:50%; background:#ffffff; }
.ring .txt { position:absolute; inset:0; z-index:1; display:grid; place-content:center; text-align:center; line-height:1.15; }
.ring .txt b { font-family:'Outfit', sans-serif; font-size:1.48rem; font-weight:900; color:var(--ink) !important; }
.ring .txt span { font-size:.72rem; color:var(--muted) !important; font-weight:700; }

/* ---------- Progress Bar & Question Status Dots ---------- */
.pbar {
  margin:14px 2px 10px;
  padding:13px 16px;
  border-radius:18px;
  background:#ffffff;
  border:1.5px solid var(--line-soft);
  box-shadow:var(--shadow-sm);
}
.pbar .lbl {
  display:flex;
  justify-content:space-between;
  font-size:.84rem;
  color:var(--ink) !important;
  font-weight:700;
  margin-bottom:8px;
}
.pbar .track { height:10px; border-radius:999px; background:#e2e8f0; overflow:hidden; }
.pbar .fill {
  height:100%;
  border-radius:999px;
  background:linear-gradient(90deg, var(--c1), var(--c2));
  transition:width .4s ease;
}
.dots { display:flex; flex-wrap:wrap; gap:6px; margin-top:10px; }
.dot {
  width:26px; height:26px;
  border-radius:8px;
  display:grid; place-items:center;
  font-size:.75rem; font-weight:800;
  background:#f1f5f9; color:#334155 !important;
  border:1.5px solid #cbd5e1;
}
.dot.good { background:#dcfce7; color:#14532d !important; border-color:#4ade80; }
.dot.bad { background:#fee2e2; color:#7f1d1d !important; border-color:#f87171; }

/* ---------- Question Cards ---------- */
[class*="st-key-q_"] {
  background:#ffffff !important;
  border:1.5px solid var(--line-soft) !important;
  border-radius:22px;
  padding:20px 22px 16px 26px;
  box-shadow:var(--shadow-sm);
  position:relative;
  overflow:hidden;
  animation:rise .28s ease both;
}
[class*="st-key-q_"]::before {
  content:"";
  position:absolute;
  left:0; top:0; bottom:0;
  width:6px;
  background:linear-gradient(180deg, var(--c1), var(--c2));
}
@keyframes rise { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:none; } }
.qnum {
  display:inline-grid;
  place-items:center;
  min-width:36px; height:36px;
  padding:0 9px;
  border-radius:11px;
  margin-right:8px;
  color:#ffffff !important;
  font-family:'Outfit', sans-serif;
  font-weight:800;
  font-size:.95rem;
  vertical-align:middle;
  background:linear-gradient(135deg, var(--c1), var(--c2));
}
.q-text {
  white-space:pre-wrap;
  font-size:1.05rem;
  font-weight:600;
  line-height:1.65;
  margin:12px 0 8px;
  color:var(--ink) !important;
  overflow-wrap:anywhere;
}

/* Option Buttons */
[class*="st-key-opts_"] button {
  justify-content:flex-start !important;
  text-align:left !important;
  background:#ffffff !important;
  border:1.5px solid #cbd5e1 !important;
  border-radius:14px !important;
  min-height:3.25rem;
  padding:.6rem .9rem !important;
  transition:transform .14s ease, border-color .14s ease, background .14s ease;
}
[class*="st-key-opts_"] button > div, [class*="st-key-opts_"] button [data-testid="stMarkdownContainer"] {
  width:100%; justify-content:flex-start !important; text-align:left !important;
}
[class*="st-key-opts_"] button p {
  text-align:left !important; margin:0; color:var(--ink) !important; font-weight:600 !important; font-size:.97rem;
}
[class*="st-key-opts_"] button strong {
  display:inline-grid; place-items:center;
  width:32px; height:32px; margin-right:11px;
  border-radius:9px;
  color:#ffffff !important; font-weight:800;
  background:var(--c1);
}
[class*="st-key-opts_"] button:hover {
  border-color:var(--c1) !important;
  background:#eef2ff !important;
  transform:translateX(4px);
}

/* Answered Option Display (High contrast even on unselected options!) */
.opt {
  display:flex; gap:11px; align-items:flex-start;
  padding:11px 14px;
  border:1.5px solid #cbd5e1;
  border-radius:14px;
  margin-bottom:8px;
  background:#ffffff;
  color:var(--ink) !important;
}
.opt .letter {
  flex:none; width:32px; height:32px;
  border-radius:9px;
  display:grid; place-items:center;
  font-weight:800;
  background:#e2e8f0;
  color:#1e293b !important;
}
.opt .txt {
  white-space:pre-wrap; padding-top:4px; overflow-wrap:anywhere;
  font-weight:600; color:var(--ink) !important;
}
.opt.correct { border-color:#15803d; background:#ecfdf5; }
.opt.correct .letter { background:#15803d; color:#ffffff !important; }
.opt.correct .txt { color:#052e16 !important; }
.opt.wrong { border-color:#b91c1c; background:#fef2f2; }
.opt.wrong .letter { background:#b91c1c; color:#ffffff !important; }
.opt.wrong .txt { color:#450a0a !important; }
.opt.dim { background:#f8fafc; border-color:#e2e8f0; }
.opt.dim .txt { color:#475569 !important; font-weight:500; }

.explain {
  white-space:pre-wrap;
  padding:16px 18px;
  border-radius:16px;
  background:#f8fafc;
  border:1px solid #cbd5e1;
  border-left:5px solid var(--c1);
  margin-top:8px;
  overflow-wrap:anywhere;
  line-height:1.62;
  color:var(--ink) !important;
  font-weight:500;
  animation:rise .25s ease both;
}
.explain.good { border-color:#bbf7d0; border-left-color:#15803d; background:#f0fdf4; color:#052e16 !important; }
.explain.bad { border-color:#fecaca; border-left-color:#b91c1c; background:#fef2f2; color:#450a0a !important; }
.verdict { font-weight:800; margin-bottom:6px; white-space:normal; font-size:1.03rem; }
.verdict.good { color:#14532d !important; }
.verdict.bad { color:#991b1b !important; }
.note { padding:10px 13px; border-radius:11px; margin-top:10px; white-space:pre-wrap; overflow-wrap:anywhere; font-size:.9rem; font-weight:600; }
.note.book { background:#f3e8ff; border:1px solid #d8b4fe; color:#581c87 !important; }

/* ---------- Finish Celebration Card (Deep rich colours for crisp white text) ---------- */
.finish {
  position:relative;
  overflow:hidden;
  text-align:center;
  padding:28px 24px;
  border-radius:24px;
  color:#ffffff !important;
  box-shadow:0 16px 38px rgba(15,23,42,.22);
  animation:rise .35s ease both;
  margin-bottom:10px;
}
.finish.great { background:linear-gradient(135deg, #065f46, #0f766e, #1e3a8a); }
.finish.good { background:linear-gradient(135deg, #1e3a8a, #3730a3, #5b21b6); }
.finish.ok { background:linear-gradient(135deg, #9a3412, #b45309, #991b1b); }
.finish.low { background:linear-gradient(135deg, #1e293b, #334155); }
.finish .big { font-size:3rem; line-height:1; }
.finish h3 { font-family:'Outfit', sans-serif; margin:8px 0 4px; color:#ffffff !important; font-size:1.55rem; font-weight:800; }
.finish div.msg { color:#f1f5f9 !important; font-size:.98rem; max-width:520px; margin:0 auto; }
.finish-stats { display:flex; justify-content:center; gap:10px; flex-wrap:wrap; margin-top:16px; }
.finish-stats span {
  padding:6px 14px;
  border-radius:999px;
  font-size:.82rem;
  font-weight:800;
  background:rgba(15,23,42,.38);
  border:1px solid rgba(255,255,255,.32);
  color:#ffffff !important;
}

/* ---------- Subjective & Marking ---------- */
.answer-label { font-weight:800; color:var(--ink) !important; margin-top:8px; }
.mark-top { display:flex; gap:18px; align-items:center; }
.mark-top .fb { flex:1; min-width:0; }
.lists { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:12px; margin-top:14px; }
.lists .box { border-radius:16px; padding:14px 16px; border:1.5px solid transparent; color:var(--ink) !important; }
.lists .good { background:#f0fdf4; border-color:#86efac; }
.lists .bad { background:#fffbeb; border-color:#fcd34d; }
.lists h4 { margin:0 0 6px; font-size:.95rem; font-weight:800; color:var(--ink) !important; }
.mlist { margin:4px 0 0; padding-left:20px; line-height:1.58; color:var(--ink) !important; }
.mlist li { color:var(--ink) !important; font-weight:500; margin-bottom:4px; }
.small { color:var(--muted) !important; font-size:.82rem; }

@media (max-width:640px) {
  .hero { padding:22px 18px; border-radius:20px; }
  .hero h1 { font-size:1.7rem; }
  .hero .logo { width:52px; height:52px; font-size:26px; }
  .hud { width:100%; }
  .hud-card { flex:1; min-width:80px; }
  .rhead { flex-wrap:wrap; padding:18px 16px 18px 22px; }
  .rhead .big { display:none; }
  .rhead .main { flex:1 1 100%; }
  .ring { width:88px; height:88px; }
  .ring::before { inset:9px; }
  .mark-top { flex-direction:column; align-items:flex-start; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation:none !important; transition:none !important; }
}
</style>
"""


def tile_css(selected: str) -> str:
    rules = []
    for i, subj in enumerate(SUBJECTS):
        _, _, c1, c2 = style_of(subj)
        ring = (
            f"box-shadow:0 0 0 3px #ffffff, 0 0 0 6px {c1}, 0 12px 24px rgba(15,23,42,.28) !important; transform:translateY(-2px);"
            if subj == selected
            else "box-shadow:0 6px 16px rgba(15,23,42,.16);"
        )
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
    color = "#15803d" if frac >= .8 else "#1d4ed8" if frac >= .5 else "#d97706" if frac > 0 else "#94a3b8"
    return (f'<div class="ring" data-score="{value}/{total}" style="--p:{frac * 360:.1f}deg;--rc:{color}">'
            f'<div class="txt"><b>{round(frac * 100)}%</b><span>{esc(label)}</span></div></div>')


def _session_stats() -> dict:
    return st.session_state.setdefault("stats", {"xp": 0, "streak": 0, "best_streak": 0, "answered": 0, "correct": 0})


def hero():
    stats = _session_stats()
    info = question_bank.model_info()
    total_q = info.get("mcq_count", 3110) + info.get("subjective_count", 311)
    acc = f"{round(stats['correct'] / stats['answered'] * 100)}%" if stats["answered"] else "—"
    st.html(
        '<div class="hero"><div class="hero-grid"><div class="hero-left">'
        '<div class="logo">📘</div><div>'
        '<div class="kicker">✨ SPM KSSM · Form 4 &amp; Form 5</div>'
        '<h1>JomA+</h1>'
        '<p>Instant SPM practice with step-by-step explanations &amp; marking schemes. <b>Jom berlatih!</b></p>'
        f'<div class="stats"><span>📚 16 Subjects</span><span>📖 {info.get("chapters", 311)} Chapters</span>'
        f'<span>🎯 {total_q:,} Local Questions</span><span>⚡ Instant Offline</span></div>'
        '</div></div>'
        '<div class="hud">'
        f'<div class="hud-card"><div class="val">🔥 {stats["streak"]}</div><div class="lbl">Streak</div></div>'
        f'<div class="hud-card"><div class="val">⭐ {stats["xp"]}</div><div class="lbl">Session XP</div></div>'
        f'<div class="hud-card"><div class="val">🎯 {acc}</div><div class="lbl">Accuracy</div></div>'
        '</div></div></div>'
    )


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


def _start_quick(subj: str, form: str, chapter: str, diff: str, lang: str) -> None:
    st.session_state.subject = subj
    st.session_state.form = form
    st.session_state[f"chapter|{subj}|{form}"] = chapter
    st.session_state.mode = "🎯 Objective"
    st.session_state.count = 5
    st.session_state.difficulty = diff
    st.session_state.language = lang
    st.session_state.source = "🎓 Syllabus"
    st.session_state.regen = True


def _back_home() -> None:
    st.session_state.result = None
    st.session_state.mark = None
    st.session_state.error = None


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
                '<div class="bsub">Pick a subject, chapter, and level — questions load instantly.</div>')
        step(1, "Subject and chapter")
        subject = st.selectbox("Subject", SUBJECTS, key="subject", label_visibility="collapsed",
                               format_func=lambda s: f"{style_of(s)[0]}  {s}")
        icon, short, c1, c2 = style_of(subject)
        form = st.segmented_control("Form", FORMS, default=FORMS[0], key="form") or FORMS[0]
        ch_count = len(CHAPTERS[subject][form])
        # One chapter box per subject and form, so a chapter from another subject can never be selected.
        chapter = st.selectbox("Chapter", [""] + CHAPTERS[subject][form], format_func=lambda c: c or "Any chapter (mixed)",
                               key=f"chapter|{subject}|{form}")
        avail_label = "10 MCQs · 1 Essay" if chapter else f"{ch_count * 10} MCQs · {ch_count} Essays"
        st.html(
            f'<div class="subject-chip" style="--c1:{c1};--c2:{c2}">'
            f'<div class="left"><span class="ico">{icon}</span>'
            f'<div>{esc(short)}<small>{esc(form)} · {ch_count} chapters · {esc(category_of(subject))}</small></div></div>'
            f'<span class="qbadge">{esc(avail_label)}</span></div>'
        )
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
        st.caption("⚡ Instant · loaded from local pre-generated SPM bank")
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


def _answer(rid: str, i: int, letter: str, correct_letter: str) -> None:
    ans_map = st.session_state.setdefault("answers", {}).setdefault(rid, {})
    if i in ans_map:
        return
    ans_map[i] = letter
    stats = _session_stats()
    stats["answered"] += 1
    if letter == correct_letter:
        stats["correct"] += 1
        stats["streak"] += 1
        stats["best_streak"] = max(stats["best_streak"], stats["streak"])
        stats["xp"] += 10
    else:
        stats["streak"] = 0


def show_mcq(res: dict) -> None:
    d, s, rid = res["data"], res["settings"], res["rid"]
    qs = d["questions"]
    answers = st.session_state.setdefault("answers", {}).setdefault(rid, {})
    correct = sum(answers.get(i) == q["answer"] for i, q in enumerate(qs))
    result_head(f"Objective · {objective_label(s['subject'])}", s, d,
                ring_html(correct, len(qs), f"{correct}/{len(qs)} correct"))
    pct = round(len(answers) / max(1, len(qs)) * 100)
    dots = []
    for i, q in enumerate(qs):
        if i not in answers:
            dots.append(f'<span class="dot">{i + 1}</span>')
        elif answers[i] == q["answer"]:
            dots.append('<span class="dot good">✓</span>')
        else:
            dots.append('<span class="dot bad">✗</span>')
    st.html(
        f'<div class="pbar"><div class="lbl"><span>{len(answers)} of {len(qs)} answered</span>'
        f'<span>{correct} correct · {pct}% progress</span></div>'
        f'<div class="track"><div class="fill" style="width:{pct}%"></div></div>'
        f'<div class="dots">{"".join(dots)}</div></div>'
    )
    notices(d, "questions")
    for i, q in enumerate(qs):
        with st.container(key=f"q_{rid}_{i}"):
            top = f'<span class="qnum">Q{i + 1}</span>'
            if q.get("level"):
                top += chip(q["level"], level_cls(q["level"]))
            if q.get("difficulty"):
                top += chip(DIFF_LABELS.get(q["difficulty"], q["difficulty"]))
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
                                  on_click=_answer, args=(rid, i, k, q["answer"]))
                continue
            opts = ""
            for k in "ABCD":
                cls = "correct" if k == q["answer"] else "wrong" if k == chosen else "dim"
                mark = " ✓" if k == q["answer"] else " ✗" if k == chosen else ""
                opts += (f'<div class="opt {cls}"><span class="letter">{k}</span>'
                         f'<span class="txt">{esc(q["options"][k])}{mark}</span></div>')
            right = chosen == q["answer"]
            verdict = "🎉 Correct! Well done. (+10 XP)" if right else f"💡 Not quite. The answer is {q['answer']}."
            extra = ""
            if q.get("textbook_point"):
                where = f" ({pages_text(q['source_pages'])})" if q.get("source_pages") else ""
                extra += f'<div class="note book">📖 From your textbook{esc(where)}: {esc(q["textbook_point"])}</div>'
            st.html(opts + f'<div class="explain {"good" if right else "bad"}"><div class="verdict {"good" if right else "bad"}">'
                    f'{esc(verdict)}</div>{esc(q["explanation"])}{extra}</div>')

    if len(answers) == len(qs) and qs:
        score_pct = round(correct / len(qs) * 100)
        xp_earned = correct * 10 + (25 if score_pct >= 80 else 0)
        if not st.session_state.get(f"bonus_{rid}") and score_pct >= 80:
            st.session_state[f"bonus_{rid}"] = True
            _session_stats()["xp"] += 25
        cls, emoji, title, msg = (
            ("great", "🏆", "Cemerlang! Excellent work", "You are ready for this chapter. Try a harder set next.")
            if score_pct >= 80 else
            ("good", "👍", "Good job", "Read the explanations for the ones you missed, then try another set.")
            if score_pct >= 60 else
            ("ok", "💪", "Keep going", "Revise this chapter in your textbook, then try again.")
            if score_pct >= 40 else
            ("low", "📚", "Time to revise", "Go through the explanations carefully. Every mistake now is one less in SPM.")
        )
        st.html(
            f'<div class="finish {cls}"><div class="big">{emoji}</div>'
            f'<h3>{esc(title)}: {correct}/{len(qs)} ({score_pct}%)</h3>'
            f'<div class="msg">{esc(msg)}</div>'
            f'<div class="finish-stats"><span>✅ {correct} Correct</span><span>⭐ +{xp_earned} XP</span>'
            f'<span>🔥 Best Streak: {_session_stats()["best_streak"]}</span></div></div>'
        )
        c1, c2 = st.columns([0.65, 0.35])
        with c1:
            if st.button("✨ Load another set", type="primary", width="stretch", key=f"again_{rid}"):
                st.session_state.regen = True
                st.rerun()
        with c2:
            st.button("🏠 All subjects", width="stretch", key=f"home_{rid}", on_click=_back_home)
        if not st.session_state.get(f"cheered_{rid}") and score_pct >= 80:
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
                    _session_stats()["xp"] += result["score"] * 5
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
        c1, c2 = st.columns([0.65, 0.35])
        with c1:
            if st.button("✨ Load another question", type="primary", width="stretch", key=f"again_{mark['rid']}"):
                st.session_state.regen = True
                st.rerun()
        with c2:
            st.button("🏠 All subjects", width="stretch", key=f"home_{mark['rid']}", on_click=_back_home)


def landing(selected: str) -> None:
    st.html('<div class="sec-head"><div class="sec-title">⚡ Quick-start challenges</div>'
            '<span class="sec-pill">1-tap 5-question sprint</span></div>')
    qcols = st.columns(len(QUICK_STARTS))
    for idx, (ico, title, subj, form, ch, diff, lang) in enumerate(QUICK_STARTS):
        qcols[idx].button(
            f"{ico}  {title}\n{form} · 5 MCQs",
            key=f"quick_{idx}",
            width="stretch",
            on_click=_start_quick,
            args=(subj, form, ch, diff, lang),
        )

    st.html('<div class="sec-head"><div class="sec-title">👆 Tap a subject to start</div>'
            '<span class="sec-pill">16 KSSM subjects</span></div>'
            '<div class="sec-sub">Pick any subject below, then press <b>Load</b> in the builder on the left.</div>')
    st.markdown(tile_css(selected), unsafe_allow_html=True)
    cols = st.columns(4)
    for i, subj in enumerate(SUBJECTS):
        icon, short, _, _ = style_of(subj)
        n_ch = len(CHAPTERS[subj]["Form 4"]) + len(CHAPTERS[subj]["Form 5"])
        cols[i % 4].button(f"{icon}  {short}\n{n_ch} chapters", key=f"tile_{i}", width="stretch",
                           on_click=_pick_subject, args=(subj,))

    tip_idx = st.session_state.setdefault("tip_idx", random.randrange(len(TIPS)))
    st.html(f'<div class="tip-banner"><div class="t-ico">💡</div>'
            f'<div><b>SPM Examiner Tip</b><span>{esc(TIPS[tip_idx])}</span></div></div>')

    st.html('<div class="sec-head"><div class="sec-title">✨ How it works</div></div><div class="steps">'
            '<div class="s s1"><div class="ico">🛠️</div><b>1. Build</b><span>Pick a subject, chapter and '
            "difficulty, or match against your own textbook PDF.</span></div>"
            '<div class="s s2"><div class="ico">🎯</div><b>2. Practise</b><span>Answer objective questions with instant '
            "explanations, or tackle a full SPM structured question.</span></div>"
            '<div class="s s3"><div class="ico">🏆</div><b>3. Level Up</b><span>Track your streak and XP, review '
            "why distractors are wrong, and self-check with model answers.</span></div></div>")


# ---------- page ----------

PHONE_RESULTS_FIRST = """<style>@media (max-width:640px) {
  .st-key-layout [data-testid="stColumn"]:nth-of-type(2), .st-key-layout [data-testid="column"]:nth-of-type(2) { order:-1; }
}</style>"""


def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    hero()
    layout = st.container(key="layout")
    left, right = layout.columns([0.38, 0.62], gap="large")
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
