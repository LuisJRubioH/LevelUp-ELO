"""
api/pdf_render.py
=================
HTML to PDF with PyMuPDF's Story: the records (spec 006 AC) and the institutions' reports (IF).
"""

import io


def html_pdf(html_text: str, css: str, paper: str = "a4-l") -> bytes:
    try:
        import pymupdf
    except ImportError:  # PyMuPDF before 1.24.3 names its module fitz only
        import fitz as pymupdf

    story = pymupdf.Story(html=html_text, user_css=css)
    buffer = io.BytesIO()
    writer = pymupdf.DocumentWriter(buffer)
    page = pymupdf.paper_rect(paper)
    where = page + (36, 36, -36, -36)
    more = True
    while more:
        device = writer.begin_page(page)
        more, _ = story.place(where)
        story.draw(device)
        writer.end_page()
    writer.close()
    return buffer.getvalue()
