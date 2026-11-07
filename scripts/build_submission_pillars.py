#!/usr/bin/env python3
"""
SEWA AI — Build Submission Pack Pillar Deliverables
Compiles standalone DOCX and PDF documents for each of the 4 Pillars in docs/clinical/submission_pack/
MARKING: FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
"""

import sys
from pathlib import Path
from build_clinical_validation_dossier import build_docx, build_pdf

BASE_DIR = Path(r"c:\sewa_extract")
SUB_PACK = BASE_DIR / "docs" / "clinical" / "submission_pack"
LOGO_PATH = BASE_DIR / "docs" / "assets" / "logo-horizontal-light.png"
MASTER_MD = SUB_PACK / "SEWA_AI_Clinical_Validation_Study_Master_Dossier.md"

with open(MASTER_MD, "r", encoding="utf-8") as f:
    master_text = f.read()

# Split master markdown into sections
header_common = """# SEWA AI — Clinical Validation Study Submission Dossier (SEWA-SHADOW-1)
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`
**Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd
**Effective Date**: 2026-11-07

---
"""

pillars = {
    "Pillar_1_HRA_REC_Ethics": {
        "title": "Pillar 1: NHS Research Ethics & Clinical Study Protocol (IRAS / REC Pack)",
        "file_prefix": "SEWA_SHADOW_1_Pillar_1_HRA_REC_Ethics_Pack",
        "search_start": "## Pillar 1: NHS Research Ethics & Clinical Study Protocol",
        "search_end": "## Pillar 2: NHS Trust Information Governance & Caldicott Pack"
    },
    "Pillar_2_Information_Governance_Caldicott": {
        "title": "Pillar 2: NHS Trust Information Governance & Caldicott Pack (DPIA & 8 Principles)",
        "file_prefix": "SEWA_SHADOW_1_Pillar_2_Caldicott_and_DPIA_Pack",
        "search_start": "## Pillar 2: NHS Trust Information Governance & Caldicott Pack",
        "search_end": "## Pillar 3: NHS Digital Clinical Safety (DCB0129 / DCB0160)"
    },
    "Pillar_3_Clinical_Safety_DCB0129_DCB0160": {
        "title": "Pillar 3: NHS Digital Clinical Safety Pack (DCB0129 CSCR & Hazard Log)",
        "file_prefix": "SEWA_SHADOW_1_Pillar_3_Clinical_Safety_DCB0129_Pack",
        "search_start": "## Pillar 3: NHS Digital Clinical Safety (DCB0129 / DCB0160)",
        "search_end": "## Pillar 4: Trust IT Deployment & PACS C-STORE Shadow Gateway"
    },
    "Pillar_4_Site_IT_and_Operations": {
        "title": "Pillar 4: Trust IT Deployment & PACS C-STORE Gateway Pack (Port 2762 mTLS)",
        "file_prefix": "SEWA_SHADOW_1_Pillar_4_Trust_IT_and_Operations_Pack",
        "search_start": "## Pillar 4: Trust IT Deployment & PACS C-STORE Shadow Gateway",
        "search_end": "## Study Site Commissioning & Readiness Checklist"
    }
}

for folder_name, meta in pillars.items():
    folder_path = SUB_PACK / folder_name
    folder_path.mkdir(parents=True, exist_ok=True)
    
    start_idx = master_text.find(meta["search_start"])
    end_idx = master_text.find(meta["search_end"])
    
    if start_idx != -1 and end_idx != -1:
        content = master_text[start_idx:end_idx].strip()
    elif start_idx != -1:
        content = master_text[start_idx:].strip()
    else:
        content = f"## {meta['title']}\nContent pending."

    full_md = header_common + "\n" + content + "\n\n---\n**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`\n"
    
    md_file = folder_path / f"{meta['file_prefix']}.md"
    docx_file = folder_path / f"{meta['file_prefix']}.docx"
    pdf_file = folder_path / f"{meta['file_prefix']}.pdf"
    
    with open(md_file, "w", encoding="utf-8") as f:
        f.write(full_md)
    print(f"Wrote {md_file.name}")
    
    build_docx(md_file, docx_file, LOGO_PATH)
    build_pdf(md_file, pdf_file, LOGO_PATH)
    print(f"Generated DOCX & PDF for {folder_name}")

print("ALL 4 SUBMISSION PILLARS GENERATED SUCCESSFULLY.")
