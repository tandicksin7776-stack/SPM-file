"""Local pre-generated SPM KSSM question bank and offline subjective marker.

Replaces live Amazon Bedrock calls with instant local JSON loading from
`data/questions.json`. No AWS SDK, API keys, or network access required.
"""
from __future__ import annotations

import json
import os
import random
import re
from pathlib import Path

from syllabus import CHAPTERS, FORMS, SUBJECTS, forms_of

DATA_PATH = Path(os.getenv("QUESTION_BANK_PATH") or Path(__file__).with_name("data") / "questions.json")
NOTES_PATH = Path(os.getenv("NOTES_BANK_PATH") or Path(__file__).with_name("data") / "notes.json")
LETTERS = ("A", "B", "C", "D")

_cache: dict = {"mtime": None, "path": None, "data": None}
_notes_cache: dict = {"mtime": None, "path": None, "data": None}

# Common stop words (English + Bahasa Melayu) for local keyword matching
_STOP_WORDS = frozenset({
    # English
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being", "to", "of", "in", "on", "at",
    "for", "by", "with", "from", "as", "into", "about", "that", "this", "these", "those", "it", "its",
    "and", "or", "but", "not", "if", "then", "than", "when", "where", "which", "who", "what", "why",
    "how", "can", "could", "will", "would", "should", "may", "might", "must", "do", "does", "did",
    "has", "have", "had", "also", "more", "most", "very", "such", "only", "one", "two", "three",
    "mark", "marks", "point", "points", "accept", "state", "explain", "describe", "correct", "answer",
    "using", "used", "between", "through", "during", "after", "before", "each", "both", "any", "all",
    # Bahasa Melayu
    "yang", "dan", "atau", "di", "ke", "dari", "daripada", "pada", "untuk", "bagi", "dengan", "oleh",
    "dalam", "adalah", "ialah", "ini", "itu", "tersebut", "akan", "telah", "boleh", "dapat", "juga",
    "serta", "kerana", "sebab", "jika", "apabila", "ketika", "seperti", "antara", "sebagai", "tidak",
    "bukan", "tiada", "ada", "lebih", "paling", "sangat", "amat", "hanya", "sahaja", "satu", "dua",
    "tiga", "markah", "jawapan", "nyatakan", "terangkan", "huraikan", "jelaskan", "betul", "tepat",
    "diterima", "mana", "lain", "setiap", "secara", "melalui", "terhadap", "kepada", "tentang", "iaitu",
})


def _resolve_bank_path(path: Path | None = None) -> Path:
    if path is not None:
        return Path(path)
    if DATA_PATH.exists():
        return DATA_PATH
    root_fallback = Path(__file__).with_name("questions.json")
    if root_fallback.exists():
        return root_fallback
    return DATA_PATH


def load_bank(path: Path | None = None) -> dict:
    """Load and cache the local JSON question bank (reloads automatically if modified)."""
    target = _resolve_bank_path(path)
    if not target.exists():
        raise FileNotFoundError(
            f"Local question bank not found at {target}. Please ensure data/questions.json "
            "(or questions.json in the app root) is uploaded."
        )
    mtime = target.stat().st_mtime
    if _cache["data"] is None or _cache["path"] != target or _cache["mtime"] != mtime:
        data = json.loads(target.read_text(encoding="utf-8"))
        _cache.update(mtime=mtime, path=target, data=data)
    return _cache["data"]


def bank_stats(path: Path | None = None) -> dict:
    """Summary counts of subjects, chapters, MCQs, and subjective questions in the local bank."""
    bank = load_bank(path)
    subjects_map = bank.get("subjects", {})
    chapters = 0
    mcq_total = 0
    subj_total = 0
    for forms in subjects_map.values():
        for ch_map in forms.values():
            for entry in ch_map.values():
                chapters += 1
                mcq_total += len(entry.get("mcq", []))
                subj_total += len(entry.get("subjective", []))
    return {
        "subjects": len(subjects_map),
        "chapters": chapters,
        "mcq_count": mcq_total,
        "subjective_count": subj_total,
    }


def model_info() -> dict:
    """Metadata shown in the UI header (replaces Bedrock model metadata)."""
    info = {"model": "Local Question Bank", "mode": "local"}
    try:
        info.update(bank_stats())
    except FileNotFoundError:
        pass
    return info


def subject_language(subject: str) -> str:
    """Return the official SPM language stored for this subject ('English' or 'Bahasa Melayu')."""
    try:
        subj_map = load_bank().get("subjects", {}).get(subject, {})
        for ch_map in subj_map.values():
            for entry in ch_map.values():
                lang = entry.get("language")
                if lang:
                    return str(lang)
    except FileNotFoundError:
        pass
    return "English"


def normalize_q_key(question_text: str) -> str:
    """Stable normalized key for deduplicating and tracking seen/missed questions."""
    return re.sub(r"\W+", " ", str(question_text).lower()).strip()


# ---------- text / keyword helpers ----------

def _tokens(text: str) -> set[str]:
    """Extract normalized meaningful tokens (words + numbers) for matching."""
    raw = re.findall(r"[a-zA-Z0-9]+(?:[./-][a-zA-Z0-9]+)?", str(text).lower())
    out = set()
    for t in raw:
        if t in _STOP_WORDS:
            continue
        if len(t) >= 3 or any(ch.isdigit() for ch in t):
            out.add(t)
    return out


def _parse_source_pages(source_text: str) -> dict[int, set[str]]:
    """Parse `[Page N]` sections extracted from a textbook PDF into page -> token sets."""
    pages: dict[int, set[str]] = {}
    if not source_text:
        return pages
    matches = list(re.finditer(r"\[Page\s+(\d+)\]", source_text))
    for i, m in enumerate(matches):
        page_num = int(m.group(1))
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(source_text)
        pages[page_num] = _tokens(source_text[start:end])
    return pages


def _match_textbook_pages(item_text: str, page_tokens: dict[int, set[str]]) -> tuple[list[int], int]:
    """Return (matching page numbers sorted, best token overlap score) for a question."""
    if not page_tokens:
        return [], 0
    q_toks = _tokens(item_text)
    if not q_toks:
        return [], 0
    scored = []
    for pnum, ptoks in page_tokens.items():
        overlap = len(q_toks & ptoks)
        if overlap >= 1:
            scored.append((overlap, pnum))
    if not scored:
        return [], 0
    scored.sort(key=lambda x: (-x[0], x[1]))
    best = scored[0][0]
    threshold = max(1, best // 2)
    chosen_pages = sorted(p for ov, p in scored if ov >= threshold)[:3]
    return chosen_pages, best


def _topic_score(item_text: str, topic: str) -> int:
    if not topic:
        return 0
    t_toks = _tokens(topic)
    if not t_toks:
        return 1 if topic.lower() in item_text.lower() else 0
    q_toks = _tokens(item_text)
    score = len(t_toks & q_toks)
    if topic.lower() in item_text.lower():
        score += 3
    return score


def _collect_entries(subject: str, form: str, chapter: str = "") -> list[tuple[str, dict]]:
    """Return list of (chapter_name, entry_dict) for the requested scope."""
    bank = load_bank()
    form_map = bank.get("subjects", {}).get(subject, {}).get(form, {})
    if not form_map:
        return []
    if chapter:
        entry = form_map.get(chapter)
        return [(chapter, entry)] if entry else []
    return list(form_map.items())


# ---------- MCQ loading ----------

def _format_mcq(raw: dict, check: bool, matched_pages: list[int] | None = None, has_book: bool = False,
                chapter_name: str = "") -> dict:
    """Return a clean copy matching the exact MCQ schema expected by Flask and Streamlit UIs."""
    opts = raw.get("options") or {}
    q = {
        "question": str(raw["question"]),
        "options": {k: str(opts[k]) for k in LETTERS},
        "answer": str(raw["answer"]).strip().upper()[:1],
        "explanation": str(raw.get("explanation", "")),
        "level": str(raw.get("level", "Understanding")),
        "difficulty": str(raw.get("difficulty", "Medium")),
        "chapter": chapter_name,
        "source_pages": list(matched_pages) if matched_pages else list(raw.get("source_pages") or []),
        "textbook_point": (
            f"Matched against your textbook excerpt ({chapter_name})"
            if has_book and matched_pages else str(raw.get("textbook_point") or "")
        ),
        "check": "ok" if check else "",
        "check_note": "",
        "textbook_supported": bool(matched_pages) if has_book else None,
    }
    return q


def make_mcq_set(count: int, check: bool = True, progress=None, **ctx) -> dict:
    """Load `count` MCQ questions from the local question bank.

    Supports filtering by subject, form, chapter (or mixed across chapters when
    chapter is empty), difficulty ('All'/Easy/Medium/Hard), optional focus topic,
    optional textbook PDF excerpt, and optional `exclude_questions` to prioritize unseen items.
    """
    if progress:
        progress("Loading questions from local bank")
    subject = ctx.get("subject") or SUBJECTS[0]
    avail_forms = forms_of(subject)
    form = ctx.get("form") or ("Form 4" if "Form 4" in avail_forms else avail_forms[0])
    chapter = ctx.get("chapter") or ""
    topic = str(ctx.get("topic") or "").strip()
    difficulty = str(ctx.get("difficulty") or "All")
    filter_diff = difficulty.lower() not in ("all", "mixed", "")
    exclude_set = {normalize_q_key(x) for x in (ctx.get("exclude_questions") or [])}
    source_text = ctx.get("source_text") or ""
    has_book = bool(source_text)
    page_tokens = _parse_source_pages(source_text) if has_book else {}

    entries = _collect_entries(subject, form, chapter)
    if not entries:
        raise ValueError(f"No pre-generated questions found for {subject} ({form}"
                         + (f", {chapter}" if chapter else "") + ").")

    # Build scored candidates across all selected chapters
    candidates = []
    for ch_name, entry in entries:
        for raw_q in entry.get("mcq", []):
            combined = " ".join([
                str(raw_q.get("question", "")),
                " ".join(str(v) for v in (raw_q.get("options") or {}).values()),
                str(raw_q.get("explanation", "")),
                ch_name,
            ])
            t_score = _topic_score(combined, topic)
            pages, b_score = _match_textbook_pages(combined, page_tokens) if has_book else ([], 0)
            diff_match = (1 if str(raw_q.get("difficulty", "")).lower() == difficulty.lower() else 0) if filter_diff else 0
            unseen = 0 if normalize_q_key(raw_q.get("question", "")) in exclude_set else 1
            candidates.append({
                "chapter": ch_name,
                "raw": raw_q,
                "pages": pages,
                "b_score": b_score,
                "t_score": t_score,
                "diff_match": diff_match,
                "unseen": unseen,
                "rand": random.random(),
            })

    if not candidates:
        raise ValueError(f"No MCQ questions available for {subject} ({form}).")

    # Rank candidates: topic match -> textbook overlap -> requested difficulty -> unseen first -> random order
    candidates.sort(key=lambda c: (-c["t_score"], -c["b_score"], -c["diff_match"], -c["unseen"], c["rand"]))

    if not chapter and len(entries) > 1:
        # Mixed mode: spread questions across different chapters first
        by_chapter: dict[str, list[dict]] = {}
        for c in candidates:
            by_chapter.setdefault(c["chapter"], []).append(c)
        ch_order = list(by_chapter.keys())
        if not topic and not has_book:
            random.shuffle(ch_order)
        picked = []
        round_idx = 0
        while len(picked) < count:
            added = False
            for ch_name in ch_order:
                bucket = by_chapter[ch_name]
                if round_idx < len(bucket):
                    picked.append(bucket[round_idx])
                    added = True
                    if len(picked) >= count:
                        break
            if not added:
                break
            round_idx += 1
    else:
        picked = candidates[:count]

    # When textbook mode is used and no keyword matched a specific page, fall back to first available page
    fallback_pages = sorted(page_tokens.keys())[:1] if page_tokens else []
    questions = []
    for c in picked:
        pages = c["pages"] or (fallback_pages if has_book else [])
        questions.append(_format_mcq(c["raw"], check=check, matched_pages=pages, has_book=has_book,
                                     chapter_name=c["chapter"]))

    if progress:
        progress("Done")
    return {"questions": questions, "changes": [] if check else None, "errors": []}


# ---------- Subjective loading & local marking ----------

def generate_subjective(progress=None, **ctx) -> dict:
    """Load a subjective (structured/essay) question from the local question bank."""
    if progress:
        progress("Loading subjective question from local bank")
    subject = ctx.get("subject") or SUBJECTS[0]
    avail_forms = forms_of(subject)
    form = ctx.get("form") or ("Form 4" if "Form 4" in avail_forms else avail_forms[0])
    chapter = ctx.get("chapter") or ""
    topic = str(ctx.get("topic") or "").strip()
    difficulty = ctx.get("difficulty") or "Medium"
    source_text = ctx.get("source_text") or ""
    has_book = bool(source_text)
    page_tokens = _parse_source_pages(source_text) if has_book else {}

    entries = _collect_entries(subject, form, chapter)
    candidates = []
    for ch_name, entry in entries:
        for raw_s in entry.get("subjective", []):
            combined = " ".join([
                str(raw_s.get("question", "")),
                " ".join(raw_s.get("marking_scheme") or []),
                ch_name,
            ])
            t_score = _topic_score(combined, topic)
            pages, b_score = _match_textbook_pages(combined, page_tokens) if has_book else ([], 0)
            diff_match = 1 if str(raw_s.get("difficulty", "")).lower() == difficulty.lower() else 0
            candidates.append({
                "raw": raw_s,
                "pages": pages,
                "b_score": b_score,
                "t_score": t_score,
                "diff_match": diff_match,
                "rand": random.random(),
            })

    if not candidates:
        raise ValueError(f"No subjective questions available for {subject} ({form}"
                         + (f", {chapter}" if chapter else "") + ").")

    candidates.sort(key=lambda c: (-c["t_score"], -c["b_score"], -c["diff_match"], c["rand"]))
    chosen = candidates[0]
    raw = chosen["raw"]
    fallback_pages = sorted(page_tokens.keys())[:1] if page_tokens else []
    pages = chosen["pages"] or (fallback_pages if has_book else list(raw.get("source_pages") or []))

    if progress:
        progress("Done")
    return {
        "question": str(raw["question"]),
        "total_marks": max(1, int(raw.get("total_marks", 10))),
        "marking_scheme": [str(p) for p in (raw.get("marking_scheme") or [])],
        "model_answer": str(raw.get("model_answer", "")),
        "source_pages": pages,
    }


_PART_RE = re.compile(r"^\s*(\([a-z]\)(?:\s*\([ivx]+\))?)", re.IGNORECASE)
_MARKS_RE = re.compile(r"[\[\(](\d+)\s*mark(?:s|ah)?[\]\)]", re.IGNORECASE)


def _split_student_parts(answer: str) -> dict[str, str]:
    """Split a student's answer by part labels like (a), (b)(i) when present."""
    parts: dict[str, str] = {}
    matches = list(re.finditer(r"(\([a-z]\)(?:\s*\([ivx]+\))?)", answer, re.IGNORECASE))
    if not matches:
        return parts
    for i, m in enumerate(matches):
        label = re.sub(r"\s+", "", m.group(1).lower())
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(answer)
        parts[label] = (parts.get(label, "") + " " + answer[start:end]).strip()
    return parts


def _expand_scheme(scheme: list[str]) -> list[tuple[str, int, str]]:
    """Expand scheme entries into (part_label, marks, display_text) tuples."""
    expanded: list[tuple[str, int, str]] = []
    for item in scheme:
        pm = _PART_RE.match(item)
        part_label = re.sub(r"\s+", "", pm.group(1).lower()) if pm else "(a)"
        rest = _PART_RE.sub("", item).strip()
        # If one line bundles multiple `[1 mark]` clauses separated by `;`, split them cleanly
        clauses = [c.strip() for c in rest.split(";") if c.strip()]
        if len(clauses) > 1 and sum(1 for c in clauses if _MARKS_RE.search(c)) >= 2:
            for clause in clauses:
                nums = [int(n) for n in _MARKS_RE.findall(clause)]
                pts = sum(nums) if nums else 1
                expanded.append((part_label, pts, f"{part_label} {clause}"))
        else:
            nums = [int(n) for n in _MARKS_RE.findall(item)]
            pts = sum(nums) if nums else 1
            expanded.append((part_label, pts, item))
    return expanded


def mark_subjective(subject: str, form: str, language: str, question: dict, student_answer: str,
                    progress=None) -> dict:
    """Offline rubric-based marking against the question's SPM marking scheme."""
    if progress:
        progress("Marking answer against SPM marking scheme")
    total = max(1, int(question.get("total_marks", 10)))
    scheme = [str(p) for p in (question.get("marking_scheme") or [])]
    expanded = _expand_scheme(scheme)
    answer_clean = str(student_answer or "").strip()
    full_tokens = _tokens(answer_clean)
    part_map = _split_student_parts(answer_clean)

    points_earned: list[str] = []
    points_missed: list[str] = []
    part_earned: dict[str, int] = {}
    part_possible: dict[str, int] = {}
    part_order: list[str] = []
    raw_earned = 0
    raw_possible = 0

    for part_label, pts, display_item in expanded:
        raw_possible += pts
        if part_label not in part_possible:
            part_order.append(part_label)
            part_possible[part_label] = 0
            part_earned[part_label] = 0
        part_possible[part_label] += pts

        # Strip part label and [N marks] tag before extracting key terms
        body = _MARKS_RE.sub("", _PART_RE.sub("", display_item)).strip()
        key_toks = _tokens(body)

        # Match against the matching part if the student labelled it, else against full answer
        scope_text = part_map.get(part_label) or part_map.get(part_label[:3]) or answer_clean
        scope_tokens = _tokens(scope_text) | full_tokens

        hits = key_toks & scope_tokens
        ratio = (len(hits) / len(key_toks)) if key_toks else 0.0
        # Award marks based on keyword coverage of this rubric point
        if not key_toks:
            earned_here = pts if len(full_tokens) >= 4 else 0
        elif ratio >= 0.45 or (len(hits) >= 3 and ratio >= 0.30) or (len(key_toks) <= 2 and len(hits) >= 1):
            earned_here = pts
        elif pts >= 2 and (ratio >= 0.25 or len(hits) >= 2):
            earned_here = max(1, pts // 2)
        else:
            earned_here = 0

        if earned_here > 0:
            raw_earned += earned_here
            part_earned[part_label] += earned_here
            points_earned.append(display_item)
        else:
            points_missed.append(display_item)

    if raw_possible > 0 and raw_possible != total:
        score = round(raw_earned * total / raw_possible)
    else:
        score = raw_earned
    score = max(0, min(score, total))

    part_scores = [f"{p} {part_earned[p]}/{part_possible[p]}" for p in part_order]
    pct = round(score / total * 100) if total else 0
    is_bm = str(language).lower().startswith("bahasa")
    if is_bm:
        if pct >= 80:
            tone = "Cemerlang! Jawapan anda merangkumi kebanyakan isi penting dalam skema pemarkahan."
        elif pct >= 50:
            tone = "Usaha yang baik! Beberapa isi penting telah dinyatakan, namun masih ada poin yang boleh ditambah."
        else:
            tone = "Teruskan usaha! Semak semula kata kunci dan fakta utama bagi topik ini."
        feedback = (
            f"{tone} Pemarkahan luar talian ini memadankan jawapan anda dengan kata kunci skema SPM "
            f"({len(points_earned)}/{len(expanded)} poin dipadankan). Sila bandingkan jawapan anda dengan "
            "skema pemarkahan dan jawapan contoh di bawah untuk semakan kendiri yang lebih tepat."
        )
    else:
        if pct >= 80:
            tone = "Great work! Your answer covers most of the key points in the SPM marking scheme."
        elif pct >= 50:
            tone = "Good effort! You captured several key points, with room to add more detail."
        else:
            tone = "Keep practising! Review the key terms and facts for this chapter."
        feedback = (
            f"{tone} This offline marker checks your answer against the SPM rubric keywords "
            f"({len(points_earned)}/{len(expanded)} scheme points matched). Compare your response with the "
            "marking scheme and model answer below to self-check full accuracy and phrasing."
        )

    if progress:
        progress("Done")
    return {
        "score": score,
        "total_marks": total,
        "part_scores": part_scores,
        "points_earned": points_earned,
        "points_missed": points_missed,
        "feedback": feedback,
    }


def validate_bank(path: Path | None = None) -> dict:
    """Verify every subject, form, and chapter in syllabus.CHAPTERS has 10 valid MCQs and >=1 subjective."""
    bank = load_bank(path)
    subjects_map = bank.get("subjects", {})
    issues = []
    checked_chapters = 0
    total_mcq = 0
    total_subj = 0

    for subject, forms in CHAPTERS.items():
        for form in forms_of(subject):
            for chapter in forms[form]:
                checked_chapters += 1
                entry = subjects_map.get(subject, {}).get(form, {}).get(chapter)
                if not entry:
                    issues.append(f"Missing chapter: {subject} | {form} | {chapter}")
                    continue
                mcqs = entry.get("mcq", [])
                subjs = entry.get("subjective", [])
                total_mcq += len(mcqs)
                total_subj += len(subjs)
                if len(mcqs) != 10:
                    issues.append(f"Expected 10 MCQs, got {len(mcqs)}: {subject} | {form} | {chapter}")
                for i, q in enumerate(mcqs, 1):
                    opts = q.get("options") or {}
                    if not (q.get("question") and set(opts) == set(LETTERS) and q.get("answer") in LETTERS
                            and q.get("explanation")):
                        issues.append(f"Invalid MCQ #{i}: {subject} | {form} | {chapter}")
                if not subjs:
                    issues.append(f"Missing subjective question: {subject} | {form} | {chapter}")
                else:
                    s = subjs[0]
                    if not (s.get("question") and s.get("marking_scheme") and s.get("model_answer")):
                        issues.append(f"Invalid subjective question: {subject} | {form} | {chapter}")

    return {
        "ok": not issues,
        "checked_chapters": checked_chapters,
        "total_mcq": total_mcq,
        "total_subjective": total_subj,
        "issues": issues,
    }


# ---------- Quick Revision Notes & Formula Sheets ----------

def _resolve_notes_path(path: Path | None = None) -> Path:
    if path is not None:
        return Path(path)
    if NOTES_PATH.exists():
        return NOTES_PATH
    root_fallback = Path(__file__).with_name("notes.json")
    if root_fallback.exists():
        return root_fallback
    return NOTES_PATH


def load_notes(path: Path | None = None) -> dict:
    """Load and cache the local revision notes JSON (reloads automatically if modified)."""
    target = _resolve_notes_path(path)
    if not target.exists():
        raise FileNotFoundError(
            f"Revision notes file not found at {target}. Please ensure data/notes.json "
            "(or notes.json in the app root) is uploaded."
        )
    mtime = target.stat().st_mtime
    if _notes_cache["data"] is None or _notes_cache["path"] != target or _notes_cache["mtime"] != mtime:
        data = json.loads(target.read_text(encoding="utf-8"))
        _notes_cache.update(mtime=mtime, path=target, data=data)
    return _notes_cache["data"]


def notes_available() -> bool:
    return _resolve_notes_path().exists()


def get_notes(subject: str, form: str, chapter: str = "") -> list[dict]:
    """Return revision notes for one chapter or all chapters of (subject, form) in syllabus order."""
    db = load_notes()
    form_map = db.get("subjects", {}).get(subject, {}).get(form, {})
    if not form_map:
        return []
    if chapter:
        entry = form_map.get(chapter)
        return [{"subject": subject, "form": form, "chapter": chapter, **entry}] if entry else []
    ordered = []
    for ch in CHAPTERS.get(subject, {}).get(form, list(form_map.keys())):
        if ch in form_map:
            ordered.append({"subject": subject, "form": form, "chapter": ch, **form_map[ch]})
    return ordered


def format_note_markdown(note: dict) -> str:
    """Format a chapter's revision note as a clean printable Markdown cheat sheet."""
    lines = [
        f"# {note.get('subject', '')} ({note.get('form', '')})",
        f"## {note.get('chapter', '')}",
        "",
        note.get("summary", ""),
        "",
    ]
    fms = note.get("formulas_or_rules") or []
    if fms:
        lines.append("### Key Formulas & Essential Rules")
        for f in fms:
            note_txt = f" — {f['note']}" if f.get("note") else ""
            lines.append(f"- **{f['name']}**: `{f['expression']}`{note_txt}")
        lines.append("")
    pts = note.get("key_points") or []
    if pts:
        lines.append("### Main Revision Points")
        for i, p in enumerate(pts, 1):
            lines.append(f"{i}. {p}")
        lines.append("")
    tips = note.get("exam_tips") or []
    if tips:
        lines.append("### SPM Exam Tips & Common Traps")
        for t in tips:
            lines.append(f"- {t}")
        lines.append("")
    return "\n".join(lines)


def validate_notes(path: Path | None = None) -> dict:
    """Verify every subject, form, and chapter in syllabus.CHAPTERS has valid revision notes."""
    db = load_notes(path)
    subjects_map = db.get("subjects", {})
    issues = []
    checked = 0
    total_formulas = 0
    total_points = 0
    for subject, forms in CHAPTERS.items():
        for form in forms_of(subject):
            for chapter in forms[form]:
                checked += 1
                entry = subjects_map.get(subject, {}).get(form, {}).get(chapter)
                if not entry:
                    issues.append(f"Missing note: {subject} | {form} | {chapter}")
                    continue
                pts = entry.get("key_points") or []
                fms = entry.get("formulas_or_rules") or []
                tips = entry.get("exam_tips") or []
                total_points += len(pts)
                total_formulas += len(fms)
                if not (entry.get("summary") and len(pts) >= 4 and len(fms) >= 2 and len(tips) >= 1):
                    issues.append(f"Incomplete note: {subject} | {form} | {chapter}")
    return {
        "ok": not issues,
        "checked_chapters": checked,
        "total_points": total_points,
        "total_formulas": total_formulas,
        "issues": issues,
    }
