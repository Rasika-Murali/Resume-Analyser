"""
utils.py
--------
Utility/helper functions used across the AI Resume Analyzer app:
  - PDF text extraction (via pdfplumber)
  - Text cleaning
  - Word count & estimated reading time
  - Basic input validation

Keeping these in a separate module keeps app.py focused on UI/orchestration
and analyzer.py focused on the actual NLP/scoring logic.
"""

import re
from io import BytesIO
import pdfplumber


MAX_UPLOAD_SIZE_MB = 10
PDF_HEADER = b"%PDF-"


def _read_uploaded_file_bytes(uploaded_file) -> bytes:
    """Read bytes from a Streamlit upload or any file-like PDF object."""
    if uploaded_file is None:
        return b""

    if isinstance(uploaded_file, bytes):
        return uploaded_file

    if hasattr(uploaded_file, "getvalue"):
        return uploaded_file.getvalue()

    if hasattr(uploaded_file, "read"):
        try:
            uploaded_file.seek(0)
        except (AttributeError, OSError):
            pass
        data = uploaded_file.read()
        try:
            uploaded_file.seek(0)
        except (AttributeError, OSError):
            pass
        return data

    return b""


def _normalize_pdf_bytes(pdf_bytes: bytes) -> bytes:
    """Trim any leading bytes before the PDF header."""
    header_index = pdf_bytes.find(PDF_HEADER, 0, 1024)
    if header_index > 0:
        return pdf_bytes[header_index:]
    return pdf_bytes


def validate_uploaded_pdf(
    uploaded_file,
    max_size_mb: int = MAX_UPLOAD_SIZE_MB,
    file_name: str = "",
) -> str:
    """
    Validate the uploaded resume before attempting text extraction.

    Returns an empty string when the upload looks usable, otherwise a
    user-facing error message.
    """
    if uploaded_file is None:
        return "Please upload a PDF resume before analyzing."

    file_name = file_name or getattr(uploaded_file, "name", "resume.pdf")
    if not file_name.lower().endswith(".pdf"):
        return "Only PDF resumes are supported. Please upload a .pdf file."

    file_size = getattr(uploaded_file, "size", None)
    max_size_bytes = max_size_mb * 1024 * 1024
    if file_size is not None and file_size > max_size_bytes:
        return f"PDF is too large. Please upload a file under {max_size_mb} MB."

    pdf_bytes = _read_uploaded_file_bytes(uploaded_file)
    if not pdf_bytes:
        return "The uploaded PDF appears to be empty. Please choose another file."

    if file_size is None and len(pdf_bytes) > max_size_bytes:
        return f"PDF is too large. Please upload a file under {max_size_mb} MB."

    if pdf_bytes.find(PDF_HEADER, 0, 1024) == -1:
        return "This file does not look like a valid PDF. Please upload a real PDF file."

    return ""


def extract_text_from_pdf(uploaded_file, file_name: str = "") -> str:
    """
    Extract raw text from an uploaded PDF file (Streamlit's UploadedFile object).

    Args:
        uploaded_file: a file-like object provided by st.file_uploader

    Returns:
        str: concatenated text extracted from every page of the PDF.

    Raises:
        ValueError: if no extractable text is found (e.g. scanned/image-only PDF).
    """
    validation_error = validate_uploaded_pdf(uploaded_file, file_name=file_name)
    if validation_error:
        raise ValueError(validation_error)

    pdf_bytes = _normalize_pdf_bytes(_read_uploaded_file_bytes(uploaded_file))
    text_chunks = []
    try:
        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text(x_tolerance=1, y_tolerance=3)
                if page_text:
                    text_chunks.append(page_text)
    except Exception as exc:
        # Re-raise with a clearer, user-facing message; app.py will catch this.
        raise ValueError(f"Could not read PDF file. Details: {exc}") from exc

    full_text = "\n".join(text_chunks).strip()

    if not full_text:
        raise ValueError(
            "No readable text was found in this PDF. "
            "It may be a scanned/image-based document without a text layer."
        )

    return full_text


def clean_text(text: str) -> str:
    """
    Normalize text for NLP processing:
      - lowercase
      - remove excess whitespace
      - strip non-alphanumeric noise (keep basic punctuation like + and #
        since they matter for skills like 'C++' or 'C#')

    Args:
        text: raw input text

    Returns:
        str: cleaned text
    """
    if not text:
        return ""

    text = text.lower()
    # Keep letters, numbers, spaces, and a few symbols relevant to tech skills.
    text = re.sub(r"[^a-z0-9\s\+\#\.\-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def word_count(text: str) -> int:
    """Return the number of words in the given text."""
    if not text:
        return 0
    return len(text.split())


def estimated_reading_time(words: int, wpm: int = 200) -> int:
    """
    Estimate reading time in minutes, rounded up to the nearest minute
    (minimum of 1 minute for any non-empty text).

    Args:
        words: total word count
        wpm: assumed reading speed, words per minute (default 200)

    Returns:
        int: estimated reading time in minutes
    """
    if words <= 0:
        return 0
    minutes = words / wpm
    return max(1, round(minutes))


def validate_inputs(resume_text: str, jd_text: str) -> str:
    """
    Validate that both resume and job description text are usable.

    Args:
        resume_text: extracted resume text
        jd_text: pasted job description text

    Returns:
        str: empty string if valid, otherwise an error message describing
             the problem.
    """
    if not resume_text or not resume_text.strip():
        return "Resume text is empty. Please upload a valid PDF resume."

    if not jd_text or not jd_text.strip():
        return "Job description is empty. Please paste a job description."

    if len(jd_text.strip().split()) < 10:
        return "Job description seems too short. Please paste the full JD for accurate results."

    return ""
