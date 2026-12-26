"""Read KSSM textbook PDFs: chapter bookmarks and the text of chosen pages.

Used two ways:
- app.py (on your computer) reads PDFs you put in the local `textbooks` folder.
- streamlit_app.py reads a PDF the student uploads. It is held in memory for that
  student's session only, and is never saved or shared.
Used to match pre-generated local questions against the pages you choose.
"""
import io
import os
from functools import lru_cache
from pathlib import Path

from pypdf import PdfReader

TEXTBOOK_DIR = Path(os.getenv("TEXTBOOK_DIR") or Path(__file__).with_name("textbooks"))
MAX_PAGES = int(os.getenv("TEXTBOOK_MAX_PAGES", "120"))
MAX_CHARS = int(os.getenv("TEXTBOOK_MAX_CHARS", "400000"))  # about 100k tokens
MIN_TEXT_CHARS = 300


class TextbookError(ValueError):
    pass


# ---------- working on any opened PDF ----------

def open_pdf_bytes(data: bytes) -> PdfReader:
    try:
        return PdfReader(io.BytesIO(data))
    except Exception as e:  # noqa: BLE001
        raise TextbookError(f"Could not open this PDF: {e}") from e


def sections_of(reader: PdfReader) -> list[dict]:
    """Chapters from the PDF's bookmarks (top level and one level down)."""
    pages = len(reader.pages)
    starts: list[tuple[int, str]] = []

    def walk(items, depth):
        for item in items:
            if isinstance(item, list):
                if depth < 1:
                    walk(item, depth + 1)
                continue
            try:
                page = reader.get_destination_page_number(item)
            except Exception:  # noqa: BLE001
                continue
            title = str(getattr(item, "title", "") or "").strip()
            if title and page is not None and page >= 0:
                starts.append((page, title))

    try:
        walk(reader.outline, 0)
    except Exception:  # noqa: BLE001
        starts = []

    starts.sort()
    sections = []
    for i, (start, title) in enumerate(starts):
        end = pages - 1
        for later_start, _ in starts[i + 1:]:
            if later_start > start:
                end = later_start - 1
                break
        sections.append({"title": title[:120], "start": start + 1, "end": end + 1})
    return sections


def _raw_text(reader: PdfReader, start: int, end: int) -> str:
    parts = []
    for i in range(start - 1, end):
        try:
            text = reader.pages[i].extract_text() or ""
        except Exception:  # noqa: BLE001
            text = ""
        if text.strip():
            parts.append(f"[Page {i + 1}]\n{text.strip()}")
    return "\n\n".join(parts)


def check_range(total: int, start: int, end: int) -> None:
    if not (1 <= start <= end <= total):
        raise TextbookError(f"Pages must be between 1 and {total}, with 'from' not after 'to'.")
    if end - start + 1 > MAX_PAGES:
        raise TextbookError(f"Please choose {MAX_PAGES} pages or fewer at a time.")


def finish_text(text: str) -> tuple[str, bool]:
    """Check there is real text, and cut it to the size limit. Returns (text, truncated)."""
    if len(text) < MIN_TEXT_CHARS:
        raise TextbookError(
            "Almost no text was found on those pages. The PDF may be scanned images, "
            "or the page numbers may be wrong (use the PDF viewer's page numbers)."
        )
    return text[:MAX_CHARS], len(text) > MAX_CHARS


def text_of(reader: PdfReader, start: int, end: int) -> tuple[str, bool]:
    """Text of pages start..end (1-based, inclusive), each marked [Page N]. Returns (text, truncated)."""
    check_range(len(reader.pages), start, end)
    return finish_text(_raw_text(reader, start, end))


# ---------- PDFs in the local textbooks folder (app.py) ----------

def list_books() -> list[str]:
    TEXTBOOK_DIR.mkdir(exist_ok=True)
    return sorted(p.name for p in TEXTBOOK_DIR.iterdir() if p.suffix.lower() == ".pdf" and p.is_file())


def _path(name: str) -> Path:
    # Only accept a plain file name that is actually in the folder (no paths).
    if name not in list_books():
        raise TextbookError("Textbook not found. Put the PDF in the textbooks folder and refresh.")
    return TEXTBOOK_DIR / name


@lru_cache(maxsize=8)
def _reader(name: str, mtime: float) -> PdfReader:  # mtime busts the cache if the file changes
    return PdfReader(str(TEXTBOOK_DIR / name))


def _open(name: str) -> PdfReader:
    path = _path(name)
    try:
        return _reader(name, path.stat().st_mtime)
    except Exception as e:  # noqa: BLE001
        raise TextbookError(f"Could not open {name}: {e}") from e


def book_info(name: str) -> dict:
    """Page count plus chapters taken from the PDF's bookmarks, if it has any."""
    reader = _open(name)
    return {"name": name, "pages": len(reader.pages), "sections": sections_of(reader)}


@lru_cache(maxsize=32)
def _extract(name: str, mtime: float, start: int, end: int) -> str:
    return _raw_text(_reader(name, mtime), start, end)


def get_pages_text(name: str, start: int, end: int) -> tuple[str, bool]:
    """Return (text, truncated) for PDF pages start..end (1-based, inclusive)."""
    reader = _open(name)
    check_range(len(reader.pages), start, end)
    return finish_text(_extract(name, _path(name).stat().st_mtime, start, end))
