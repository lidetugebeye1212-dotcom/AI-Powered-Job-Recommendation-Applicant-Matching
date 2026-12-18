import os
import re
import xml.etree.ElementTree as ET
import zipfile

from .skill_extractor import extract_skills
from .text_preprocessing import clean_text

SECTION_HEADERS = {
    "education": ("education", "academic", "qualifications"),
    "experience": ("experience", "employment", "work history", "career"),
    "certifications": ("certifications", "certificates", "licenses"),
}


def _extract_docx_text(file_path: str) -> str:
    """Extract paragraph text from a DOCX archive using Python's stdlib."""
    with zipfile.ZipFile(file_path, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            raise ValueError("Invalid DOCX file: missing word/document.xml.")
        xml_bytes = zf.read("word/document.xml")

    root = ET.fromstring(xml_bytes)
    paragraphs = []
    for para in root.iter():
        if para.tag.endswith("}p"):
            texts = [node.text for node in para.iter() if node.tag.endswith("}t") and node.text]
            if texts:
                paragraphs.append("".join(texts))
    return "\n".join(paragraphs)


def _extract_pdf_text(file_path: str) -> str:
    """Extract text from PDF using PyMuPDF/pypdf if available, else fallback."""
    try:
        import fitz  # PyMuPDF

        with fitz.open(file_path) as doc:
            return "\n".join(page.get_text("text") for page in doc)
    except ImportError:
        pass

    try:
        from pypdf import PdfReader

        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except ImportError:
        pass

    # Pure-Python fallback for uncompressed text streams in simple PDFs
    with open(file_path, "rb") as fh:
        raw = fh.read()
    chunks = re.findall(rb"\(([^()]{2,})\)\s*Tj", raw)
    if chunks:
        return "\n".join(c.decode("latin-1", errors="ignore") for c in chunks)

    # Last-resort ASCII text extraction
    ascii_runs = re.findall(rb"[A-Za-z0-9 ,.;:+\-/#()@]{6,}", raw)
    filtered = [
        r.decode("latin-1", errors="ignore")
        for r in ascii_runs
        if not r.startswith((b"PDF-", b"endobj", b"endstream", b"xref"))
    ]
    return "\n".join(filtered)


def extract_text_from_file(file_path: str) -> str:
    """Extract raw text from a supported resume file (.pdf or .docx)."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".docx":
        raw = _extract_docx_text(file_path)
    elif ext == ".pdf":
        raw = _extract_pdf_text(file_path)
    else:
        raise ValueError(f"Unsupported resume file extension: {ext}")
    return clean_text(raw)


def _extract_section_lines(raw_text: str) -> dict[str, list[str]]:
    """Group resume lines under education, experience, and certifications headers."""
    sections = {"education": [], "experience": [], "certifications": []}
    current_section = None

    for line in raw_text.splitlines():
        normalized = line.strip().lower().rstrip(":")
        matched_header = False
        for section, keywords in SECTION_HEADERS.items():
            if normalized in keywords or any(normalized.startswith(k + " ") for k in keywords) and len(normalized) < 35:
                current_section = section
                matched_header = True
                break
        if matched_header:
            continue
        if current_section and len(line.strip()) > 2:
            sections[current_section].append(line.strip())

    return sections


def parse_resume_text(raw_text: str) -> dict:
    """Parse cleaned resume text into structured skills and sections."""
    cleaned = clean_text(raw_text)
    sections = _extract_section_lines(cleaned)
    return {
        "raw_text": cleaned,
        "skills": extract_skills(cleaned),
        "education": sections["education"],
        "experience": sections["experience"],
        "certifications": sections["certifications"],
    }
