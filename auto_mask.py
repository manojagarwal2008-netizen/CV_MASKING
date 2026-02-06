import re
import fitz  # PyMuPDF
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

# ================= WATERMARK TEXT =================

WATERMARK_TEXT = "ECOMM CONSULTANCY"

# ================= REGEX PATTERNS =================

PHONE_PATTERN = re.compile(r"(\+91[\-\s]?)?[6-9]\d{9}")
EMAIL_PATTERN = re.compile(r"\b[\w\.-]+@[\w\.-]+\.\w+\b")
LINKEDIN_PATTERN = re.compile(r"(https?://)?(www\.)?linkedin\.com/[^\s]+")
FACEBOOK_PATTERN = re.compile(r"(https?://)?(www\.)?facebook\.com/[^\s]+")

# ================= WORD WATERMARK (FOOTER) =================


def add_watermark_docx(doc_path):
    doc = Document(doc_path)
    footer = doc.sections[0].footer

    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = p.add_run(WATERMARK_TEXT)
    run.bold = True
    run.font.size = Pt(24)     # visible but not intrusive

    doc.save(doc_path)

# ================= PDF WATERMARK =================


def add_watermark_pdf_page(page):
    rect = fitz.Rect(
        40,
        page.rect.height / 2 - 30,
        page.rect.width - 40,
        page.rect.height / 2 + 30
    )

    page.insert_textbox(
        rect,
        WATERMARK_TEXT,
        fontsize=32,
        fontname="helv",
        align=fitz.TEXT_ALIGN_CENTER,
        color=(0.75, 0.75, 0.75),
        overlay=True
    )

# ================= PDF MASKING =================


def mask_pdf(input_path, output_path):
    doc = fitz.open(input_path)

    for page in doc:
        # Watermark first
        add_watermark_pdf_page(page)

        text = page.get_text("text")
        for pattern in (PHONE_PATTERN, EMAIL_PATTERN, LINKEDIN_PATTERN, FACEBOOK_PATTERN):
            for match in pattern.finditer(text):
                for area in page.search_for(match.group()):
                    page.add_redact_annot(area, fill=(0, 0, 0))

        page.apply_redactions()

    doc.save(output_path, garbage=4, deflate=True)
    doc.close()

# ================= WORD MASKING =================


def mask_docx(input_path, output_path):
    doc = Document(input_path)

    for para in doc.paragraphs:
        para.text = PHONE_PATTERN.sub("******", para.text)
        para.text = EMAIL_PATTERN.sub("******", para.text)
        para.text = LINKEDIN_PATTERN.sub("******", para.text)
        para.text = FACEBOOK_PATTERN.sub("******", para.text)

    doc.save(output_path)

    # ✅ Add footer watermark AFTER masking
    add_watermark_docx(output_path)
