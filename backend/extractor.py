from io import BytesIO
from statistics import mean

import regex as re
from docx import Document


def normalize_candidate_text(value: str) -> str:
    text = value.replace("\u00a0", " ").strip()
    text = re.sub(r"\s+", " ", text)
    return text.strip(" |,-")


def extract_pdf_with_pdfplumber(file_bytes: bytes) -> str:
    import pdfplumber

    pages = []
    with pdfplumber.open(BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text(x_tolerance=2, y_tolerance=3) or ""
            pages.append(page_text.strip())
    return "\n\n".join(page for page in pages if page)


def extract_pdf_with_pypdf(file_bytes: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(BytesIO(file_bytes))
    pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages.append(page_text.strip())

    return "\n\n".join(page for page in pages if page)


def extract_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file, keeping page order intact.

    Prefer pdfplumber for layout-aware extraction, but fall back to pypdf
    when the local environment blocks pdfplumber's native dependency chain.
    """
    try:
        return extract_pdf_with_pdfplumber(file_bytes)
    except Exception as exc:
        try:
            return extract_pdf_with_pypdf(file_bytes)
        except Exception as fallback_exc:
            raise RuntimeError(
                "PDF text extraction failed with both pdfplumber and the fallback parser."
            ) from fallback_exc


def extract_docx(file_bytes: bytes) -> str:
    """Extract text from a DOCX file including tables."""
    document = Document(BytesIO(file_bytes))
    parts = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            parts.append(text)

    for table in document.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip() for cell in row.cells if cell.text.strip()
            )
            if row_text:
                parts.append(row_text)

    return "\n".join(parts)


def extract_pdf_name_candidates(file_bytes: bytes) -> list[str]:
    """Return top-of-page large-text candidates that may contain the person's name."""
    try:
        import pdfplumber
    except Exception:
        return []

    try:
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            if not pdf.pages:
                return []

            page = pdf.pages[0]
            words = page.extract_words(
                x_tolerance=2,
                y_tolerance=3,
                extra_attrs=["size"],
            )
            if not words:
                return []

            top_limit = page.height * 0.35
            header_words = [word for word in words if float(word.get("top", 0)) <= top_limit]
            if not header_words:
                return []

            header_words.sort(key=lambda word: (round(float(word.get("top", 0)), 1), float(word.get("x0", 0))))
            line_groups: list[dict] = []

            for word in header_words:
                top = float(word.get("top", 0))
                size = float(word.get("size", 0) or 0)
                text = normalize_candidate_text(word.get("text", ""))
                if not text:
                    continue

                if line_groups and abs(line_groups[-1]["top"] - top) <= 4:
                    line_groups[-1]["words"].append((float(word.get("x0", 0)), text, size))
                    line_groups[-1]["sizes"].append(size)
                else:
                    line_groups.append(
                        {
                            "top": top,
                            "words": [(float(word.get("x0", 0)), text, size)],
                            "sizes": [size],
                        }
                    )

            candidates = []
            seen: set[str] = set()

            for group in line_groups:
                ordered_words = [item[1] for item in sorted(group["words"], key=lambda item: item[0])]
                line_text = normalize_candidate_text(" ".join(ordered_words))
                if not line_text or line_text.lower() in seen:
                    continue
                seen.add(line_text.lower())
                candidates.append(
                    {
                        "text": line_text,
                        "avg_size": mean(size for size in group["sizes"] if size),
                        "top": group["top"],
                    }
                )

            candidates.sort(key=lambda item: (-item["avg_size"], item["top"]))
            return [item["text"] for item in candidates[:5]]
    except Exception:
        return []


def extract_docx_name_candidates(file_bytes: bytes) -> list[str]:
    """Return early DOCX paragraphs with the strongest title-like formatting."""
    try:
        document = Document(BytesIO(file_bytes))
    except Exception:
        return []

    ranked = []
    order = 0

    for paragraph in document.paragraphs:
        text = normalize_candidate_text(paragraph.text)
        if not text:
            continue

        run_sizes = [
            run.font.size.pt
            for run in paragraph.runs
            if run.font.size is not None
        ]
        style_name = (paragraph.style.name if paragraph.style else "").lower()
        style_score = 0
        if "title" in style_name:
            style_score = 30
        elif "subtitle" in style_name:
            style_score = 24
        elif "heading 1" in style_name:
            style_score = 22
        elif "heading 2" in style_name:
            style_score = 18

        avg_size = mean(run_sizes) if run_sizes else 0
        score = avg_size + style_score
        ranked.append((score, order, text))
        order += 1

        if order >= 12:
            break

    ranked.sort(key=lambda item: (-item[0], item[1]))

    seen: set[str] = set()
    candidates: list[str] = []
    for _, _, text in ranked:
        lowered = text.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        candidates.append(text)
        if len(candidates) == 5:
            break

    return candidates


def clean_text(raw_text: str) -> str:
    """Normalize whitespace while preserving useful line boundaries."""
    text = raw_text or ""
    text = text.replace("\x00", " ").replace("\r", "\n").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = "\n".join(line.strip() for line in text.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
