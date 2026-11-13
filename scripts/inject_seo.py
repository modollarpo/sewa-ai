"""
Enterprise SEO Metadata Injector for sewaxai.health
Injects targeted SEO component into all public facing pages.
"""

import os
import re

PAGE_CONFIGS = [
    {
        "file": "frontend/src/pages/public/LandingPage.tsx",
        "title": "SEWA AI — Autonomous Emergency Head CT Triage & Clinical Safety Platform",
        "desc": "Autonomous non-contrast head CT triage for acute intracranial haemorrhage (ICH). Zero-label test-time domain adaptation (AdaBN), Split Conformal Risk Control, and 9-layer metacognition safety.",
        "path": "/",
        "keywords": [
            "autonomous head CT triage", "intracranial haemorrhage AI", "ICH triage", "emergency radiology AI",
            "stroke triage AI", "traumatic brain injury CT", "AdaBN domain adaptation", "Split Conformal Risk Control",
            "Masked HiResCAM", "NHS emergency CT triage", "DCB0129 clinical safety", "SEWA AI", "sewaxai.health"
        ]
    },
    {
        "file": "frontend/src/pages/public/ClinicalEvidencePage.tsx",
        "title": "Clinical Evidence & Validation Study Results | SEWA AI",
        "desc": "Empirical validation of SEWA AI on 486 external CQ500 head CT studies and 7,265 radiologist reports. AUROC 0.7596 external, calibrated FNR <= 5% under Split Conformal Risk Control.",
        "path": "/clinical-evidence",
        "keywords": [
            "clinical evidence head CT", "ICH triage validation", "CQ500 evaluation", "Split Conformal Risk Control FNR",
            "AdaBN external generalization", "Masked HiResCAM hit rate", "radiology AI validation", "SEWA AI evidence"
        ]
    },
    {
        "file": "frontend/src/pages/public/ClinicalValidationPage.tsx",
        "title": "Clinical Validation & Evaluation Protocol (SEWA-SHADOW-1) | SEWA AI",
        "desc": "SEWA-SHADOW-1: 1,200-patient prospective shadow-mode clinical evaluation protocol across West Midlands NHS acute hospital trusts. DCB0129/0160 clinical risk management.",
        "path": "/clinical-validation",
        "keywords": [
            "clinical validation protocol", "SEWA-SHADOW-1", "prospective shadow study", "NHS clinical trial radiology",
            "DCB0129 clinical safety case", "DCB0160 deployment", "REC IRB approval", "acute stroke pathway"
        ]
    },
    {
        "file": "frontend/src/pages/public/RegulatoryPage.tsx",
        "title": "Regulatory Roadmap & Medical Device Conformity | SEWA AI",
        "desc": "UK MDR 2002 / EU MDR Class IIa medical device compliance, MHRA designation, ISO 13485:2016 quality management, and CE mark pathway for emergency radiology AI software.",
        "path": "/regulatory",
        "keywords": [
            "UK MDR 2002", "EU MDR Class IIa", "MHRA medical device", "ISO 13485:2016", "IEC 62304", "ISO 14971",
            "SaMD regulatory roadmap", "CE mark radiology AI", "UKCA mark", "SEWA AI compliance"
        ]
    },
    {
        "file": "frontend/src/pages/public/NHSProcurementPage.tsx",
        "title": "NHS Procurement, DTAC & Framework Buying Guide | SEWA AI",
        "desc": "Enterprise NHS procurement guide: DTAC assessed, DSPT certified (8J210), DCB0129 compliant, Crown Commercial Service Spark and G-Cloud procurement frameworks.",
        "path": "/nhs-procurement",
        "keywords": [
            "NHS procurement radiology AI", "NHS DTAC assessment", "DSPT 8J210", "DCB0129", "CCS Spark framework",
            "G-Cloud 14", "NHS trust AI tender", "PACS broker integration", "Caldicott Guardian signoff"
        ]
    },
    {
        "file": "frontend/src/pages/public/NHSDSPTCompliancePage.tsx",
        "title": "NHS Data Security & Protection Toolkit (DSPT) Compliance | SEWA AI",
        "desc": "SEWA AI DSPT compliance record (ODS code 8J210). Standards Exceeded status across Caldicott principles, GDPR, Cyber Essentials Plus, and UK sovereign zero-PHI architecture.",
        "path": "/nhs-dspt-compliance",
        "keywords": [
            "NHS DSPT", "Data Security and Protection Toolkit", "ODS 8J210", "Standards Exceeded", "Caldicott compliance",
            "Cyber Essentials Plus", "NHS IG toolkit", "zero PHI cloud egress"
        ]
    },
    {
        "file": "frontend/src/pages/public/SolutionsPage.tsx",
        "title": "Emergency Radiology AI Solutions & Acute Stroke Workflows | SEWA AI",
        "desc": "End-to-end emergency radiology AI solutions for acute trauma centres, district general hospitals, and teleradiology networks. Sub-5-minute head CT triage and DICOM routing.",
        "path": "/solutions",
        "keywords": [
            "emergency radiology solutions", "acute stroke workflow AI", "trauma centre head CT", "teleradiology triage",
            "DICOM auto-routing", "NICE stroke guidance compliance", "radiology turnaround time reduction"
        ]
    },
    {
        "file": "frontend/src/pages/public/TechnicalWhitepaperPage.tsx",
        "title": "Technical Whitepaper — Metacognitive Safety & Autonomous Triage | SEWA AI",
        "desc": "In-depth engineering specification of SEWA AI: Test-Time AdaBN, Relative Mahalanobis OOD detection, Split Conformal Risk Control, Masked HiResCAM, and 9-layer metacognition engine.",
        "path": "/technical-whitepaper",
        "keywords": [
            "medical AI whitepaper", "test-time adaptive batch normalization", "Relative Mahalanobis distance",
            "Split Conformal Risk Control", "Masked HiResCAM", "epistemic uncertainty MC dropout", "UK patent application"
        ]
    },
    {
        "file": "frontend/src/pages/public/TrustCenterPage.tsx",
        "title": "Trust Center — Security, Privacy, Governance & Clinical Safety | SEWA AI",
        "desc": "SEWA AI Trust Center: SOC 2 Type II, ISO 27001, HIPAA, GDPR, UK Data Protection Act 2018, DCB0129 safety cases, and independent penetration testing reports.",
        "path": "/trust-center",
        "keywords": [
            "healthcare AI trust center", "SOC 2 Type II", "ISO 27001", "HIPAA compliance", "GDPR radiology AI",
            "DCB0129 clinical safety officer", "NHS cyber security", "data sovereignty UK South"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/TriageAI.tsx",
        "title": "TriageAI — Autonomous Emergency Head CT Haemorrhage Triage | SEWA AI",
        "desc": "TriageAI detects acute intracranial haemorrhage (ICH) subtypes (IPH, SDH, EDH, SAH, IVH) on non-contrast head CT in under 12 seconds with calibrated FNR <= 5%.",
        "path": "/products/triage-ai",
        "keywords": [
            "TriageAI", "head CT haemorrhage triage", "ICH detection software", "acute epidural haematoma AI",
            "subdural hematoma AI", "subarachnoid haemorrhage CT", "PACS worklist prioritization"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/UncertaintyAI.tsx",
        "title": "UncertaintyAI — Dual Epistemic & Aleatoric Uncertainty Estimation | SEWA AI",
        "desc": "UncertaintyAI quantifies prediction confidence via Monte Carlo dropout and noise monotonicity (rs = 0.9000), escalating degraded or noisy scans directly to human radiologists.",
        "path": "/products/uncertainty-ai",
        "keywords": [
            "UncertaintyAI", "epistemic uncertainty medical imaging", "aleatoric noise estimation", "MC dropout radiology",
            "CT radiation noise robustness", "motion artifact detection", "safe clinical AI escalation"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/MetacognitionAI.tsx",
        "title": "MetacognitionAI — 9-Layer Safety Engine & Negation Verification | SEWA AI",
        "desc": "MetacognitionAI provides secondary verification across 9 cognitive layers: report contradiction detection (95.78% recall, 1.04ms), anatomical bounds checking, and plausibility gates.",
        "path": "/products/metacognition-ai",
        "keywords": [
            "MetacognitionAI", "metacognitive AI safety", "clinical contradiction detection", "radiology report NLP negation",
            "medical AI guardrails", "secondary safety gate", "fail-safe clinical AI"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/ExplainableAI.tsx",
        "title": "ExplainableAI — Anatomically-Masked HiResCAM Explainability | SEWA AI",
        "desc": "ExplainableAI eliminates calvarial skull bone artifacts with Hounsfield-masked HiResCAM, delivering 43.83% pointing-game localisation against radiologist ground truth.",
        "path": "/products/explainable-ai",
        "keywords": [
            "ExplainableAI radiology", "anatomically masked HiResCAM", "Grad-CAM skull artifact removal",
            "pointing game hit rate", "radiology saliency map", "interpretable deep learning CT"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/VisionLanguageAI.tsx",
        "title": "VisionLanguageAI — Multimodal Structured Radiology Reporting | SEWA AI",
        "desc": "VisionLanguageAI synthesizes structured DICOM findings into draft radiologist reports adhering to Royal College of Radiologists (RCR) emergency head CT templates.",
        "path": "/products/vision-language-ai",
        "keywords": [
            "VisionLanguageAI", "radiology vision language model", "structured CT report generation",
            "RCR head CT reporting", "DICOM SR generation", "FHIR diagnostic report AI"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/MammographyAI.tsx",
        "title": "MammographyAI — Production INT8 Breast Cancer Screening Backbone | SEWA AI",
        "desc": "MammographyAI runs real EfficientNet-B0 INT8 quantized convolutional backbones (4.17MB) for ultra-low latency breast cancer detection and microcalcification screening.",
        "path": "/products/mammography-ai",
        "keywords": [
            "MammographyAI", "breast cancer AI screening", "mammography deep learning", "INT8 quantized neural network",
            "microcalcification detection", "breast density classification"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/RetinalAI.tsx",
        "title": "RetinalAI — Diabetic Retinopathy & Maculopathy Triage | SEWA AI",
        "desc": "RetinalAI runs lightweight INT8 EfficientNet-B0 models (4.16MB) for automated grading of diabetic retinopathy, macular edema, and retinal fundus pathology screening.",
        "path": "/products/retinal-ai",
        "keywords": [
            "RetinalAI", "diabetic retinopathy screening AI", "fundus image analysis", "macular edema grading",
            "retinal deep learning", "ophthalmology AI triage"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/PathologyAI.tsx",
        "title": "PathologyAI — Digital Whole Slide Histopathology AI | SEWA AI",
        "desc": "PathologyAI delivers gigapixel whole slide image (WSI) analysis, cell segmentation, tumor margin delineation, and digital immunohistochemistry scoring.",
        "path": "/products/pathology-ai",
        "keywords": [
            "PathologyAI", "digital pathology deep learning", "whole slide image analysis", "WSI cancer detection",
            "tumor margin segmentation", "histopathology AI"
        ]
    },
    {
        "file": "frontend/src/pages/public/products/SpecializedAI.tsx",
        "title": "SpecializedAI — Multi-Organ Emergency Diagnostic Pipelines | SEWA AI",
        "desc": "Specialized emergency AI backbones covering Pneumothorax (PTX), Pulmonary Embolism (PE), Tuberculosis (TB), and multi-compartment acute trauma triage.",
        "path": "/products/specialized-ai",
        "keywords": [
            "SpecializedAI", "pneumothorax detection AI", "pulmonary embolism CT angiography",
            "tuberculosis chest X-ray screening", "multi-organ trauma AI"
        ]
    },
    {
        "file": "frontend/src/pages/public/PricingPage.tsx",
        "title": "Pricing & Licensing Plans — Enterprise NHS & Private Healthcare | SEWA AI",
        "desc": "Transparent tiered pricing for NHS acute trusts, private hospital groups, and imaging networks. Per-scan volume discounts, pilot deployments, and ROI calculator.",
        "path": "/pricing",
        "keywords": [
            "radiology AI pricing", "NHS AI software license", "head CT triage cost", "hospital PACS AI subscription",
            "cloud radiology pricing", "enterprise healthcare software SaaS"
        ]
    },
    {
        "file": "frontend/src/pages/public/AfricaPricingPage.tsx",
        "title": "Global South & Africa Healthcare Equity Access Pricing | SEWA AI",
        "desc": "Equitable healthcare AI pricing for tertiary hospitals and trauma units across the Global South and Sub-Saharan Africa. Subsidized edge gateway deployments and local currency support.",
        "path": "/africa-pricing",
        "keywords": [
            "healthcare AI Global South", "Africa radiology AI pricing", "low resource trauma CT triage",
            "subsidized medical imaging software", "global health equity AI"
        ]
    },
    {
        "file": "frontend/src/pages/public/AboutPage.tsx",
        "title": "About SEWA AI — Mission, Clinical Leadership & Research Heritage | SEWA AI",
        "desc": "Learn about SEWA AI: founded by AI scientists and medical researchers to eliminate diagnostic delays in acute brain injury and deliver verifiable AI safety worldwide.",
        "path": "/about",
        "keywords": [
            "about SEWA AI", "medical AI founders", "acute stroke AI mission", "Coventry UK healthtech",
            "clinical AI research team", "sewaxai.health leadership"
        ]
    },
    {
        "file": "frontend/src/pages/public/ContactPage.tsx",
        "title": "Contact Us — Request Clinical Demo & Partnership Inquiries | SEWA AI",
        "desc": "Get in touch with SEWA AI clinical specialists, schedule a hospital shadow-mode pilot demonstration, or discuss commercial partnership and NHS procurement.",
        "path": "/contact",
        "keywords": [
            "contact SEWA AI", "request radiology AI demo", "NHS hospital partnership", "clinical trial collaboration",
            "sewaxai.health contact"
        ]
    },
    {
        "file": "frontend/src/pages/public/DownloadsPage.tsx",
        "title": "Downloads — Product Specifications, Whitepapers & Safety Cases | SEWA AI",
        "desc": "Download official SEWA AI documentation: DCB0129 Hazard Log, DTAC assessment summary, DICOM Conformance Statement, Clinical Evidence Compendium, and Whitepapers.",
        "path": "/downloads",
        "keywords": [
            "SEWA AI downloads", "DCB0129 hazard log download", "DICOM conformance statement",
            "radiology AI whitepaper PDF", "clinical evaluation report download"
        ]
    },
    {
        "file": "frontend/src/pages/public/DocsPage.tsx",
        "title": "Documentation & PACS/RIS Integration Guides | SEWA AI",
        "desc": "Comprehensive technical documentation for hospital IT: DICOM C-STORE, DIMSE, HL7 ORU/MDM, FHIR DiagnosticReport, and containerized on-premise edge gateway setup.",
        "path": "/docs",
        "keywords": [
            "SEWA AI documentation", "PACS integration guide", "DICOM C-STORE gateway", "HL7 ORU integration",
            "FHIR DiagnosticReport API", "hospital IT deployment guide"
        ]
    },
    {
        "file": "frontend/src/pages/public/SecurityPage.tsx",
        "title": "Security Architecture & Data Sovereignty | SEWA AI",
        "desc": "Zero-trust healthcare cloud security: AES-256 encryption at rest, TLS 1.3 in transit, UK South sovereign enclave, micro-segmentation, and zero PHI persistent retention.",
        "path": "/security",
        "keywords": [
            "healthcare AI security", "zero trust DICOM", "AES-256 medical data encryption",
            "UK South data sovereignty", "Caldicott 7 principles", "NHS cybersecurity"
        ]
    },
    {
        "file": "frontend/src/pages/public/GovernancePage.tsx",
        "title": "Clinical AI Governance & Algorithmic Ethics Framework | SEWA AI",
        "desc": "Our multi-stakeholder governance structure: independent Clinical Advisory Board, Caldicott Guardian oversight, algorithmic fairness audits, and continuous safety monitoring.",
        "path": "/governance",
        "keywords": [
            "clinical AI governance", "algorithmic ethics healthcare", "Caldicott Guardian oversight",
            "radiology AI safety board", "demographic bias audit head CT"
        ]
    },
    {
        "file": "frontend/src/pages/public/AISafetyPage.tsx",
        "title": "AI Safety Engineering & Autonomous Guardrails | SEWA AI",
        "desc": "Explore our defense-in-depth safety architecture: distribution shift detection, out-of-distribution rejection, conformal coverage guarantees, and fail-safe human-in-the-loop escalation.",
        "path": "/ai-safety",
        "keywords": [
            "AI safety engineering", "distribution shift detection", "OOD rejection radiology",
            "conformal prediction guarantee", "fail-safe medical AI", "human-in-the-loop triage"
        ]
    },
    {
        "file": "frontend/src/pages/public/PublicationsPage.tsx",
        "title": "Peer-Reviewed Publications & Clinical Manuscripts | SEWA AI",
        "desc": "Explore peer-reviewed scientific publications, conference preprints, and research manuscripts detailing the algorithms, validation studies, and safety architectures of SEWA AI.",
        "path": "/publications",
        "keywords": [
            "radiology AI research papers", "intracranial haemorrhage deep learning", "AdaBN journal publication",
            "conformal prediction clinical paper", "SEWA AI scientific publications"
        ]
    },
    {
        "file": "frontend/src/pages/public/ResearchPortal.tsx",
        "title": "Research Portal & Academic Clinical Collaborations | SEWA AI",
        "desc": "Collaborate with SEWA AI research lab: grant applications (NIHR, Innovate UK), multi-centre validation datasets, and federated learning consortiums.",
        "path": "/research",
        "keywords": [
            "medical AI research collaboration", "NIHR AI health and care award", "Innovate UK medtech",
            "federated learning hospital network", "academic radiology partnership"
        ]
    },
    {
        "file": "frontend/src/pages/public/DevelopersPage.tsx",
        "title": "Developer Portal & Healthcare API Ecosystem | SEWA AI",
        "desc": "Integrate SEWA AI into EHR, PACS, and teleradiology viewers. REST API, WebSockets, Python SDK, DICOMweb, and FHIR endpoints with sandbox testing environment.",
        "path": "/developers",
        "keywords": [
            "healthcare AI API", "radiology developer portal", "DICOMweb integration", "FHIR API endpoints",
            "Python medical AI SDK", "PACS AI webhook"
        ]
    },
    {
        "file": "frontend/src/pages/public/ApiDocsPage.tsx",
        "title": "API Reference — DICOM, REST & FHIR Specifications | SEWA AI",
        "desc": "Complete interactive API reference for SEWA AI: DICOM DIMSE/REST endpoints, authentication, webhook event schemas, and FHIR R4 DiagnosticReport payloads.",
        "path": "/api-docs",
        "keywords": [
            "SEWA AI API reference", "REST API docs radiology", "DICOM C-STORE API",
            "FHIR R4 DiagnosticReport specification", "webhook documentation"
        ]
    },
    {
        "file": "frontend/src/pages/public/PartnerPortalPage.tsx",
        "title": "Partner Portal & Technology Alliances | SEWA AI",
        "desc": "Partner with SEWA AI: OEM integrations for CT scanner manufacturers, PACS/RIS vendors, cloud hyperscalers, and regional distributor partnerships.",
        "path": "/partners",
        "keywords": [
            "radiology AI partner portal", "PACS vendor OEM partnership", "CT scanner AI integration",
            "healthtech distribution partner", "SEWA AI alliances"
        ]
    },
    {
        "file": "frontend/src/pages/public/PrivacyPolicyPage.tsx",
        "title": "Privacy Policy & GDPR/Data Protection Compliance | SEWA AI",
        "desc": "SEWA AI Privacy Policy: compliance with UK GDPR, EU GDPR, Data Protection Act 2018, and Caldicott Principles. Full patient data transparency and zero unauthorized data storage.",
        "path": "/privacy",
        "keywords": [
            "privacy policy radiology AI", "UK GDPR compliance", "EU GDPR medical data", "Caldicott principles",
            "patient data confidentiality", "zero retention imaging"
        ]
    },
    {
        "file": "frontend/src/pages/public/TermsPage.tsx",
        "title": "Terms of Service & Clinical Software Agreement | SEWA AI",
        "desc": "Terms of Service governing clinical and enterprise use of SEWA AI medical diagnostic support software, SaaS subscriptions, and hospital network integration.",
        "path": "/terms",
        "keywords": [
            "terms of service SEWA AI", "clinical software license agreement", "medical device SaaS terms",
            "NHS vendor terms", "healthcare software SLA"
        ]
    },
    {
        "file": "frontend/src/pages/public/CookiePolicyPage.tsx",
        "title": "Cookie Policy & Tracking Consent Management | SEWA AI",
        "desc": "Detailed explanation of cookie usage and privacy-preserving analytics on sewaxai.health. Essential cookies and opt-in preference management.",
        "path": "/cookie-policy",
        "keywords": [
            "cookie policy healthcare", "privacy analytics", "cookie consent", "GDPR cookie compliance"
        ]
    },
    {
        "file": "frontend/src/pages/public/AccessibilityPage.tsx",
        "title": "Accessibility Statement (WCAG 2.1 AA Compliance) | SEWA AI",
        "desc": "SEWA AI accessibility commitment: adherence to WCAG 2.1 Level AA standards, high-contrast clinical display support, screen reader compatibility, and keyboard navigation.",
        "path": "/accessibility",
        "keywords": [
            "accessibility statement", "WCAG 2.1 AA compliance", "NHS accessible information standard",
            "radiology viewer accessibility", "screen reader support"
        ]
    },
    {
        "file": "frontend/src/pages/public/CareersPage.tsx",
        "title": "Careers & Research Fellowships in Medical AI | SEWA AI",
        "desc": "Join SEWA AI: engineering, clinical safety, computer vision, and medical research roles developing life-saving AI diagnostics for emergency healthcare systems.",
        "path": "/careers",
        "keywords": [
            "medical AI careers", "radiology deep learning jobs", "healthtech engineer jobs UK",
            "clinical safety officer hiring", "SEWA AI careers"
        ]
    },
    {
        "file": "frontend/src/pages/public/PressPage.tsx",
        "title": "Press Room, News & Media Kit | SEWA AI",
        "desc": "Latest news, press releases, clinical trial announcements, partner releases, and official brand assets for SEWA AI.",
        "path": "/press",
        "keywords": [
            "SEWA AI press releases", "radiology AI news", "healthtech press kit", "NHS AI trial media"
        ]
    },
    {
        "file": "frontend/src/pages/public/ChangelogPage.tsx",
        "title": "Product Changelog & Software Release Notes | SEWA AI",
        "desc": "Complete release history and changelog for SEWA AI platform updates, model releases, PACS gateway improvements, and regulatory audit notes.",
        "path": "/changelog",
        "keywords": [
            "SEWA AI changelog", "medical software release notes", "model versioning IEC 62304",
            "PACS gateway updates"
        ]
    },
    {
        "file": "frontend/src/pages/public/SitemapPage.tsx",
        "title": "Sitemap & Public Navigation Index | SEWA AI",
        "desc": "Complete overview and directory of all public pages, clinical evidence resources, regulatory documentation, and developer tools on sewaxai.health.",
        "path": "/sitemap",
        "keywords": [
            "SEWA AI sitemap", "sewaxai.health index", "radiology AI directory", "clinical documentation index"
        ]
    },
    {
        "file": "frontend/src/pages/public/StatusPage.tsx",
        "title": "System Status & Service Uptime Monitoring | SEWA AI",
        "desc": "Live real-time operational status, API uptime, DICOM gateway latency, and service incident reporting across SEWA AI sovereign cloud enclaves.",
        "path": "/status",
        "keywords": [
            "SEWA AI system status", "healthcare API uptime", "DICOM gateway latency",
            "service operational health", "SLA monitoring"
        ]
    },
    {
        "file": "frontend/src/pages/public/RadiologySimulator.tsx",
        "title": "Interactive Emergency Radiology Simulator & CT Viewer | SEWA AI",
        "desc": "Experience SEWA AI in an interactive clinical simulator: view real head CT slices, examine masked HiResCAM saliency heatmaps, and test epistemic uncertainty escalation.",
        "path": "/simulator",
        "keywords": [
            "head CT simulator", "radiology viewer demo", "ICH triage simulation", "interactive CT explainability",
            "HiResCAM demo", "emergency radiology training"
        ]
    }
]

def inject_seo_into_file(cfg):
    file_path = cfg["file"]
    if not os.path.exists(file_path):
        print(f"[SKIP] File not found: {file_path}")
        return False

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Determine import relative path based on directory depth
    if "/products/" in file_path:
        seo_import = "import { SEO } from '../../../components/shared/SEO';"
    else:
        seo_import = "import { SEO } from '../../components/shared/SEO';"

    if "components/shared/SEO" in content:
        print(f"[ALREADY INJECTED] {file_path}")
        return True

    # 1. Add import statement
    import_matches = list(re.finditer(r"^import\s.+?;", content, re.MULTILINE))
    if import_matches:
        last_import = import_matches[-1]
        insert_pos = last_import.end()
        content = content[:insert_pos] + "\n" + seo_import + content[insert_pos:]
    else:
        content = seo_import + "\n" + content

    kw_json = repr(cfg["keywords"])

    # 2. Try various insertion points
    injected = False

    # Strategy A: Before <PublicNav
    nav_match = re.search(r"(\s+)(<PublicNav\b)", content)
    if nav_match:
        indent = nav_match.group(1)
        seo_to_insert = indent + f"""<SEO
{indent}  title="{cfg['title']}"
{indent}  description="{cfg['desc']}"
{indent}  canonicalPath="{cfg['path']}"
{indent}  keywords={{{kw_json}}}
{indent}/>\n"""
        pos = nav_match.start(2)
        content = content[:pos] + seo_to_insert + content[pos:]
        injected = True

    # Strategy B: After <PublicLayout ...>
    if not injected:
        layout_match = re.search(r"(<PublicLayout[^>]*>)", content)
        if layout_match:
            pos = layout_match.end(1)
            seo_to_insert = f"""\n      <SEO
        title="{cfg['title']}"
        description="{cfg['desc']}"
        canonicalPath="{cfg['path']}"
        keywords={{{kw_json}}}
      />"""
            content = content[:pos] + seo_to_insert + content[pos:]
            injected = True

    # Strategy C: First div or main after return (
    if not injected:
        ret_match = re.search(r"return\s*\(\s*\n?\s*(<div[^>]*>|<main[^>]*>)", content)
        if ret_match:
            pos = ret_match.end(1)
            seo_to_insert = f"""\n      <SEO
        title="{cfg['title']}"
        description="{cfg['desc']}"
        canonicalPath="{cfg['path']}"
        keywords={{{kw_json}}}
      />"""
            content = content[:pos] + seo_to_insert + content[pos:]
            injected = True

    if injected:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[SUCCESS] Injected SEO into {file_path}")
        return True
    else:
        print(f"[FAIL] Could not locate insertion point in {file_path}")
        return False

def main():
    success_count = 0
    for cfg in PAGE_CONFIGS:
        if inject_seo_into_file(cfg):
            success_count += 1
    print(f"\nDone! Injected SEO into {success_count}/{len(PAGE_CONFIGS)} pages.")

if __name__ == "__main__":
    main()
