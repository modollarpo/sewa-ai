#!/usr/bin/env python3
"""
SEWA AI — Master Clinical Validation Study Dossier Generator
Builds both publication-grade DOCX and PDF formats from the master specification.
Applies official SEWA brand colors, embedded high-resolution logos, and statutory markings.

MARKING: FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
"""

import os
import sys
from pathlib import Path
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# ── Brand Palette (tokens.ts / brand.css) ──────────────────────────────────
COLOR_PRIMARY_HEX = "408D7B"      # SEWA clinical teal
COLOR_DARK_HEX = "2E6B5E"         # Deep steel teal
COLOR_ACCENT_HEX = "52B09A"       # Light teal highlight
COLOR_ZEBRA_HEX = "EAF4F1"        # Light zebra background
COLOR_MUTED_HEX = "6FA898"        # Metadata grey
COLOR_TEXT_HEX = "1E293B"         # Dark slate body text

RGB_PRIMARY = RGBColor(64, 141, 123)
RGB_DARK = RGBColor(46, 107, 94)
RGB_ACCENT = RGBColor(82, 176, 154)
RGB_MUTED = RGBColor(111, 168, 152)
RGB_TEXT = RGBColor(30, 41, 59)


def set_cell_background(cell, fill_hex):
    """Sets background color of a Word table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets cell padding in dxa (1 pt = 20 dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


import re

def clean_text(s):
    """Strip XML-incompatible ASCII control characters from string."""
    if not isinstance(s, str):
        return s
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', s)


def build_docx(md_path: Path, docx_path: Path, logo_path: Path):
    """Builds a formatted Word document adhering to NHS and SEWA branding."""
    doc = Document()

    # Page setup - A4 with 1-inch margins
    sections = doc.sections
    for s in sections:
        s.page_width = Inches(8.27)
        s.page_height = Inches(11.69)
        s.top_margin = Inches(0.8)
        s.bottom_margin = Inches(0.8)
        s.left_margin = Inches(0.8)
        s.right_margin = Inches(0.8)

    # Header and Footer
    header = doc.sections[0].header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun1 = hp.add_run("SEWA AI · Storegrill Inc Ltd   |   ")
    hrun1.font.name = "Arial"
    hrun1.font.size = Pt(8.5)
    hrun1.font.color.rgb = RGB_MUTED
    hrun2 = hp.add_run("SEWA-CLIN-DOSSIER-V2.0")
    hrun2.font.name = "Arial"
    hrun2.font.bold = True
    hrun2.font.size = Pt(8.5)
    hrun2.font.color.rgb = RGB_PRIMARY

    footer = doc.sections[0].footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    frun1 = fp.add_run("OFFICIAL-SENSITIVE  ·  FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.")
    frun1.font.name = "Arial"
    frun1.font.size = Pt(8)
    frun1.font.color.rgb = RGB_MUTED

    # ── Cover Page ───────────────────────────────────────────────────────────
    if logo_path.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(20)
        p_logo.paragraph_format.space_after = Pt(24)
        run_logo = p_logo.add_run()
        run_logo.add_picture(str(logo_path), width=Inches(3.2))

    p_badge = doc.add_paragraph()
    p_badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_badge = p_badge.add_run("OFFICIAL-SENSITIVE  |  NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER")
    r_badge.font.name = "Arial"
    r_badge.font.bold = True
    r_badge.font.size = Pt(9)
    r_badge.font.color.rgb = RGB_DARK
    p_badge.paragraph_format.space_after = Pt(12)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("SEWA-SHADOW-1\nClinical Validation Study Dossier")
    r_title.font.name = "Arial"
    r_title.font.bold = True
    r_title.font.size = Pt(24)
    r_title.font.color.rgb = RGB_PRIMARY
    p_title.paragraph_format.space_after = Pt(8)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run(
        "Multicenter Prospective Observational Shadow-Mode Clinical Validation of Multimodal "
        "Artificial Intelligence with Metacognitive Safety Gating for Acute Triage and Screening"
    )
    r_sub.font.name = "Arial"
    r_sub.font.size = Pt(12)
    r_sub.font.color.rgb = RGB_DARK
    p_sub.paragraph_format.space_after = Pt(24)

    # Metadata Card Table
    meta_table = doc.add_table(rows=5, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ("Document Identifier", "SEWA-CLIN-DOSSIER-V2.0 (Master Release)"),
        ("Governing Principle", "FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE."),
        ("Target Regulatory Milestone", "Progression from Pre-Clinical (TRL 5) to Prospective Clinical Validation (TRL 6)"),
        ("Sponsoring Institution", "SEWA AI Health Technologies / Storegrill Inc Ltd"),
        ("Adoption & Clinical Partners", "Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts"),
    ]
    for idx, (lbl, val) in enumerate(meta_data):
        row = meta_table.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Inches(2.2)
        c1.width = Inches(4.5)
        set_cell_background(c0, COLOR_ZEBRA_HEX)
        set_cell_background(c1, "FFFFFF")
        set_cell_margins(c0, 80, 80, 120, 120)
        set_cell_margins(c1, 80, 80, 120, 120)

        p0 = c0.paragraphs[0]
        r0 = p0.add_run(lbl)
        r0.font.name = "Arial"
        r0.font.bold = True
        r0.font.size = Pt(9.5)
        r0.font.color.rgb = RGB_DARK

        p1 = c1.paragraphs[0]
        r1 = p1.add_run(val)
        r1.font.name = "Arial"
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = RGB_TEXT

    doc.add_page_break()

    # ── Parse Markdown Content ──────────────────────────────────────────────
    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    lines = md_text.splitlines()
    in_code_block = False
    in_table = False
    table_lines = []

    def flush_table(tbl_lines):
        if not tbl_lines:
            return
        # Filter separator row
        cleaned_rows = []
        for line in tbl_lines:
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if all(set(p) <= {"-", ":", " "} for p in parts):
                continue
            cleaned_rows.append(parts)

        if not cleaned_rows:
            return

        cols_count = max(len(r) for r in cleaned_rows)
        tbl = doc.add_table(rows=len(cleaned_rows), cols=cols_count)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

        for r_idx, row_parts in enumerate(cleaned_rows):
            is_header = (r_idx == 0)
            row = tbl.rows[r_idx]
            for c_idx in range(cols_count):
                cell = row.cells[c_idx]
                val = row_parts[c_idx] if c_idx < len(row_parts) else ""
                val = val.replace("<br>", "\n").replace("&le;", "≤").replace("&ge;", "≥")
                set_cell_margins(cell, 80, 80, 100, 100)

                if is_header:
                    set_cell_background(cell, COLOR_DARK_HEX)
                elif r_idx % 2 == 1:
                    set_cell_background(cell, COLOR_ZEBRA_HEX)
                else:
                    set_cell_background(cell, "FFFFFF")

                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(clean_text(val))
                r.font.name = "Arial"
                r.font.size = Pt(8.5)
                if is_header:
                    r.font.bold = True
                    r.font.color.rgb = RGBColor(255, 255, 255)
                else:
                    r.font.color.rgb = RGB_TEXT

        p_after = doc.add_paragraph()
        p_after.paragraph_format.space_before = Pt(4)
        p_after.paragraph_format.space_after = Pt(6)

    for line in lines:
        stripped = line.strip()

        # Handle mermaid diagrams
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue

        # Handle tables
        if stripped.startswith("|") and stripped.endswith("|"):
            in_table = True
            table_lines.append(stripped)
            continue
        elif in_table:
            in_table = False
            flush_table(table_lines)
            table_lines = []

        if not stripped:
            continue

        # Headings
        if stripped.startswith("# "):
            # Skip top title as cover already has it
            continue
        elif stripped.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(stripped[3:])
            r.font.name = "Arial"
            r.font.bold = True
            r.font.size = Pt(14)
            r.font.color.rgb = RGB_PRIMARY
        elif stripped.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(clean_text(stripped[4:]))
            r.font.name = "Arial"
            r.font.bold = True
            r.font.size = Pt(11)
            r.font.color.rgb = RGB_DARK
        elif stripped.startswith("* ") or stripped.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            text = stripped[2:].replace("**", "").replace("*", "")
            r = p.add_run(clean_text(text))
            r.font.name = "Arial"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGB_TEXT
        elif stripped.startswith("1. ") or stripped.startswith("2. ") or stripped.startswith("3. ") or stripped.startswith("4. ") or stripped.startswith("5. ") or stripped.startswith("6. ") or stripped.startswith("7. ") or stripped.startswith("8. "):
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            idx_dot = stripped.find(". ")
            text = stripped[idx_dot + 2:].replace("**", "").replace("*", "")
            r = p.add_run(clean_text(text))
            r.font.name = "Arial"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGB_TEXT
        elif stripped.startswith("---"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run("_________________________________________________________________________________")
            r.font.name = "Arial"
            r.font.size = Pt(8)
            r.font.color.rgb = RGB_MUTED
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(5)
            text = stripped.replace("**", "").replace("*", "")
            r = p.add_run(clean_text(text))
            r.font.name = "Arial"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGB_TEXT

    if in_table:
        flush_table(table_lines)

    doc.save(str(docx_path))
    print(f"Successfully generated DOCX at {docx_path}")


def build_pdf(md_path: Path, pdf_path: Path, logo_path: Path):
    """Builds the corresponding ReportLab PDF using the existing gen_pdf engine."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    from reportlab.platypus import (
        BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, Image as RLImage, KeepTogether, PageBreak
    )
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.pdfmetrics import registerFontFamily

    # Fonts
    FONT_DIR = r"C:\Windows\Fonts"
    pdfmetrics.registerFont(TTFont("Arial", os.path.join(FONT_DIR, "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", os.path.join(FONT_DIR, "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Italic", os.path.join(FONT_DIR, "ariali.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-BoldItalic", os.path.join(FONT_DIR, "arialbi.ttf")))
    registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-BoldItalic")

    NAVY = colors.HexColor(f"#{COLOR_PRIMARY_HEX}")
    STEEL = colors.HexColor(f"#{COLOR_DARK_HEX}")
    ACCENT = colors.HexColor(f"#{COLOR_ACCENT_HEX}")
    LIGHT = colors.HexColor(f"#{COLOR_ZEBRA_HEX}")
    GREY = colors.HexColor(f"#{COLOR_MUTED_HEX}")

    ss = getSampleStyleSheet()
    def mk(name, **kw):
        base = dict(fontName="Arial", leading=14, textColor=colors.black)
        base.update(kw)
        return ParagraphStyle(name, **base)

    H1 = mk("H1", fontName="Arial-Bold", fontSize=15, leading=19, textColor=NAVY, spaceBefore=12, spaceAfter=6)
    H2 = mk("H2", fontName="Arial-Bold", fontSize=12, leading=16, textColor=STEEL, spaceBefore=10, spaceAfter=4)
    H3 = mk("H3", fontName="Arial-Bold", fontSize=10, leading=14, textColor=ACCENT, spaceBefore=7, spaceAfter=3)
    BODY = mk("BODY", fontSize=9, leading=13, alignment=TA_JUSTIFY, spaceAfter=4)
    CELL = mk("CELL", fontSize=7.5, leading=10)
    CELLB = mk("CELLB", fontSize=7.5, leading=10, fontName="Arial-Bold", textColor=colors.white)

    # Parser
    with open(md_path, "r", encoding="utf-8") as f:
        md = f.read()

    lines = md.split("\n")
    flow = []
    
    # Cover page in PDF
    if logo_path.exists():
        flow.append(Spacer(1, 15*mm))
        flow.append(RLImage(str(logo_path), width=75*mm, height=18.75*mm))
        flow.append(Spacer(1, 10*mm))

    flow.append(Paragraph("<font color='#2E6B5E'><b>OFFICIAL-SENSITIVE | NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER</b></font>", mk("B", alignment=TA_CENTER, fontSize=8.5, spaceAfter=8)))
    flow.append(Paragraph("<font color='#408D7B'><b>SEWA-SHADOW-1 Master Study Dossier</b></font>", mk("T", alignment=TA_CENTER, fontSize=20, leading=24, spaceAfter=6)))
    flow.append(Paragraph("<font color='#2E6B5E'>Multicenter Prospective Observational Shadow-Mode Clinical Validation</font>", mk("ST", alignment=TA_CENTER, fontSize=11, leading=15, spaceAfter=15)))
    flow.append(HRFlowable(width="100%", thickness=1.5, color=NAVY, spaceBefore=4, spaceAfter=15))
    flow.append(PageBreak())

    in_table = False
    tbl_lines = []
    in_code = False

    def sanitize(s: str) -> str:
        repl = {
            "→": "-&gt;", "≥": "&gt;=", "≤": "&lt;=", "✓": "[Yes]", "✗": "[No]", "·": "*",
            "&": "&amp;", "<": "&lt;", ">": "&gt;"
        }
        for k, v in repl.items():
            s = s.replace(k, v)
        # bold
        import re
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", s)
        return s

    def emit_table(rows):
        if not rows:
            return
        cleaned = []
        for r in rows:
            parts = [c.strip() for c in r.strip().strip("|").split("|")]
            if all(set(c) <= {"-", ":", " "} for c in parts):
                continue
            cleaned.append(parts)
        if not cleaned:
            return
        ncols = max(len(r) for r in cleaned)
        data = []
        for r_idx, r in enumerate(cleaned):
            row_data = []
            is_h = (r_idx == 0)
            for c_idx in range(ncols):
                val = r[c_idx] if c_idx < len(r) else ""
                val = sanitize(val.replace("<br>", " "))
                st = CELLB if is_h else CELL
                row_data.append(Paragraph(val, st))
            data.append(row_data)

        col_w = (175 * mm) / ncols
        t = Table(data, colWidths=[col_w]*ncols)
        t_style = [
            ("BACKGROUND", (0, 0), (-1, 0), STEEL),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ]
        for idx in range(1, len(data)):
            if idx % 2 == 1:
                t_style.append(("BACKGROUND", (0, idx), (-1, idx), LIGHT))
        t.setStyle(TableStyle(t_style))
        flow.append(t)
        flow.append(Spacer(1, 4*mm))

    for line in lines:
        st = line.strip()
        if st.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if st.startswith("|") and st.endswith("|"):
            in_table = True
            tbl_lines.append(st)
            continue
        elif in_table:
            in_table = False
            emit_table(tbl_lines)
            tbl_lines = []

        if not st:
            continue
        if st.startswith("# "):
            continue
        elif st.startswith("## "):
            flow.append(Paragraph(sanitize(st[3:]), H1))
        elif st.startswith("### "):
            flow.append(Paragraph(sanitize(st[4:]), H2))
        elif st.startswith("---"):
            flow.append(HRFlowable(width="100%", thickness=0.8, color=ACCENT, spaceBefore=4, spaceAfter=6))
        else:
            flow.append(Paragraph(sanitize(st), BODY))

    if in_table:
        emit_table(tbl_lines)

    # Deco function
    def deco(canvas, doc):
        canvas.saveState()
        w, h = A4
        canvas.setFillColor(NAVY)
        canvas.rect(0, h-12*mm, w, 12*mm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Arial-Bold", 8.5)
        canvas.drawString(18*mm, h-8*mm, "SEWA AI  ·  Storegrill Inc Ltd")
        canvas.setFont("Arial", 7.5)
        canvas.drawRightString(w-18*mm, h-8*mm, "SEWA-CLIN-DOSSIER-V2.0")

        canvas.setStrokeColor(ACCENT)
        canvas.setLineWidth(0.6)
        canvas.line(18*mm, 10*mm, w-18*mm, 10*mm)
        canvas.setFillColor(GREY)
        canvas.setFont("Arial", 7)
        canvas.drawString(18*mm, 6.5*mm, "OFFICIAL-SENSITIVE · FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.")
        canvas.drawRightString(w-18*mm, 6.5*mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = BaseDocTemplate(
        str(pdf_path), pagesize=A4,
        leftMargin=18*mm, rightMargin=18*mm,
        topMargin=18*mm, bottomMargin=14*mm,
        title="SEWA-SHADOW-1 Clinical Validation Study Master Dossier",
        author="Storegrill Inc Ltd"
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=deco)])
    doc.build(flow)
    print(f"Successfully generated PDF at {pdf_path}")


if __name__ == "__main__":
    base_dir = Path(r"c:\sewa_extract")
    md = base_dir / "docs" / "clinical" / "SEWA_AI_Clinical_Validation_Study_Master_Dossier.md"
    docx_out = base_dir / "docs" / "clinical" / "SEWA_AI_Clinical_Validation_Study_Master_Dossier.docx"
    pdf_out = base_dir / "docs" / "clinical" / "SEWA_AI_Clinical_Validation_Study_Master_Dossier.pdf"
    logo = base_dir / "docs" / "assets" / "logo-horizontal-light.png"

    print("Building DOCX...")
    build_docx(md, docx_out, logo)
    print("Building PDF...")
    build_pdf(md, pdf_out, logo)
    print("ALL BUILD ARTIFACTS COMPLETED SUCCESSFULLY.")
