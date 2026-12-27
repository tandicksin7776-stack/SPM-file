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
from syllabus import CHAPTERS, FORMS, PAPERS, SUBJECTS, forms_of, objective_label, written_label  # noqa: E402

DIFFICULTIES = ["All", "Easy", "Medium", "Hard"]
DIFF_LABELS = {"All": "✨ Mixed", "Easy": "🟢 Easy", "Medium": "🟡 Medium", "Hard": "🔴 Hard"}
COUNTS = [1, 3, 5, 10, 20]

# Subject -> (icon, short name, accent colour, soft tint bg, category)
STYLE = {
    "Bahasa Melayu": ("📝", "Bahasa Melayu", "#e11d48", "#fff1f2", "Core"),
    "English": ("🔤", "English", "#0284c7", "#f0f9ff", "Core"),
    "Sejarah": ("🏛️", "Sejarah", "#d97706", "#fffbeb", "Core"),
    "Pendidikan Islam": ("🕌", "Pend. Islam", "#059669", "#ecfdf5", "Core"),
    "Pendidikan Moral": ("🤝", "Pend. Moral", "#7c3aed", "#f5f3ff", "Core"),
    "Mathematics (Matematik)": ("➗", "Mathematics", "#ea580c", "#fff7ed", "STEM"),
    "Additional Mathematics (Matematik Tambahan)": ("📐", "Add Maths", "#dc2626", "#fef2f2", "STEM"),
    "Physics (Fizik)": ("⚛️", "Physics", "#4f46e5", "#eef2ff", "STEM"),
    "Chemistry (Kimia)": ("🧪", "Chemistry", "#0d9488", "#f0fdfa", "STEM"),
    "Biology (Biologi)": ("🧬", "Biology", "#16a34a", "#f0fdf4", "STEM"),
    "Science (Sains)": ("🔬", "Science", "#0891b2", "#ecfeff", "STEM"),
    "Prinsip Perakaunan (Accounting)": ("📊", "Accounting", "#475569", "#f8fafc", "Elective"),
    "Ekonomi (Economics)": ("💹", "Ekonomi", "#65a30d", "#f7fee7", "Elective"),
    "Perniagaan (Business)": ("💼", "Perniagaan", "#c026d3", "#fdf4ff", "Elective"),
    "Geografi (Geography)": ("🌏", "Geografi", "#0f766e", "#f0fdfa", "Elective"),
    "Sains Komputer (Computer Science)": ("💻", "Sains Komputer", "#2563eb", "#eff6ff", "STEM"),
}

QUICK_STARTS = [
    ("⚛️", "Physics · Heat", "Physics (Fizik)", "Form 4", "4: Heat / Haba", "All"),
    ("🏛️", "Sejarah · Pembentukan Malaysia", "Sejarah", "Form 5", "Bab 5: Pembentukan Malaysia", "All"),
    ("➗", "Maths · Trigonometric Ratios", "Mathematics (Matematik)", "Form 3", "5: Trigonometric Ratios / Nisbah Trigonometri", "All"),
    ("🧪", "Science · Acids & Alkalis", "Science (Sains)", "Form 2", "6: Acids and Alkalis / Asid dan Alkali", "All"),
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
    icon, short, accent, tint, *_ = STYLE.get(subject, ("📘", subject, "#4f46e5", "#eef2ff", "Core"))
    return icon, short, accent, tint


def category_of(subject: str) -> str:
    return STYLE.get(subject, ("📘", subject, "#4f46e5", "#eef2ff", "Core"))[4]


# ---------- clean modern UI styling (100% light & dark-mode safe) ----------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --bg:#f8fafc;
  --surface:#ffffff;
  --surface-2:#f1f5f9;
  --ink:#0f172a;
  --ink-2:#334155;
  --muted:#64748b;
  --border:#e2e8f0;
  --border-strong:#cbd5e1;
  --accent:#4f46e5;
  --accent-dark:#3730a3;
  --accent-soft:#eef2ff;
  --subj:#4f46e5;
  --subj-tint:#eef2ff;
  --shadow-xs:0 1px 2px rgba(15,23,42,.04);
  --shadow-sm:0 4px 12px rgba(15,23,42,.05);
  --shadow-md:0 12px 28px rgba(15,23,42,.07);
}

/* Override Streamlit's root theme tokens so light UI never breaks even in Dark Mode */
.stApp, [data-testid="stAppViewContainer"] {
  --text-color:#0f172a;
  --background-color:#f8fafc;
  --secondary-background-color:#ffffff;
  background:
    radial-gradient(1000px 420px at 15% -10%, rgba(79,70,229,.08), transparent 60%),
    radial-gradient(800px 400px at 90% -8%, rgba(14,165,233,.07), transparent 55%),
    #f8fafc !important;
  color:#0f172a !important;
  font-family:'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
}
header[data-testid="stHeader"] { background:transparent !important; }
.block-container { padding-top:1.1rem; padding-bottom:2.5rem; max-width:1260px; }

/* Native Streamlit widget labels & captions (scoped to never clobber buttons!) */
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stWidgetLabel"] span,
.stApp [data-testid="stWidgetLabel"] label {
  color:#334155 !important;
  font-weight:600 !important;
  font-size:.86rem !important;
}
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p {
  color:#475569 !important;
  opacity:1 !important;
  font-size:.82rem !important;
}

/* Selectbox, text inputs, text areas — clean crisp white even in dark theme */
.stApp [data-testid="stSelectbox"] [data-baseweb="select"],
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div {
  background-color:#ffffff !important;
  color:#0f172a !important;
}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {
  border:1.5px solid #cbd5e1 !important;
  border-radius:12px !important;
  box-shadow:var(--shadow-xs) !important;
}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover {
  border-color:#94a3b8 !important;
}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] span,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] input,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] div {
  color:#0f172a !important;
}
.stApp [data-testid="stSelectbox"] svg { fill:#475569 !important; color:#475569 !important; }

/* Dropdown menu portal */
[data-baseweb="popover"] [data-baseweb="menu"],
[data-baseweb="popover"] ul[role="listbox"] {
  background-color:#ffffff !important;
  border:1px solid #cbd5e1 !important;
  border-radius:12px !important;
  box-shadow:0 12px 30px rgba(15,23,42,.12) !important;
}
[data-baseweb="popover"] li[role="option"],
[data-baseweb="popover"] li[role="option"] * {
  background-color:transparent !important;
  color:#0f172a !important;
}
[data-baseweb="popover"] li[role="option"]:hover,
[data-baseweb="popover"] li[aria-selected="true"] {
  background-color:#eef2ff !important;
}
[data-baseweb="popover"] li[aria-selected="true"] * {
  color:#3730a3 !important;
  font-weight:700 !important;
}

/* Text / number / textarea inputs */
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stNumberInput"] input,
.stApp [data-testid="stTextArea"] textarea {
  background-color:#ffffff !important;
  color:#0f172a !important;
  border:1.5px solid #cbd5e1 !important;
  border-radius:12px !important;
}
.stApp [data-testid="stTextInput"] div[data-baseweb="input"],
.stApp [data-testid="stNumberInput"] div[data-baseweb="input"],
.stApp [data-testid="stTextArea"] div[data-baseweb="textarea"] {
  background-color:#ffffff !important;
  border-color:#cbd5e1 !important;
  border-radius:12px !important;
}
.stApp [data-testid="stTextInput"] input::placeholder,
.stApp [data-testid="stTextArea"] textarea::placeholder {
  color:#94a3b8 !important;
}

/* Segmented Controls — cleanly override Streamlit dark-mode pill backgrounds & text */
.stApp [data-testid="stButtonGroup"] button,
.stApp [data-baseweb="button-group"] button {
  background-color:#f8fafc !important;
  color:#334155 !important;
  border:1.5px solid #cbd5e1 !important;
  border-radius:10px !important;
  font-weight:600 !important;
  transition:all .14s ease !important;
}
.stApp [data-testid="stButtonGroup"] button *,
.stApp [data-baseweb="button-group"] button * {
  color:#334155 !important;
}
.stApp [data-testid="stButtonGroup"] button:hover,
.stApp [data-baseweb="button-group"] button:hover {
  background-color:#eef2ff !important;
  border-color:#818cf8 !important;
}
.stApp [data-testid="stButtonGroup"] button[aria-pressed="true"],
.stApp [data-baseweb="button-group"] button[aria-pressed="true"],
.stApp [data-testid="stButtonGroup"] button[aria-checked="true"],
.stApp [data-baseweb="button-group"] button[aria-checked="true"],
.stApp [data-testid="stButtonGroup"] button[data-selected="true"],
.stApp [data-baseweb="button-group"] button[data-selected="true"],
.stApp [data-testid="stButtonGroup"] button[kind="segmented_controlActive"],
.stApp button[data-testid="stBaseButton-segmented_controlActive"] {
  background-color:#4f46e5 !important;
  border-color:#4f46e5 !important;
  color:#ffffff !important;
  box-shadow:0 2px 8px rgba(79,70,229,.25) !important;
}
.stApp [data-testid="stButtonGroup"] button[aria-pressed="true"] *,
.stApp [data-baseweb="button-group"] button[aria-pressed="true"] *,
.stApp [data-testid="stButtonGroup"] button[aria-checked="true"] *,
.stApp [data-baseweb="button-group"] button[aria-checked="true"] *,
.stApp [data-testid="stButtonGroup"] button[data-selected="true"] *,
.stApp [data-baseweb="button-group"] button[data-selected="true"] *,
.stApp [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] *,
.stApp button[data-testid="stBaseButton-segmented_controlActive"] * {
  color:#ffffff !important;
  font-weight:700 !important;
}

/* Expanders & File Uploader */
.stApp [data-testid="stExpander"] details {
  border-radius:14px !important;
  background:#ffffff !important;
  border:1.5px solid #e2e8f0 !important;
}
.stApp [data-testid="stExpander"] summary,
.stApp [data-testid="stExpander"] summary * {
  color:#0f172a !important;
  fill:#475569 !important;
  font-weight:600 !important;
}
.stApp [data-testid="stFileUploader"] section {
  background:#f8fafc !important;
  border:1.5px dashed #cbd5e1 !important;
  border-radius:14px !important;
}
.stApp [data-testid="stFileUploader"] section * { color:#334155 !important; }
.stApp [data-testid="stFileUploader"] button {
  background:#ffffff !important;
  border:1.5px solid #cbd5e1 !important;
  color:#0f172a !important;
}

/* ---------- Top Navigation Bar ---------- */
.st-key-topnav {
  background:#ffffff; border:1px solid #e2e8f0; border-radius:16px;
  padding:6px; margin-bottom:14px; box-shadow:var(--shadow-xs);
}
[class*="st-key-nav_"] button {
  background:#ffffff !important; border:1.5px solid transparent !important;
  border-radius:12px !important; min-height:2.75rem;
  transition:all .15s ease !important;
}
[class*="st-key-nav_"] button * { color:#334155 !important; font-weight:700 !important; font-size:.92rem !important; }
[class*="st-key-nav_"] button:hover { background:#f8fafc !important; border-color:#cbd5e1 !important; }
[class*="st-key-nav_active_"] button,
[class*="st-key-nav_active_"] button:hover,
[class*="st-key-nav_active_"] button:focus {
  background:linear-gradient(135deg, #4f46e5, #6366f1) !important;
  border-color:#4f46e5 !important;
  box-shadow:0 4px 14px rgba(79,70,229,.25) !important;
}
[class*="st-key-nav_active_"] button *,
[class*="st-key-nav_active_"] button:hover *,
[class*="st-key-nav_active_"] button:focus * { color:#ffffff !important; font-weight:800 !important; }

/* Download button styling (dark-mode safe) */
.stApp [data-testid="stDownloadButton"] button {
  background:#ffffff !important; border:1.5px solid #cbd5e1 !important;
  border-radius:12px !important; min-height:2.7rem;
}
.stApp [data-testid="stDownloadButton"] button * { color:#0f172a !important; font-weight:700 !important; }
.stApp [data-testid="stDownloadButton"] button:hover { border-color:#4f46e5 !important; background:#eef2ff !important; }

/* ---------- Hero Header (Crisp, Sleek Deep Indigo) ---------- */
.hero {
  position:relative;
  overflow:hidden;
  border-radius:22px;
  padding:24px 28px;
  color:#ffffff;
  margin-bottom:14px;
  background:linear-gradient(135deg, #1e1b4b 0%, #312e81 48%, #4338ca 100%);
  box-shadow:0 14px 34px rgba(30,27,75,.18);
}
.hero::after {
  content:"";
  position:absolute;
  width:380px; height:380px;
  right:-90px; top:-170px;
  border-radius:50%;
  background:radial-gradient(circle, rgba(129,140,248,.30) 0%, transparent 70%);
  pointer-events:none;
}
.hero-grid {
  position:relative; z-index:2;
  display:flex; justify-content:space-between; align-items:center;
  gap:20px; flex-wrap:wrap;
}
.hero-left { display:flex; gap:16px; align-items:center; flex:1 1 400px; min-width:0; }
.hero .logo {
  width:58px; height:58px; flex:none;
  border-radius:16px;
  display:grid; place-items:center;
  font-size:30px;
  background:rgba(255,255,255,.14);
  border:1px solid rgba(255,255,255,.24);
}
.hero .kicker {
  display:inline-block;
  font-size:.7rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase;
  color:#c7d2fe;
  margin-bottom:2px;
}
.hero h1 {
  font-family:'Outfit', sans-serif;
  font-size:2rem; font-weight:800;
  margin:0 0 3px; padding:0;
  color:#ffffff;
  line-height:1.08; letter-spacing:-.02em;
}
.hero p { margin:0; color:#e0e7ff; font-size:.95rem; }
.hero p b { color:#ffffff; }
.hero .stats { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
.hero .stats span {
  padding:4px 11px; border-radius:999px;
  font-size:.75rem; font-weight:600;
  background:rgba(255,255,255,.12);
  border:1px solid rgba(255,255,255,.20);
  color:#f8fafc;
}
.hud { display:flex; gap:8px; flex-wrap:wrap; }
.hud-card {
  min-width:88px; padding:10px 14px; border-radius:14px;
  background:rgba(15,23,42,.36);
  border:1px solid rgba(255,255,255,.18);
  text-align:center;
}
.hud-card .val { font-family:'Outfit', sans-serif; font-size:1.25rem; font-weight:800; color:#ffffff; line-height:1.15; }
.hud-card .lbl { font-size:.66rem; font-weight:700; text-transform:uppercase; letter-spacing:.08em; color:#c7d2fe; margin-top:3px; }

/* ---------- Builder Panel (Left Column — Clean White Studio Card) ---------- */
.st-key-builder {
  background:#ffffff !important;
  border:1px solid #e2e8f0 !important;
  border-radius:20px;
  box-shadow:var(--shadow-sm);
  padding:22px 20px 18px;
}
.btitle { font-family:'Outfit', sans-serif; font-size:1.28rem; font-weight:800; color:#0f172a; letter-spacing:-.015em; }
.bsub { color:#64748b; font-size:.86rem; margin:2px 0 10px; }
.stepline {
  display:flex; align-items:center; gap:9px;
  font-weight:700; color:#0f172a;
  margin:12px 0 0; font-size:.92rem;
}
.stepline .num {
  width:24px; height:24px; border-radius:8px;
  display:grid; place-items:center;
  font-size:.75rem; font-weight:800;
  color:#4f46e5; background:#eef2ff;
  border:1px solid #c7d2fe;
}
/* Clean soft-tinted Subject Pill (NO loud heavy colour block) */
.subject-chip {
  display:flex; align-items:center; justify-content:space-between; gap:10px;
  padding:11px 13px; border-radius:14px;
  background:var(--subj-tint);
  border:1.5px solid color-mix(in srgb, var(--subj) 28%, #e2e8f0);
  margin:6px 0 8px;
}
.subject-chip .left { display:flex; align-items:center; gap:10px; min-width:0; }
.subject-chip .ico {
  width:38px; height:38px; flex:none; border-radius:11px;
  display:grid; place-items:center; font-size:20px;
  background:#ffffff;
  border:1px solid color-mix(in srgb, var(--subj) 25%, #e2e8f0);
  box-shadow:var(--shadow-xs);
}
.subject-chip .sname { font-weight:800; font-size:.94rem; color:#0f172a; line-height:1.2; }
.subject-chip small { display:block; font-weight:600; color:#475569; font-size:.75rem; margin-top:1px; }
.subject-chip .qbadge {
  font-size:.72rem; font-weight:700;
  padding:4px 9px; border-radius:999px;
  background:#ffffff;
  color:var(--subj);
  border:1px solid color-mix(in srgb, var(--subj) 28%, #e2e8f0);
  white-space:nowrap;
}

/* ---------- Primary CTA Buttons ---------- */
.st-key-go button, [class*="st-key-again_"] button, [class*="st-key-submit_"] button {
  background:linear-gradient(135deg, #4f46e5, #6366f1) !important;
  border:0 !important;
  color:#ffffff !important;
  border-radius:13px !important;
  min-height:3.1rem;
  box-shadow:0 8px 20px rgba(79,70,229,.26) !important;
  transition:transform .14s ease, box-shadow .2s ease, filter .15s ease !important;
}
.st-key-go button *, [class*="st-key-again_"] button *, [class*="st-key-submit_"] button * {
  color:#ffffff !important; font-weight:700 !important; font-size:.98rem !important;
}
.st-key-go button:hover, [class*="st-key-again_"] button:hover, [class*="st-key-submit_"] button:hover {
  transform:translateY(-1px);
  box-shadow:0 12px 24px rgba(79,70,229,.34) !important;
  filter:brightness(1.05);
}

/* Secondary Ghost Button */
[class*="st-key-home_"] button {
  background:#ffffff !important;
  border:1.5px solid #cbd5e1 !important;
  border-radius:13px !important;
  min-height:3.1rem;
}
[class*="st-key-home_"] button * { color:#0f172a !important; font-weight:700 !important; }
[class*="st-key-home_"] button:hover { border-color:#4f46e5 !important; background:#f8fafc !important; }

/* ---------- Quick-Start Challenge Cards ---------- */
[class*="st-key-quick_"] button {
  background:#ffffff !important;
  border:1.5px solid #e2e8f0 !important;
  border-radius:15px !important;
  min-height:70px;
  padding:11px 14px !important;
  text-align:left !important;
  justify-content:flex-start !important;
  box-shadow:var(--shadow-xs) !important;
  transition:all .15s ease !important;
}
[class*="st-key-quick_"] button > div,
[class*="st-key-quick_"] button [data-testid="stMarkdownContainer"] {
  width:100%; text-align:left !important;
}
[class*="st-key-quick_"] button p {
  color:#475569 !important; font-size:.8rem !important; font-weight:500 !important;
  line-height:1.45 !important; text-align:left !important; white-space:normal !important; margin:0 !important;
}
[class*="st-key-quick_"] button strong {
  color:#0f172a !important; font-size:.9rem !important; font-weight:700 !important;
}
[class*="st-key-quick_"] button:hover {
  border-color:#6366f1 !important;
  background:#f8fafc !important;
  transform:translateY(-2px);
  box-shadow:var(--shadow-sm) !important;
}

/* ---------- Clean Modern White Subject Cards (with vibrant left colour accents!) ---------- */
[class*="st-key-tile_"] button {
  background:#ffffff !important;
  border:1.5px solid #e2e8f0 !important;
  border-left-width:5px !important;
  border-radius:15px !important;
  min-height:86px;
  padding:11px 12px !important;
  justify-content:flex-start !important;
  text-align:left !important;
  box-shadow:var(--shadow-xs) !important;
  transition:transform .15s ease, box-shadow .18s ease, border-color .15s ease, background .15s ease !important;
}
[class*="st-key-tile_"] button > div,
[class*="st-key-tile_"] button [data-testid="stMarkdownContainer"] {
  width:100%; text-align:left !important; overflow:visible !important;
}
[class*="st-key-tile_"] button p {
  color:#64748b !important;
  font-weight:500 !important;
  font-size:.76rem !important;
  line-height:1.4 !important;
  text-align:left !important;
  white-space:normal !important;
  margin:0 !important;
}
[class*="st-key-tile_"] button strong {
  color:#0f172a !important;
  font-weight:700 !important;
  font-size:.87rem !important;
}
[class*="st-key-tile_"] button:hover {
  transform:translateY(-2px);
  box-shadow:var(--shadow-md) !important;
  background:#fafbff !important;
}

.sec-head { display:flex; align-items:center; justify-content:space-between; gap:12px; margin:14px 0 4px; }
.sec-title { font-family:'Outfit', sans-serif; font-weight:800; font-size:1.18rem; color:#0f172a; letter-spacing:-.015em; }
.sec-pill {
  font-size:.73rem; font-weight:700;
  color:#4338ca; background:#eef2ff; border:1px solid #c7d2fe;
  padding:3px 10px; border-radius:999px;
}
.sec-sub { color:#64748b; font-size:.88rem; margin-bottom:10px; }

/* ---------- Study Tip Banner ---------- */
.tip-banner {
  display:flex; gap:13px; align-items:center;
  padding:14px 16px; border-radius:16px; margin-top:16px;
  background:#ffffff; border:1px solid #e2e8f0; border-left:4px solid #4f46e5;
  box-shadow:var(--shadow-xs);
}
.tip-banner .t-ico {
  width:38px; height:38px; flex:none; border-radius:11px;
  display:grid; place-items:center; font-size:19px;
  background:#eef2ff;
}
.tip-banner b { display:block; font-size:.73rem; text-transform:uppercase; letter-spacing:.08em; color:#4338ca; margin-bottom:2px; }
.tip-banner span { color:#1e293b; font-size:.89rem; font-weight:500; line-height:1.45; }

/* ---------- How It Works Bento ---------- */
.steps { display:grid; grid-template-columns:repeat(auto-fit, minmax(185px, 1fr)); gap:12px; margin-top:8px; }
.steps .s {
  background:#ffffff; border:1px solid #e2e8f0; border-radius:16px;
  padding:16px; box-shadow:var(--shadow-xs);
}
.steps .ico {
  width:38px; height:38px; border-radius:11px;
  display:grid; place-items:center; font-size:19px;
  background:var(--bg-i);
}
.steps b { display:block; margin:10px 0 3px; color:#0f172a; font-size:.94rem; }
.steps span { color:#64748b; font-size:.84rem; line-height:1.45; display:block; }
.s1 { --bg-i:#eef2ff; } .s2 { --bg-i:#fff1f2; } .s3 { --bg-i:#ecfdf5; }

/* ---------- Results Header & Score Ring ---------- */
.rhead {
  display:flex; gap:18px; align-items:center;
  padding:20px 22px; border-radius:20px;
  background:#ffffff; border:1px solid #e2e8f0;
  border-left:5px solid var(--subj);
  box-shadow:var(--shadow-sm);
}
.rhead .big {
  width:54px; height:54px; flex:none; border-radius:15px;
  display:grid; place-items:center; font-size:28px;
  background:var(--subj-tint);
  border:1px solid color-mix(in srgb, var(--subj) 25%, #e2e8f0);
}
.rhead .main { flex:1; min-width:0; }
.eyebrow { font-size:.73rem; font-weight:800; letter-spacing:.08em; text-transform:uppercase; color:var(--subj); }
.rtitle { font-family:'Outfit', sans-serif; font-size:1.32rem; font-weight:800; margin:3px 0 9px; color:#0f172a; letter-spacing:-.015em; }

.chip {
  display:inline-flex; align-items:center; gap:4px;
  padding:3px 10px; margin:0 6px 6px 0; border-radius:999px;
  font-size:.74rem; font-weight:700;
  background:#f1f5f9; border:1px solid #e2e8f0; color:#334155;
  white-space:nowrap;
}
.chip.book { background:#f5f3ff; border-color:#ddd6fe; color:#5b21b6; }
.chip.ok { background:#ecfdf5; border-color:#a7f3d0; color:#065f46; }
.chip.fixed { background:#fffbeb; border-color:#fde68a; color:#92400e; }
.chip.warn { background:#fef2f2; border-color:#fecaca; color:#991b1b; }
.chip.lv-knowledge { background:#f0f9ff; border-color:#bae6fd; color:#075985; }
.chip.lv-understanding { background:#f7fee7; border-color:#d9f99d; color:#3f6212; }
.chip.lv-application { background:#fffbeb; border-color:#fde68a; color:#92400e; }
.chip.lv-hots { background:#fdf2f8; border-color:#fbcfe8; color:#9d174d; }

.ring {
  position:relative; width:96px; height:96px; flex:none; border-radius:50%;
  background:conic-gradient(var(--rc) var(--p), #e2e8f0 0);
}
.ring::before { content:""; position:absolute; inset:10px; border-radius:50%; background:#ffffff; }
.ring .txt { position:absolute; inset:0; z-index:1; display:grid; place-content:center; text-align:center; line-height:1.15; }
.ring .txt b { font-family:'Outfit', sans-serif; font-size:1.35rem; font-weight:800; color:#0f172a; }
.ring .txt span { font-size:.69rem; color:#64748b; font-weight:700; }

/* ---------- Progress Bar & Question Status Dots ---------- */
.pbar {
  margin:12px 0 10px; padding:12px 16px; border-radius:16px;
  background:#ffffff; border:1px solid #e2e8f0; box-shadow:var(--shadow-xs);
}
.pbar .lbl { display:flex; justify-content:space-between; font-size:.82rem; color:#334155; font-weight:700; margin-bottom:7px; }
.pbar .track { height:8px; border-radius:999px; background:#e2e8f0; overflow:hidden; }
.pbar .fill { height:100%; border-radius:999px; background:linear-gradient(90deg, #4f46e5, #6366f1); transition:width .4s ease; }
.dots { display:flex; flex-wrap:wrap; gap:6px; margin-top:9px; }
.dot {
  width:25px; height:25px; border-radius:7px;
  display:grid; place-items:center; font-size:.73rem; font-weight:700;
  background:#f8fafc; color:#475569; border:1px solid #cbd5e1;
}
.dot.good { background:#dcfce7; color:#166534; border-color:#86efac; }
.dot.bad { background:#fee2e2; color:#991b1b; border-color:#fca5a5; }

/* ---------- Question Cards ---------- */
[class*="st-key-q_"] {
  background:#ffffff !important;
  border:1px solid #e2e8f0 !important;
  border-radius:18px;
  padding:20px 22px 16px;
  box-shadow:var(--shadow-xs);
  animation:rise .25s ease both;
}
@keyframes rise { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }
.qnum {
  display:inline-grid; place-items:center;
  min-width:34px; height:32px; padding:0 9px;
  border-radius:9px; margin-right:8px;
  color:#ffffff; font-family:'Outfit', sans-serif; font-weight:700; font-size:.88rem;
  vertical-align:middle; background:#4f46e5;
}
.q-text {
  white-space:pre-wrap; font-size:1.03rem; font-weight:600;
  line-height:1.65; margin:12px 0 8px; color:#0f172a; overflow-wrap:anywhere;
}

/* Option Buttons */
[class*="st-key-opts_"] button {
  justify-content:flex-start !important; text-align:left !important;
  background:#ffffff !important; border:1.5px solid #cbd5e1 !important;
  border-radius:13px !important; min-height:3.1rem; padding:.55rem .85rem !important;
  transition:all .14s ease !important;
}
[class*="st-key-opts_"] button > div,
[class*="st-key-opts_"] button [data-testid="stMarkdownContainer"] {
  width:100%; justify-content:flex-start !important; text-align:left !important;
}
[class*="st-key-opts_"] button p {
  text-align:left !important; margin:0; color:#0f172a !important; font-weight:500 !important; font-size:.96rem !important;
}
[class*="st-key-opts_"] button strong {
  display:inline-grid; place-items:center;
  width:30px; height:30px; margin-right:10px; border-radius:8px;
  color:#4f46e5 !important; font-weight:800 !important;
  background:#eef2ff; border:1px solid #c7d2fe;
}
[class*="st-key-opts_"] button:hover {
  border-color:#4f46e5 !important; background:#f8fafc !important; transform:translateX(3px);
}
[class*="st-key-opts_"] button:hover strong {
  background:#4f46e5; color:#ffffff !important; border-color:#4f46e5;
}

/* Answered Option Display */
.opt {
  display:flex; gap:11px; align-items:flex-start;
  padding:11px 14px; border:1.5px solid #e2e8f0; border-radius:13px;
  margin-bottom:8px; background:#ffffff; color:#0f172a;
}
.opt .letter {
  flex:none; width:30px; height:30px; border-radius:8px;
  display:grid; place-items:center; font-weight:800; font-size:.88rem;
  background:#f1f5f9; color:#334155;
}
.opt .txt { white-space:pre-wrap; padding-top:3px; overflow-wrap:anywhere; font-weight:500; color:#0f172a; }
.opt.correct { border-color:#16a34a; background:#f0fdf4; }
.opt.correct .letter { background:#16a34a; color:#ffffff; }
.opt.correct .txt { color:#14532d; font-weight:600; }
.opt.wrong { border-color:#dc2626; background:#fef2f2; }
.opt.wrong .letter { background:#dc2626; color:#ffffff; }
.opt.wrong .txt { color:#7f1d1d; font-weight:600; }
.opt.dim { background:#f8fafc; border-color:#e2e8f0; }
.opt.dim .txt { color:#475569; }

.explain {
  white-space:pre-wrap; padding:15px 17px; border-radius:14px;
  background:#f8fafc; border:1px solid #e2e8f0; border-left:4px solid #4f46e5;
  margin-top:8px; overflow-wrap:anywhere; line-height:1.62; color:#1e293b;
}
.explain.good { border-color:#bbf7d0; border-left-color:#16a34a; background:#f0fdf4; color:#14532d; }
.explain.bad { border-color:#fecaca; border-left-color:#dc2626; background:#fef2f2; color:#7f1d1d; }
.verdict { font-weight:800; margin-bottom:5px; white-space:normal; font-size:1rem; }
.verdict.good { color:#15803d; } .verdict.bad { color:#b91c1c; }
.note { padding:10px 13px; border-radius:10px; margin-top:10px; white-space:pre-wrap; overflow-wrap:anywhere; font-size:.88rem; font-weight:600; }
.note.book { background:#f5f3ff; border:1px solid #ddd6fe; color:#5b21b6; }

/* ---------- Finish Celebration Card ---------- */
.finish {
  text-align:center; padding:26px 22px; border-radius:20px; color:#ffffff;
  box-shadow:0 14px 32px rgba(15,23,42,.18); animation:rise .3s ease both; margin-bottom:10px;
}
.finish.great { background:linear-gradient(135deg, #065f46, #0d9488); }
.finish.good { background:linear-gradient(135deg, #1e1b4b, #4338ca); }
.finish.ok { background:linear-gradient(135deg, #9a3412, #d97706); }
.finish.low { background:linear-gradient(135deg, #1e293b, #334155); }
.finish .big { font-size:2.8rem; line-height:1; }
.finish h3 { font-family:'Outfit', sans-serif; margin:8px 0 4px; color:#ffffff; font-size:1.5rem; font-weight:800; }
.finish div.msg { color:#f1f5f9; font-size:.95rem; max-width:500px; margin:0 auto; }
.finish-stats { display:flex; justify-content:center; gap:10px; flex-wrap:wrap; margin-top:14px; }
.finish-stats span {
  padding:5px 13px; border-radius:999px; font-size:.8rem; font-weight:700;
  background:rgba(15,23,42,.30); border:1px solid rgba(255,255,255,.26); color:#ffffff;
}

/* ---------- Subjective & Marking ---------- */
.answer-label { font-weight:700; color:#0f172a; margin-top:8px; }
.mark-top { display:flex; gap:18px; align-items:center; }
.mark-top .fb { flex:1; min-width:0; }
.lists { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:12px; margin-top:14px; }
.lists .box { border-radius:14px; padding:14px 16px; border:1px solid transparent; color:#0f172a; }
.lists .good { background:#f0fdf4; border-color:#bbf7d0; }
.lists .bad { background:#fffbeb; border-color:#fde68a; }
.lists h4 { margin:0 0 6px; font-size:.92rem; font-weight:700; color:#0f172a; }
.mlist { margin:4px 0 0; padding-left:20px; line-height:1.58; color:#1e293b; }
.mlist li { color:#1e293b; margin-bottom:4px; }

/* ---------- Quick Revision Notes & Formula Sheet ---------- */
.note-summary {
  background:#ffffff; border:1px solid #e2e8f0; border-left:4px solid var(--subj);
  border-radius:16px; padding:16px 18px; margin:12px 0;
  color:#1e293b; font-size:.97rem; line-height:1.62; box-shadow:var(--shadow-xs);
}
.note-card {
  background:#ffffff; border:1px solid #e2e8f0; border-radius:18px;
  padding:18px 20px; margin-bottom:12px; box-shadow:var(--shadow-xs);
  animation:rise .25s ease both;
}
.note-sec-title {
  font-family:'Outfit', sans-serif; font-size:1.08rem; font-weight:800;
  color:#0f172a; margin:0 0 12px; display:flex; align-items:center; gap:8px;
}
.formula-grid {
  display:grid; grid-template-columns:repeat(auto-fit, minmax(235px, 1fr)); gap:11px;
}
.formula-box {
  background:#f8fafc; border:1px solid #e2e8f0; border-radius:14px; padding:13px 14px;
  display:flex; flex-direction:column; gap:7px;
}
.formula-box .f-name { font-size:.82rem; font-weight:800; color:#334155; text-transform:uppercase; letter-spacing:.04em; }
.formula-box .f-expr {
  background:#eef2ff; border:1px solid #c7d2fe; border-radius:10px;
  padding:8px 11px; font-family:'Outfit', 'Plus Jakarta Sans', sans-serif;
  font-size:.98rem; font-weight:800; color:#312e81; line-height:1.4;
  white-space:pre-wrap; overflow-wrap:anywhere;
}
.formula-box .f-note { font-size:.83rem; color:#475569; line-height:1.45; }
.kp-list { list-style:none; margin:0; padding:0; display:grid; gap:9px; }
.kp-list li {
  display:flex; gap:10px; align-items:flex-start;
  padding:10px 12px; border-radius:12px; background:#f8fafc; border:1px solid #e2e8f0;
  color:#1e293b; font-size:.93rem; line-height:1.55;
}
.kp-list .kp-num {
  flex:none; width:24px; height:24px; border-radius:7px;
  display:grid; place-items:center; font-size:.74rem; font-weight:800;
  background:#eef2ff; color:#4338ca; border:1px solid #c7d2fe; margin-top:1px;
}
.kp-list b { color:#0f172a; font-weight:700; }
.tips-box {
  background:#fffbeb; border:1px solid #fde68a; border-left:4px solid #d97706;
  border-radius:16px; padding:16px 18px; margin-bottom:12px; color:#78350f;
}
.tips-box .note-sec-title { color:#78350f; margin-bottom:8px; }
.tips-box ul { margin:0; padding-left:20px; line-height:1.6; }
.tips-box li { color:#78350f; font-size:.92rem; font-weight:500; margin-bottom:4px; }

@media (max-width:640px) {
  .hero { padding:20px 18px; border-radius:18px; }
  .hero h1 { font-size:1.65rem; }
  .hero .logo { width:48px; height:48px; font-size:24px; }
  .hud { width:100%; }
  .hud-card { flex:1; min-width:80px; }
  .rhead { flex-wrap:wrap; padding:16px; }
  .rhead .big { display:none; }
  .rhead .main { flex:1 1 100%; }
  .ring { width:84px; height:84px; }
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
        _, _, accent, tint = style_of(subj)
        if subj == selected:
            rules.append(
                f".st-key-tile_{i} button {{ border-left-color:{accent} !important; "
                f"border-color:{accent} !important; background:{tint} !important; "
                f"box-shadow:0 0 0 2px {accent}33, 0 6px 16px rgba(15,23,42,.08) !important; }}"
            )
        else:
            rules.append(f".st-key-tile_{i} button {{ border-left-color:{accent} !important; }}")
    return "<style>" + "\n".join(rules) + "</style>"


def subject_vars(subject: str) -> str:
    _, _, accent, tint = style_of(subject)
    return f"<style>:root {{ --subj:{accent}; --subj-tint:{tint}; }}</style>"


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
    color = "#16a34a" if frac >= .8 else "#4f46e5" if frac >= .5 else "#d97706" if frac > 0 else "#cbd5e1"
    return (f'<div class="ring" data-score="{value}/{total}" style="--p:{frac * 360:.1f}deg;--rc:{color}">'
            f'<div class="txt"><b>{round(frac * 100)}%</b><span>{esc(label)}</span></div></div>')


def _session_stats() -> dict:
    return st.session_state.setdefault("stats", {"xp": 0, "streak": 0, "best_streak": 0, "answered": 0, "correct": 0})


def _mistakes_bank() -> list[dict]:
    return st.session_state.setdefault("mistakes", [])


def _fmt_elapsed(secs: float) -> str:
    s = max(1, int(secs))
    return f"{s}s" if s < 60 else f"{s // 60}m {s % 60:02d}s"


def _short_ch(ch: str) -> str:
    part = str(ch).split(" / ", 1)[0].strip()
    return part if len(part) <= 38 else part[:37].rstrip() + "…"


def _set_nav(tab: str) -> None:
    st.session_state["nav_tab"] = tab
    if tab == "notes":
        st.session_state["mode"] = "📖 Quick Notes"
    elif tab == "practice" and st.session_state.get("mode") == "📖 Quick Notes":
        st.session_state["mode"] = "🎯 Objective"


def _sync_mode_to_nav() -> None:
    m = st.session_state.get("mode", "")
    st.session_state["nav_tab"] = "notes" if "Notes" in m else "practice"


def top_nav() -> str:
    cur = st.session_state.setdefault("nav_tab", "practice")
    n_miss = len(_mistakes_bank())
    with st.container(key="topnav"):
        c1, c2, c3 = st.columns(3)
        tabs = [
            ("practice", "🎯 Practice Quiz", c1),
            ("notes", "📖 Revision Notes & Formulas", c2),
            ("mistakes", f"📌 Review Mistakes ({n_miss})" if n_miss else "📌 Review Mistakes", c3),
        ]
        for tab_id, lbl, col in tabs:
            key = f"nav_active_{tab_id}" if cur == tab_id else f"nav_{tab_id}"
            col.button(lbl, key=key, width="stretch", on_click=_set_nav, args=(tab_id,))
    return cur


def hero():
    stats = _session_stats()
    info = question_bank.model_info()
    total_q = info.get("mcq_count", 3780) + info.get("subjective_count", 378)
    acc = f"{round(stats['correct'] / stats['answered'] * 100)}%" if stats["answered"] else "—"
    st.html(
        '<div class="hero"><div class="hero-grid"><div class="hero-left">'
        '<div class="logo">📘</div><div>'
        '<div class="kicker">SPM KSSM · Form 4–5 (Math &amp; Science F1–5)</div>'
        '<h1>JomA+</h1>'
        '<p>Instant SPM practice with clear explanations &amp; marking schemes. <b>Jom berlatih!</b></p>'
        f'<div class="stats"><span>📚 16 Subjects</span><span>📖 {info.get("chapters", 378)} Chapters</span>'
        f'<span>🎯 {total_q:,} Questions</span><span>📝 Revision Notes &amp; Formulas</span></div>'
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


def _start_quick(subj: str, form: str, chapter: str, diff: str) -> None:
    st.session_state["nav_tab"] = "practice"
    st.session_state.subject = subj
    st.session_state.form = form
    st.session_state[f"chapter|{subj}|{form}"] = chapter
    st.session_state.mode = "🎯 Objective"
    st.session_state.count = 5
    st.session_state.difficulty = diff
    st.session_state.source = "🎓 Syllabus"
    st.session_state.regen = True


def _back_home() -> None:
    st.session_state["nav_tab"] = "practice"
    st.session_state.result = None
    st.session_state.mark = None
    st.session_state.error = None


def _open_notes_for(subj: str, form: str, chapter: str) -> None:
    st.session_state["nav_tab"] = "notes"
    st.session_state.subject = subj
    st.session_state.form = form
    st.session_state[f"chapter|{subj}|{form}"] = chapter
    st.session_state.mode = "📖 Quick Notes"
    st.session_state.regen = True


def _practise_from_notes(subj: str, form: str, chapter: str, count: int = 5) -> None:
    st.session_state["nav_tab"] = "practice"
    st.session_state.subject = subj
    st.session_state.form = form
    st.session_state[f"chapter|{subj}|{form}"] = chapter
    st.session_state.mode = "🎯 Objective"
    st.session_state.count = count
    st.session_state.source = "🎓 Syllabus"
    st.session_state.regen = True


def _retry_missed_set(missed_qs: list[dict], settings: dict) -> None:
    st.session_state["nav_tab"] = "practice"
    st.session_state.update(
        mark=None, error=None,
        result={
            "kind": "mcq",
            "data": {"questions": [dict(q) for q in missed_qs], "changes": None, "errors": [],
                     "truncated": False, "textbook": False, "checked": True},
            "settings": {**settings, "retry_mode": True},
            "rid": uuid.uuid4().hex[:12],
            "secs": 0.0,
            "started_at": time.time(),
        },
    )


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
        icon, short, accent, tint = style_of(subject)
        avail_forms = forms_of(subject)
        default_form = "Form 4" if "Form 4" in avail_forms else avail_forms[0]
        wkey = f"form_w_{len(avail_forms)}"
        ext_form = st.session_state.get("form")
        if ext_form != st.session_state.get("_last_form") and ext_form in avail_forms:
            st.session_state[wkey] = ext_form
        elif st.session_state.get(wkey) not in avail_forms:
            st.session_state[wkey] = ext_form if ext_form in avail_forms else default_form
        form = st.segmented_control("Form", avail_forms, key=wkey) or default_form
        st.session_state["form"] = form
        st.session_state["_last_form"] = form
        ch_count = len(CHAPTERS[subject][form])
        # One chapter box per subject and form, so a chapter from another subject can never be selected.
        chapter = st.selectbox("Chapter", [""] + CHAPTERS[subject][form], format_func=lambda c: c or "Any chapter (mixed)",
                               key=f"chapter|{subject}|{form}")
        avail_label = "10 MCQs · 1 Essay" if chapter else f"{ch_count * 10} MCQs"
        language = question_bank.subject_language(subject)
        lang_short = "BM" if language == "Bahasa Melayu" else "EN"
        st.html(
            f'<div class="subject-chip" style="--subj:{accent};--subj-tint:{tint}">'
            f'<div class="left"><span class="ico">{icon}</span>'
            f'<div><div class="sname">{esc(short)}</div>'
            f'<small>{esc(form)} · {ch_count} chapters · {lang_short}</small></div></div>'
            f'<span class="qbadge">{esc(avail_label)}</span></div>'
        )
        step(2, "Mode")
        mode_label = st.segmented_control("Question type", ["🎯 Objective", "✍️ Subjective", "📖 Quick Notes"],
                                          default="🎯 Objective", key="mode",
                                          on_change=_sync_mode_to_nav) or "🎯 Objective"
        mode = "notes" if "Notes" in mode_label else ("mcq" if "Objective" in mode_label else "subjective")
        count = 5
        difficulty = st.session_state.get("difficulty", "All")
        if difficulty not in DIFFICULTIES:
            difficulty = "All"
        book = None
        topic = ""
        if mode == "notes":
            st.caption("📖 Concise main points, key formulas/rules, and SPM exam tips for quick revision.")
            label = "📖 Open Quick Notes" if chapter else f"📖 View All {form} Notes ({ch_count} chapters)"
        else:
            if mode == "mcq" and PAPERS.get(subject, ("", ""))[0] is None:
                st.caption(f"ℹ️ SPM {short} has no objective questions. These are extra practice on the same "
                           f"content. Choose ✍️ Subjective for {written_label(subject)}-style questions.")
            if mode == "mcq":
                count = st.segmented_control("How many questions?", COUNTS, default=5, key="count") or 5
            difficulty = st.segmented_control("Difficulty", DIFFICULTIES, default="All", key="difficulty",
                                              format_func=DIFF_LABELS.get) or "All"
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
        st.caption(f"⚡ Instant · {language} · local SPM bank")
    return {"subject": subject, "form": form, "chapter": chapter, "topic": topic.strip()[:150], "mode": mode,
            "count": count, "difficulty": difficulty, "language": language, "book": book, "check": True, "go": go}


# ---------- loading questions & notes ----------

def start_generation(s: dict) -> None:
    t0 = time.time()
    shown = {k: v for k, v in s.items() if k not in ("go", "book")}
    shown["book_label"] = ""
    if s["mode"] == "notes":
        st.session_state["nav_tab"] = "notes"
        try:
            notes_list = question_bank.get_notes(s["subject"], s["form"], s["chapter"])
            if not notes_list:
                raise ValueError("No revision notes found for this selection.")
        except Exception as e:  # noqa: BLE001
            st.session_state.update(result=None, mark=None, error=jobs.friendly_error(e))
            return
        st.session_state.update(
            mark=None, error=None,
            result={"kind": "notes", "data": {"notes": notes_list}, "settings": shown,
                    "rid": uuid.uuid4().hex[:12], "secs": time.time() - t0})
        return
    st.session_state["nav_tab"] = "practice"
    seen_q = st.session_state.setdefault("seen_q", [])
    ctx = {"subject": s["subject"], "form": s["form"], "chapter": s["chapter"],
           "topic": s["topic"], "language": s["language"], "difficulty": s["difficulty"],
           "exclude_questions": seen_q,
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
    shown["book_label"] = f"{book['pdf']['name']} · p. {book['start']}–{book['end']}" if book else ""
    try:
        data = _load_mcq(ctx, s["count"], s["check"]) if s["mode"] == "mcq" else _load_subjective(ctx, s["check"])
    except Exception as e:  # noqa: BLE001
        st.session_state.update(result=None, mark=None, error=jobs.friendly_error(e))
        return
    if s["mode"] == "mcq":
        for q in data.get("questions", []):
            k = question_bank.normalize_q_key(q["question"])
            if k not in seen_q:
                seen_q.append(k)
        if len(seen_q) > 200:
            del seen_q[:-200]
    st.session_state.update(
        mark=None, error=None,
        result={"kind": s["mode"], "data": data, "settings": shown,
                "rid": uuid.uuid4().hex[:12], "secs": time.time() - t0, "started_at": time.time()})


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


def _answer(rid: str, i: int, letter: str, q_obj: dict, subject: str, form: str) -> None:
    ans_map = st.session_state.setdefault("answers", {}).setdefault(rid, {})
    if i in ans_map:
        return
    ans_map[i] = letter
    stats = _session_stats()
    stats["answered"] += 1
    q_key = question_bank.normalize_q_key(q_obj["question"])
    mistakes = _mistakes_bank()
    if letter == q_obj["answer"]:
        stats["correct"] += 1
        stats["streak"] += 1
        stats["best_streak"] = max(stats["best_streak"], stats["streak"])
        stats["xp"] += 10
        st.session_state["mistakes"] = [m for m in mistakes if m["key"] != q_key]
    else:
        stats["streak"] = 0
        st.session_state.setdefault("mistake_answers", {}).pop(q_key, None)
        if not any(m["key"] == q_key for m in mistakes):
            mistakes.append({
                "key": q_key,
                "subject": subject,
                "form": form,
                "chapter": q_obj.get("chapter", ""),
                "q": dict(q_obj),
            })


def _format_point_html(point: str, num: int) -> str:
    if ":" in point and point.index(":") < 65:
        lead, rest = point.split(":", 1)
        body = f"<b>{esc(lead.strip())}:</b> {esc(rest.strip())}"
    else:
        body = esc(point)
    return f'<li><span class="kp-num">{num}</span><span>{body}</span></li>'


def _note_body_html(note: dict) -> str:
    summary = f'<div class="note-summary">{esc(note.get("summary", ""))}</div>' if note.get("summary") else ""
    fms = note.get("formulas_or_rules") or []
    fm_cards = "".join(
        f'<div class="formula-box"><div class="f-name">{esc(f["name"])}</div>'
        f'<div class="f-expr">{esc(f["expression"])}</div>'
        f'<div class="f-note">{esc(f.get("note", ""))}</div></div>'
        for f in fms
    )
    fm_block = (
        f'<div class="note-card"><div class="note-sec-title">📐 Key Formulas &amp; Essential Rules</div>'
        f'<div class="formula-grid">{fm_cards}</div></div>'
    ) if fms else ""
    pts = note.get("key_points") or []
    pt_items = "".join(_format_point_html(p, idx) for idx, p in enumerate(pts, 1))
    pt_block = (
        f'<div class="note-card"><div class="note-sec-title">📌 Main Revision Points</div>'
        f'<ul class="kp-list">{pt_items}</ul></div>'
    ) if pts else ""
    tips = note.get("exam_tips") or []
    tip_items = "".join(f"<li>{esc(t)}</li>" for t in tips)
    tip_block = (
        f'<div class="tips-box"><div class="note-sec-title">💡 SPM Exam Tips &amp; Common Traps</div>'
        f'<ul>{tip_items}</ul></div>'
    ) if tips else ""
    return summary + fm_block + pt_block + tip_block


def _formula_peek(s: dict) -> None:
    """Collapsible cheat sheet inside MCQ/Subjective views when revising a specific chapter."""
    if not s.get("chapter") or not question_bank.notes_available():
        return
    try:
        items = question_bank.get_notes(s["subject"], s["form"], s["chapter"])
    except Exception:  # noqa: BLE001
        return
    if not items:
        return
    with st.expander("📖 Quick Formula & Key Points Cheat Sheet"):
        st.html(_note_body_html(items[0]))


def show_notes(res: dict) -> None:
    d, s, rid = res["data"], res["settings"], res["rid"]
    notes_list = d.get("notes") or []
    icon = style_of(s["subject"])[0]
    single = len(notes_list) == 1 and bool(s.get("chapter"))
    if single:
        n = notes_list[0]
        chips = (
            chip(f"📐 {len(n.get('formulas_or_rules') or [])} Formulas / Rules", "lv-knowledge")
            + chip(f"📌 {len(n.get('key_points') or [])} Key Points", "lv-understanding")
            + chip(f"💡 {len(n.get('exam_tips') or [])} Exam Tips", "lv-application")
            + chip("📖 Quick Revision", "ok")
        )
        st.html(
            f'<div class="rhead"><div class="big">{icon}</div><div class="main">'
            f'<div class="eyebrow">Quick Notes · {esc(s["form"])} · {esc(s["subject"])}</div>'
            f'<div class="rtitle">{esc(n["chapter"])}</div>{chips}</div></div>'
        )
        st.html(_note_body_html(n))
        md_export = question_bank.format_note_markdown(n)
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", f"{s['subject']}_{s['form']}_{n['chapter']}").strip("_")[:60]
        st.download_button(
            "⬇️ Download Chapter Notes (.md)",
            data=md_export.encode("utf-8"),
            file_name=f"{slug}_notes.md",
            mime="text/markdown",
            key=f"dl_{rid}",
        )

        all_chs = CHAPTERS[s["subject"]][s["form"]]
        cur_idx = all_chs.index(n["chapter"]) if n["chapter"] in all_chs else -1
        c1, c2, c3 = st.columns([0.28, 0.44, 0.28])
        with c1:
            if cur_idx > 0:
                st.button("← Previous chapter", width="stretch", key=f"home_prev_{rid}",
                          on_click=_open_notes_for, args=(s["subject"], s["form"], all_chs[cur_idx - 1]))
            else:
                st.button("🏠 All subjects", width="stretch", key=f"home_n0_{rid}", on_click=_back_home)
        with c2:
            st.button("🎯 Practise 5 MCQs", type="primary", width="stretch",
                      key=f"again_n_{rid}",
                      on_click=_practise_from_notes, args=(s["subject"], s["form"], n["chapter"], 5))
        with c3:
            if 0 <= cur_idx < len(all_chs) - 1:
                st.button("Next chapter →", width="stretch", key=f"home_next_{rid}",
                          on_click=_open_notes_for, args=(s["subject"], s["form"], all_chs[cur_idx + 1]))
            else:
                st.button("🏠 All subjects", width="stretch", key=f"home_n1_{rid}", on_click=_back_home)
        return

    # Full-Form quick revision index with live keyword/formula search
    chips = chip(f"📚 {len(notes_list)} Chapters", "lv-knowledge") + chip("📖 Full-Form Formula & Notes Sheet", "ok")
    st.html(
        f'<div class="rhead"><div class="big">{icon}</div><div class="main">'
        f'<div class="eyebrow">Quick Notes · {esc(s["form"])} · {esc(s["subject"])}</div>'
        f'<div class="rtitle">All {esc(s["form"])} Chapters — Revision Sheet</div>{chips}</div></div>'
    )
    q_filter = st.text_input("🔎 Filter chapters, keywords, or formulas", key=f"nfilter_{rid}",
                             placeholder="e.g. Newton, formula, osmosis, perlembagaan...").strip().lower()
    matched = []
    for n in notes_list:
        if not q_filter:
            matched.append(n)
            continue
        haystack = " ".join([
            n["chapter"], n.get("summary", ""),
            " ".join(n.get("key_points") or []),
            " ".join(f"{f['name']} {f['expression']} {f.get('note','')}" for f in (n.get("formulas_or_rules") or [])),
            " ".join(n.get("exam_tips") or []),
        ]).lower()
        if q_filter in haystack:
            matched.append(n)
    if not matched:
        st.info("No notes matched that search term. Try a shorter keyword.")
    for idx, n in enumerate(matched):
        with st.expander(f"📖 {n['chapter']}", expanded=(idx == 0 or bool(q_filter))):
            st.html(_note_body_html(n))
            st.button("🎯 Practise 5 MCQs on this chapter", key=f"again_nf_{rid}_{idx}",
                      on_click=_practise_from_notes, args=(s["subject"], s["form"], n["chapter"], 5))


def _answer_mistake(q_key: str, letter: str, correct_letter: str) -> None:
    m_ans = st.session_state.setdefault("mistake_answers", {})
    if q_key in m_ans:
        return
    m_ans[q_key] = letter
    stats = _session_stats()
    stats["answered"] += 1
    if letter == correct_letter:
        stats["correct"] += 1
        stats["streak"] += 1
        stats["best_streak"] = max(stats["best_streak"], stats["streak"])
        stats["xp"] += 10
    else:
        stats["streak"] = 0


def _retry_single_mistake(q_key: str) -> None:
    st.session_state.setdefault("mistake_answers", {}).pop(q_key, None)


def _clear_mastered_mistakes() -> None:
    m_ans = st.session_state.get("mistake_answers", {})
    kept = []
    for item in _mistakes_bank():
        if m_ans.get(item["key"]) == item["q"]["answer"]:
            m_ans.pop(item["key"], None)
        else:
            kept.append(item)
    st.session_state["mistakes"] = kept


def show_mistakes() -> None:
    mistakes = _mistakes_bank()
    m_ans = st.session_state.setdefault("mistake_answers", {})
    mastered = sum(1 for m in mistakes if m_ans.get(m["key"]) == m["q"]["answer"])
    st.html(
        f'<div class="rhead"><div class="big">📌</div><div class="main">'
        f'<div class="eyebrow">Spaced Repetition · Weak-Spot Drill</div>'
        f'<div class="rtitle">Review Missed Questions</div>'
        f'{chip(f"📌 {len(mistakes)} Saved", "lv-hots")}'
        f'{chip(f"✓ {mastered} Mastered", "ok")}</div></div>'
    )
    if not mistakes:
        st.html(
            '<div class="note-card"><div class="note-sec-title">🎉 Zero mistakes to review!</div>'
            '<p style="color:#475569;margin:0">Any MCQ you miss during practice is automatically saved here '
            'so you can re-attempt and master it.</p></div>'
        )
        st.button("🎯 Back to Practice", type="primary", key="again_m_empty", on_click=_set_nav, args=("practice",))
        return

    if mastered > 0:
        st.button(f"🧹 Clear {mastered} Mastered Question{'s' if mastered != 1 else ''}",
                  key="home_clear_m", on_click=_clear_mastered_mistakes)

    for idx, item in enumerate(mistakes):
        q = item["q"]
        q_key = item["key"]
        with st.container(key=f"q_mistake_{idx}"):
            top = f'<span class="qnum">M{idx + 1}</span>'
            top += chip(f"{style_of(item['subject'])[0]} {style_of(item['subject'])[1]} · {item['form']}")
            if item.get("chapter"):
                top += chip(_short_ch(item["chapter"]), "book")
            st.html(top + f'<div class="q-text">{esc(q["question"])}</div>')
            chosen = m_ans.get(q_key)
            if chosen is None:
                with st.container(key=f"opts_m_{idx}"):
                    for k in "ABCD":
                        st.button(f"**{k}** {md(q['options'][k])}", key=f"m_{idx}_{k}", width="stretch",
                                  on_click=_answer_mistake, args=(q_key, k, q["answer"]))
                continue
            opts = ""
            for k in "ABCD":
                cls = "correct" if k == q["answer"] else "wrong" if k == chosen else "dim"
                mark = " ✓" if k == q["answer"] else " ✗" if k == chosen else ""
                opts += (f'<div class="opt {cls}"><span class="letter">{k}</span>'
                         f'<span class="txt">{esc(q["options"][k])}{mark}</span></div>')
            right = chosen == q["answer"]
            verdict = "🎉 Mastered! Great recovery. (+10 XP)" if right else f"💡 Still tricky — the answer is {q['answer']}."
            st.html(opts + f'<div class="explain {"good" if right else "bad"}"><div class="verdict {"good" if right else "bad"}">'
                    f'{esc(verdict)}</div>{esc(q["explanation"])}</div>')
            if not right:
                st.button("🔁 Try this question again", key=f"home_mretry_{idx}",
                          on_click=_retry_single_mistake, args=(q_key,))


def show_mcq(res: dict) -> None:
    d, s, rid = res["data"], res["settings"], res["rid"]
    qs = d["questions"]
    answers = st.session_state.setdefault("answers", {}).setdefault(rid, {})
    correct = sum(answers.get(i) == q["answer"] for i, q in enumerate(qs))
    result_head(f"Objective · {objective_label(s['subject'])}", s, d,
                ring_html(correct, len(qs), f"{correct}/{len(qs)} correct"))
    _formula_peek(s)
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
        f'<span>{correct} correct · {pct}%</span></div>'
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
            if not s.get("chapter") and q.get("chapter"):
                top += chip(_short_ch(q["chapter"]), "book")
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
                                  on_click=_answer, args=(rid, i, k, q, s["subject"], s["form"]))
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
        elapsed_secs = st.session_state.setdefault(f"done_secs_{rid}", time.time() - res.get("started_at", time.time()))
        if not st.session_state.get(f"bonus_{rid}") and score_pct >= 80:
            st.session_state[f"bonus_{rid}"] = True
            _session_stats()["xp"] += 25
        cls, emoji, title, msg = (
            ("great", "🏆", "Cemerlang! Excellent work", "You are ready for this chapter. Try a harder set next.")
            if score_pct >= 80 else
            ("good", "👍", "Good job", "Read the explanations for the ones you missed, then try another set.")
            if score_pct >= 60 else
            ("ok", "💪", "Keep going", "Revise this chapter's Quick Notes, then try again.")
            if score_pct >= 40 else
            ("low", "📚", "Time to revise", "Review the Quick Notes & Formulas first, then retry your missed questions.")
        )
        st.html(
            f'<div class="finish {cls}"><div class="big">{emoji}</div>'
            f'<h3>{esc(title)}: {correct}/{len(qs)} ({score_pct}%)</h3>'
            f'<div class="msg">{esc(msg)}</div>'
            f'<div class="finish-stats"><span>✅ {correct}/{len(qs)} Correct</span>'
            f'<span>⏱️ {_fmt_elapsed(elapsed_secs)}</span>'
            f'<span>⭐ +{xp_earned} XP</span>'
            f'<span>🔥 Best Streak: {_session_stats()["best_streak"]}</span></div></div>'
        )
        missed_qs = [q for i, q in enumerate(qs) if answers.get(i) != q["answer"]]
        if missed_qs:
            c1, c2, c3 = st.columns([0.4, 0.35, 0.25])
            with c1:
                if st.button("✨ Load another set", type="primary", width="stretch", key=f"again_{rid}"):
                    st.session_state.regen = True
                    st.rerun()
            with c2:
                st.button(f"🔁 Retry {len(missed_qs)} missed", width="stretch", key=f"home_retry_{rid}",
                          on_click=_retry_missed_set, args=(missed_qs, s))
            with c3:
                st.button("📖 Notes", width="stretch", key=f"home_notes_{rid}",
                          on_click=_open_notes_for, args=(s["subject"], s["form"], s["chapter"]))
        else:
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
    _formula_peek(s)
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
    qcols = st.columns(2)
    for idx, (ico, title, subj, form, ch, diff) in enumerate(QUICK_STARTS):
        qcols[idx % 2].button(
            f"**{ico} {title}**  \n{form} · 5 MCQs",
            key=f"quick_{idx}",
            width="stretch",
            on_click=_start_quick,
            args=(subj, form, ch, diff),
        )

    st.html('<div class="sec-head"><div class="sec-title">👆 Tap a subject to start</div>'
            '<span class="sec-pill">16 KSSM subjects</span></div>'
            '<div class="sec-sub">Pick any subject below, then press <b>Load</b> in the builder on the left.</div>')
    st.markdown(tile_css(selected), unsafe_allow_html=True)
    cols = st.columns(4)
    for i, subj in enumerate(SUBJECTS):
        icon, short, _, _ = style_of(subj)
        n_ch = sum(len(chs) for chs in CHAPTERS[subj].values())
        span = "F1–F5" if len(CHAPTERS[subj]) == 5 else "F4–F5"
        cols[i % 4].button(f"**{icon} {short}**  \n{n_ch} ch · {span}", key=f"tile_{i}", width="stretch",
                           on_click=_pick_subject, args=(subj,))

    tip_idx = st.session_state.setdefault("tip_idx", random.randrange(len(TIPS)))
    st.html(f'<div class="tip-banner"><div class="t-ico">💡</div>'
            f'<div><b>SPM Examiner Tip</b><span>{esc(TIPS[tip_idx])}</span></div></div>')

    st.html('<div class="sec-head"><div class="sec-title">✨ How it works</div></div><div class="steps">'
            '<div class="s s1"><div class="ico">📖</div><b>1. Revise Notes</b><span>Review chapter main points, '
            "key formulas, and SPM exam tips before starting a quiz.</span></div>"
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
    active_tab = top_nav()
    layout = st.container(key="layout")
    left, right = layout.columns([0.36, 0.64], gap="large")
    with left:
        s = builder()
    if st.session_state.pop("regen", False):
        s["go"] = True
    res = st.session_state.get("result")
    st.markdown(subject_vars(res["settings"]["subject"] if res and active_tab == "practice" else s["subject"]),
                unsafe_allow_html=True)
    if res or s["go"] or active_tab != "practice":
        st.markdown(PHONE_RESULTS_FIRST, unsafe_allow_html=True)  # on phones, show workspace above builder
    with right:
        if s["go"]:
            start_generation(s)
            active_tab = st.session_state.get("nav_tab", "practice")
        if st.session_state.get("error"):
            st.error(st.session_state.error)
        if active_tab == "mistakes":
            show_mistakes()
        elif active_tab == "notes":
            # Auto-load live notes for the currently selected Subject / Form / Chapter!
            cur_notes_key = (s["subject"], s["form"], s["chapter"])
            res = st.session_state.get("result")
            if not res or res["kind"] != "notes" or (
                res["settings"]["subject"], res["settings"]["form"], res["settings"]["chapter"]
            ) != cur_notes_key:
                try:
                    notes_list = question_bank.get_notes(s["subject"], s["form"], s["chapter"])
                    res = {
                        "kind": "notes",
                        "data": {"notes": notes_list},
                        "settings": {k: v for k, v in s.items() if k not in ("go", "book")},
                        "rid": uuid.uuid4().hex[:12],
                        "secs": 0.0,
                    }
                    st.session_state["result"] = res
                except Exception as e:  # noqa: BLE001
                    st.error(jobs.friendly_error(e))
                    res = None
            if res:
                show_notes(res)
        else:
            res = st.session_state.get("result")
            if res and res["kind"] in ("mcq", "subjective"):
                if res["kind"] == "mcq":
                    show_mcq(res)
                else:
                    show_subjective(res)
            else:
                landing(s["subject"])
    st.caption("Pre-generated SPM KSSM practice questions & revision notes. Check anything that looks unclear "
               "with your teacher or textbook.")


main()
