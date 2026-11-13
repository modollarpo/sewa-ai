// SEWA XAI — SolutionsPage.tsx
import React, { useState } from 'react';
import { PublicNav, PublicFooter } from '../../components/public/PublicLayout';
import { SEO } from '../../components/shared/SEO';

const C = {
  bg0:'#050F0C',bg1:'#08160F',bg2:'#0C1D17',bg3:'#111F1A',
  brand:'#408D7B',brandDk:'#2E6B5E',brandLt:'#52B09A',
  critical:'#E03535',normal:'#1DBF73',info:'#2A6EF2',purple:'#8B5CF6',amber:'#F59E0B',
  textHi:'#D0ECE6',textMd:'#6FA898',textLo:'#3A6055',
  border:'#1B3028',F:"'IBM Plex Sans',system-ui,sans-serif",FM:"'IBM Plex Mono',monospace",
};

const ENGINES = [
  {
    id:'triage', icon:'⚡', label:'Triage Engine', color:C.critical,
    headline:'Critical conditions targeted in under 2 seconds',
    description:'Our ONNX Runtime triage model analyses CT, MRI, and X-ray scans across 14 pathology classes. The triage engine is designed to fire before a radiologist opens a case — ensuring critical findings reach the right clinician as quickly as possible.',
    conditions:['Intracranial Haemorrhage (ICH)','Large Vessel Occlusion (LVO) / Stroke','Pulmonary Embolism (PE)','Pneumothorax','Aortic Dissection','Rib Fractures','Pleural Effusion','Pneumonia / COVID-19','Tuberculosis','Spinal Cord Compression','Liver Lesions','Renal Calculi','Appendicitis','Bowel Obstruction'],
    metrics:[
      { label:'AUC-ROC (ICH)', value:'0.807 int / 0.7468 ext' },
      { label:'Sensitivity (PE)', value:'Not yet measured' },
      { label:'Inference time', value:'<2s (target)' },
      { label:'Modalities', value:'CT · MRI · XR · US' },
    ],
    pipeline:'DICOM → Preprocessing → ONNX model → Multi-label classifier → Priority score → Worklist sort',
  },
  {
    id:'uncertainty', icon:'🎯', label:'Uncertainty Engine', color:C.amber,
    headline:'Know when to trust the AI — and when not to',
    description:'SEWA XAI is designed to quantify its own uncertainty. Using stochastic Monte Carlo dropout with multi-pass uncertainty quantification, it computes both epistemic (model) and aleatoric (data) uncertainty — flagging borderline cases for human review. Clinical impact is not yet measured.',
    conditions:['Low-quality DICOM inputs (motion artefact, noise)','Rare or out-of-distribution pathologies','Multi-pathology overlapping findings','Paediatric anatomy (OOD vs adult training)','Post-surgical anatomy','Contrast vs non-contrast ambiguity'],
    metrics:[
      { label:'Uncertainty method', value:'Stochastic MC Dropout' },
      { label:'Calibration (ECE)', value:'Not yet measured' },
      { label:'OOD detection rate', value:'Under evaluation' },
      { label:'False positive reduction', value:'Under evaluation' },
    ],
    pipeline:'AI Result → Stochastic Pass → Epistemic variance → Aleatoric variance → Confidence score → Flag/Pass',
  },
  {
    id:'metacognition', icon:'🧠', label:'Metacognition Engine', color:C.purple,
    headline:'AI that checks its own work before you see it',
    description:'Our advanced metacognition pipeline evaluates every AI result before it reaches a clinician. It checks internal consistency, cross-references against clinical rules, and assigns a layer-wise reliability status to every output. No hallucination-detection claim is made; results from a pre-registered evaluation were inconclusive.',
    conditions:['Anatomical consistency checks','Physiologically impossible combinations','Contradictions with prior scans','Clinical rule violations (e.g. ICH without hyperdensity)','Report-finding misalignment','Uncertainty-confidence contradiction'],
    metrics:[
      { label:'Contradiction recall (Test D)', value:'95.78% (100% spec)' },
      { label:'False escalation reduction', value:'Under evaluation' },
      { label:'Reliability status', value:'Layer-wise PASS/FAIL/FLAG' },
      { label:'Avg latency added', value:'180ms (target)' },
    ],
    pipeline:'AI Result → Anatomical consistency → Clinical rules → Prior comparison → Reliability scoring → Pass/Flag/Block',
  },
  {
    id:'vlm', icon:'📋', label:'VLM Report Generator', color:C.info,
    headline:'Structured radiology reports in seconds, not hours',
    description:'Our Vision-Language Model combines the DICOM image, AI findings, patient history, and clinical context to generate a fully-structured, editable radiology report draft. Radiologists review, edit, and sign — with the time saving intended to be validated in deployment.',
    conditions:['Structured findings section (per organ system)','Impression with differential diagnosis','Clinical recommendations (urgent/routine)','Comparison with prior studies','Laterality, size, and HU measurements','ICD-10 coding suggestions','DICOM SR structured report output'],
    metrics:[
      { label:'Report generation time', value:'<8s (target)' },
      { label:'Radiologist edit rate', value:'Under evaluation' },
      { label:'BLEU-4 vs expert', value:'Not evaluated' },
      { label:'Languages', value:'8' },
    ],
    pipeline:'DICOM + AI findings + EHR → VLM prompt → Structured report → Radiologist review → Sign & FHIR export',
  },
  {
    id:'xai', icon:'🔍', label:'Explainability (XAI)', color:C.normal,
    headline:'See exactly what the AI saw — pixel by pixel',
    description:'Every SEWA XAI result comes with a Grad-CAM heatmap overlaid on the DICOM image and SHAP feature attribution values. Clinicians can inspect precisely which regions drove the diagnosis — building trust and enabling faster, more confident decisions.',
    conditions:['Grad-CAM activation maps (pixel-level attribution)','SHAP feature importance (per clinical variable)','Attention rollout for transformer layers','Contrastive explanations (why NOT another class)','Interactive threshold adjustment','PDF export for audit and legal records'],
    metrics:[
      { label:'Localisation accuracy', value:'Under evaluation' },
      { label:'Radiologist trust score', value:'Under evaluation' },
      { label:'Heatmap render time', value:'<500ms (target)' },
      { label:'Export formats', value:'PNG · DICOM SR · PDF' },
    ],
    pipeline:'AI Result → Grad-CAM backward pass → SHAP TreeExplainer → Heatmap overlay → DICOM viewer render',
  },
  {
    id:'pathology', icon:'🔬', label:'Pathology Engine', color:C.info,
    headline:'Digital pathology with H&E stain normalization',
    description:'Our Digital Pathology Engine analyzes H&E-stained tissue slides using Macenko SVD-based stain normalization to reduce batch effects. It provides patch-level carcinoma detection, Gleason grade estimation for prostate tissue, and Ki67 proliferation index estimates — all on standard CPU hardware.',
    conditions:['Invasive Carcinoma','Adenocarcinoma','High-Grade Dysplasia','Malignancy','Tuberculosis Granuloma','Inflammatory Infiltrate','Necrosis','Normal Tissue'],
    metrics:[
      { label:'Tile analysis time', value:'<1.8s' },
      { label:'Stain normalisation', value:'Macenko' },
      { label:'Gleason grade', value:'Prostate-only' },
      { label:'Ki67 estimate', value:'Built-in' },
    ],
    pipeline:'Tile → Stain normalization → ONNX INT8 classifier → Classification → Metrics estimation → MDT alert',
  },
  {
    id:'mammography', icon:'🩺', label:'Mammography Engine', color:C.brand,
    headline:'Breast cancer detection with BI-RADS classification',
    description:'Our Mammography Engine provides BI-RADS classification (0-5), mass detection, and micro-calcification identification. It runs on standard CPU hardware, making it accessible to clinics globally — even in low-resource settings where GPU access is limited.',
    conditions:['Normal Breast Tissue','Benign Mass','Malignant Mass','Benign Calcifications','Malignant Calcifications','Architectural Distortion','Asymmetry','Lymphadenopathy'],
    metrics:[
      { label:'BI-RADS scale', value:'0-5' },
      { label:'Inference time', value:'<2.0s (target)' },
      { label:'Sensitivity (malignant)', value:'Under evaluation' },
      { label:'Findings', value:'8' },
    ],
    pipeline:'Mammogram → Preprocessing → Classification → BI-RADS → Urgency scoring → Recommendations',
  },
  {
    id:'retinal', icon:'👁️', label:'Retinal Engine', color:C.normal,
    headline:'Diabetic retinopathy grading and more',
    description:'Our Retinal Engine provides diabetic retinopathy grading (0-4), glaucoma detection, AMD identification, and retinal vascular occlusion analysis — all on standard CPU hardware, perfect for mobile clinics and underserved regions.',
    conditions:['Normal Retina','No DR','Mild NPDR','Moderate NPDR','Severe NPDR','PDR','Glaucoma Suspect','Primary Open-Angle Glaucoma','Dry AMD','Wet AMD','Hypertensive Retinopathy','Retinal Vein Occlusion','Retinal Artery Occlusion'],
    metrics:[
      { label:'DR grading', value:'0-4' },
      { label:'Inference time', value:'<1.9s (target)' },
      { label:'Sensitivity (PDR)', value:'Under evaluation' },
      { label:'Conditions', value:'8+' },
    ],
    pipeline:'Fundus photo → Preprocessing → Classification → DR grade → Urgency scoring → Recommendations',
  },
];

const ROLES = [
  { role:'Radiologist', icon:'🩻', color:C.info,
    solutions:['AI pre-reads worklist by priority','Grad-CAM shows exactly what AI detected','VLM draft reports for faster reporting','Uncertainty flags push borderline cases for extra review','Second opinion workflow for complex cases','Voice dictation with medical terminology'],
  },
  { role:'Emergency Physician', icon:'🏥', color:C.critical,
    solutions:['Stroke Code auto-trigger on ICH/LVO detection','Critical alert push to mobile (latency target <3s)','Patient-at-risk dashboard with real-time AI feed','NIHSS and tPA window calculations','CT-to-needle time tracking','Escalation pathway integration'],
  },
  { role:'Hospital Admin', icon:'📊', color:C.brand,
    solutions:['Scan volume and turnaround analytics','AI performance monitoring dashboards','Radiologist productivity metrics','Compliance and audit log access','Multi-site and department management','Billing and subscription management'],
  },
  { role:'Patient', icon:'👤', color:C.normal,
    solutions:['Report notifications via app, email, and WhatsApp','Secure report access with medical glossary','Appointment booking and reminders','Consent management and data rights portal','Messaging with care team','PDF download and GP sharing'],
  },
];

export function SolutionsPage({ onNavigate }: { onNavigate:(p:string)=>void }) {
  const [active, setActive] = useState('triage');
  const engine = ENGINES.find(e => e.id === active)!;

  const Tag = ({ label, color }: { label:string; color:string }) => (
    <span style={{ padding:'2px 9px', background:`${color}14`, border:`1px solid ${color}30`, borderRadius:20, fontSize:10, color, fontWeight:600, fontFamily:C.F }}>
      {label}
    </span>
  );

  return (
    <div style={{ background:C.bg0, minHeight:'100vh', fontFamily:C.F }}>
      <style>{`
        @media (max-width: 900px) {
          .engine-detail-grid { grid-template-columns: 1fr !important; }
          .roles-grid { grid-template-columns: 1fr !important; }
          .integrations-grid { grid-template-columns: repeat(2, 1fr) !important; }
          .sub-grid-2 { grid-template-columns: 1fr !important; }
        }
        @media (max-width: 600px) {
          .integrations-grid { grid-template-columns: 1fr !important; }
          .hero-h1 { fontSize: 36px !important; }
          .hero-btns { flex-direction: column !important; }
          .hero-btns > button { width: 100% !important; }
        }
      `}</style>
      
      <SEO

        title="Emergency Radiology AI Solutions & Acute Stroke Workflows | SEWA AI"

        description="End-to-end emergency radiology AI solutions for acute trauma centres, district general hospitals, and teleradiology networks. Sub-5-minute head CT triage and DICOM routing."

        canonicalPath="/solutions"

        keywords={['emergency radiology solutions', 'acute stroke workflow AI', 'trauma centre head CT', 'teleradiology triage', 'DICOM auto-routing', 'NICE stroke guidance compliance', 'radiology turnaround time reduction']}

      />
<PublicNav activePage="solutions" onNavigate={onNavigate} />

      {/* Hero */}
      <div style={{ padding:'clamp(80px, 15vh, 120px) 24px 70px', background:`linear-gradient(180deg,${C.bg1},${C.bg0})`, textAlign:'center' }}>
        <div style={{ maxWidth:720, margin:'0 auto' }}>
          <Tag label="Clinical AI Platform" color={C.brand} />
          <h1 className="hero-h1" style={{ fontSize:'clamp(32px, 8vw, 52px)', fontWeight:900, color:C.textHi, margin:'20px 0 18px', letterSpacing:'-0.04em', lineHeight:1.1, fontFamily:C.F }}>
            Eight AI engines.<br/>One clinical platform.
          </h1>
          <p style={{ fontSize:15, color:C.textMd, lineHeight:1.8, margin:'0 0 36px' }}>
            SEWA XAI is not a single model — it is a layered clinical intelligence pipeline. Only the ICH triage engine on non-contrast head CT has been evaluated on public data; the remaining engines are engineering-validated, research-stage, or planned.
          </p>
          <div className="hero-btns" style={{ display:'flex', gap:8, justifyContent:'center', flexWrap:'wrap' }}>
            <button onClick={() => onNavigate('contact')} style={{ padding:'12px 28px', background:`linear-gradient(135deg,${C.brand},${C.brandDk})`, border:'none', borderRadius:10, color:'white', fontWeight:700, fontSize:14, cursor:'pointer', fontFamily:C.F }}>Request Demo →</button>
            <button onClick={() => onNavigate('clinical-evidence')} style={{ padding:'12px 22px', background:'none', border:`1px solid ${C.border}`, borderRadius:10, color:C.textMd, fontSize:14, cursor:'pointer', fontFamily:C.F }}>Clinical Evidence</button>
          </div>
          <button onClick={() => onNavigate('clinical-evidence')} style={{ marginTop:20, padding:'10px 16px', background:`${C.amber}10`, border:`1px solid ${C.amber}40`, borderRadius:10, color:C.amber, fontSize:12, fontWeight:700, cursor:'pointer', fontFamily:C.F }}>
            Validated today: ICH triage on non-contrast head CT only. External ICH AUROC 0.7468 (CQ500). Other engines are research-stage or planned.
          </button>
        </div>
      </div>

      {/* Engine explorer */}
      <div style={{ maxWidth:1200, margin:'0 auto', padding:'0 24px 80px' }}>

        {/* Engine tab selector */}
        <div style={{ display:'flex', gap:8, overflowX:'auto', paddingBottom:12, marginBottom:40, scrollbarWidth:'none' }}>
          {ENGINES.map(e => (
            <button key={e.id} onClick={() => setActive(e.id)} style={{
              display:'flex', alignItems:'center', gap:8, padding:'10px 18px', whiteSpace:'nowrap',
              borderRadius:10, border:`1px solid ${active===e.id ? `${e.color}50`:C.border}`,
              background:active===e.id?`${e.color}10`:C.bg2, color:active===e.id?e.color:C.textLo,
              fontWeight:active===e.id?700:400, fontSize:13, cursor:'pointer', fontFamily:C.F,
              transition:'all 0.15s',
            }}>
              <span style={{ fontSize:16 }}>{e.icon}</span>{e.label}
            </button>
          ))}
        </div>

        {/* Engine detail panel */}
        <div className="engine-detail-grid" style={{ display:'grid', gridTemplateColumns:'1fr 400px', gap:32, marginBottom:80 }}>
          <div>
            <div style={{ display:'flex', alignItems:'center', gap:12, marginBottom:16 }}>
              <div style={{ width:48, height:48, background:`${engine.color}14`, border:`1px solid ${engine.color}30`, borderRadius:12, display:'flex', alignItems:'center', justifyContent:'center', fontSize:24 }}>{engine.icon}</div>
              <div>
                <div style={{ fontSize:11, fontWeight:700, color:engine.color, letterSpacing:'0.08em', textTransform:'uppercase' }}>{engine.label}</div>
                <div style={{ fontSize:9, color:C.textLo, fontFamily:C.FM }}>AI Service Process</div>
              </div>
            </div>
            <h2 style={{ fontSize:'clamp(24px, 5vw, 30px)', fontWeight:800, color:C.textHi, margin:'0 0 16px', letterSpacing:'-0.5px', fontFamily:C.F }}>{engine.headline}</h2>
            <p style={{ fontSize:14, color:C.textMd, lineHeight:1.8, margin:'0 0 24px' }}>{engine.description}</p>

            {/* Pipeline and Deep Dive */}
            <div className="sub-grid-2" style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:16, marginBottom:24 }}>
              <div style={{ padding:16, background:C.bg3, borderRadius:12, border:`1px solid ${C.border}` }}>
                <div style={{ fontSize:10, fontWeight:700, color:C.textLo, letterSpacing:'0.08em', textTransform:'uppercase', marginBottom:8 }}>Processing Pipeline</div>
                <div style={{ fontSize:11, color:engine.color, fontFamily:C.FM, lineHeight:1.8 }}>
                  {engine.pipeline.split(' → ').map((step, i, arr) => (
                    <span key={i}>{step}{i < arr.length-1 && <span style={{ color:C.textLo }}> → </span>}</span>
                  ))}
                </div>
              </div>
              <div style={{ padding:16, background:`${engine.color}14`, borderRadius:12, border:`1px solid ${engine.color}40`, display:'flex', flexDirection:'column', justifyContent:'center', alignItems:'center', textAlign:'center' }}>
                <div style={{ fontSize:12, fontWeight:700, color:engine.color, marginBottom:4 }}>Dedicated Engine Page</div>
                <button onClick={() => onNavigate(engine.id === 'triage' ? 'triage-ai' : engine.id === 'uncertainty' ? 'uncertainty-ai' : engine.id === 'metacognition' ? 'metacognition-ai' : engine.id === 'vlm' ? 'vision-language-ai' : engine.id === 'pathology' ? 'pathology-ai' : engine.id === 'mammography' ? 'mammography-ai' : engine.id === 'retinal' ? 'retinal-ai' : 'explainable-ai')} style={{ background:engine.color, border:'none', borderRadius:6, color:'white', fontSize:10, fontWeight:700, padding:'6px 12px', cursor:'pointer' }}>
                  Full Technical Breakdown →
                </button>
              </div>
            </div>

            {/* Conditions / capabilities */}
            <div style={{ fontSize:10, fontWeight:700, color:C.textLo, letterSpacing:'0.08em', textTransform:'uppercase', marginBottom:12 }}>
              {engine.id === 'xai' ? 'Capabilities' : engine.id === 'metacognition' ? 'What it catches' : engine.id === 'uncertainty' ? 'Risk factors flagged' : 'Conditions detected'}
            </div>
            <div className="sub-grid-2" style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:6 }}>
              {engine.conditions.map(c => (
                <div key={c} style={{ display:'flex', alignItems:'center', gap:7, fontSize:12, color:C.textMd, padding:'4px 0' }}>
                  <span style={{ width:5, height:5, borderRadius:'50%', background:engine.color, flexShrink:0 }}/>
                  {c}
                </div>
              ))}
            </div>
          </div>

          {/* Metrics sidebar */}
          <div style={{ display:'flex', flexDirection:'column', gap:12 }}>
            <div style={{ display:'grid', gridTemplateColumns:'repeat(auto-fit, minmax(140px, 1fr))', gap:10 }}>
              {engine.metrics.map(m => (
                <div key={m.label} style={{ padding:20, background:C.bg2, border:`1px solid ${C.border}`, borderRadius:14 }}>
                  <div style={{ fontSize:22, fontWeight:900, color:engine.color, fontFamily:C.FM }}>{m.value}</div>
                  <div style={{ fontSize:11, color:C.textLo, marginTop:4 }}>{m.label}</div>
                </div>
              ))}
            </div>
            <div style={{ padding:20, background:`${engine.color}08`, border:`1px solid ${engine.color}20`, borderRadius:14 }}>
              <div style={{ fontSize:11, fontWeight:700, color:engine.color, marginBottom:8 }}>Targeted validation datasets</div>
              <div style={{ fontSize:12, color:C.textMd, lineHeight:1.8 }}>CheXpert (224K) · NIH Chest X-ray · RSNA MICCAI · TCGA Pathology · NHS de-identified dataset · LUTH Nigeria dataset — validation planned, results not yet published</div>
            </div>
            <button onClick={() => onNavigate('clinical-evidence')} style={{ padding:14, background:C.bg3, border:`1px solid ${C.border}`, borderRadius:10, color:C.textMd, fontSize:12, cursor:'pointer', fontFamily:C.F }}>
              📄 View validation &amp; evidence →
            </button>
          </div>
        </div>

        {/* Roles section */}
        <div style={{ marginBottom:80 }}>
          <div style={{ textAlign:'center', marginBottom:48 }}>
            <h2 style={{ fontSize:34, fontWeight:800, color:C.textHi, margin:'0 0 12px', letterSpacing:'-1px', fontFamily:C.F }}>Built for every role in the care pathway</h2>
            <p style={{ fontSize:14, color:C.textMd, margin:0 }}>SEWA XAI adapts its interface, alerts, and workflow to each clinical role.</p>
          </div>
          <div className="roles-grid" style={{ display:'grid', gridTemplateColumns:'repeat(2,1fr)', gap:20 }}>
            {ROLES.map(r => (
              <div key={r.role} style={{ padding:28, background:C.bg2, border:`1px solid ${C.border}`, borderRadius:16 }}>
                <div style={{ display:'flex', alignItems:'center', gap:12, marginBottom:20 }}>
                  <div style={{ width:44, height:44, background:`${r.color}14`, borderRadius:12, display:'flex', alignItems:'center', justifyContent:'center', fontSize:22 }}>{r.icon}</div>
                  <div style={{ fontSize:16, fontWeight:700, color:C.textHi }}>{r.role}</div>
                </div>
                {r.solutions.map(s => (
                  <div key={s} style={{ display:'flex', gap:8, padding:'5px 0', fontSize:12, color:C.textMd, borderBottom:`1px solid ${C.border}` }}>
                    <span style={{ color:r.color, fontSize:10, flexShrink:0, marginTop:1 }}>✓</span>{s}
                  </div>
                ))}
              </div>
            ))}
          </div>
        </div>

        {/* Integration section */}
        <div style={{ padding:40, background:C.bg2, border:`1px solid ${C.border}`, borderRadius:20 }}>
          <div style={{ textAlign:'center', marginBottom:32 }}>
            <h2 style={{ fontSize:26, fontWeight:800, color:C.textHi, margin:'0 0 10px', fontFamily:C.F }}>Integrates with your existing stack</h2>
            <p style={{ fontSize:13, color:C.textMd }}>SEWA XAI connects to any PACS, EHR, or hospital system via standard clinical protocols.</p>
          </div>
          <div className="integrations-grid" style={{ display:'grid', gridTemplateColumns:'repeat(4,1fr)', gap:16 }}>
            {[
              { label:'FHIR R4', desc:'Bi-directional patient and scan data', icon:'🏥' },
              { label:'HL7 v2.x', desc:'ORM/ORU message processing', icon:'📡' },
              { label:'DICOM / PACS', desc:'WADO-RS, C-FIND, C-STORE', icon:'🖥️' },
              { label:'NHS Spine', desc:'PDS, ODS, NEMS integration', icon:'🇬🇧' },
              { label:'Epic / Cerner', desc:'SMART on FHIR CDS Hooks', icon:'📋' },
              { label:'Stripe / Paystack', desc:'Multi-currency billing', icon:'💳' },
              { label:'WhatsApp / FCM', desc:'Clinical alert delivery', icon:'🔔' },
              { label:'Azure / AWS / GCP', desc:'Multi-cloud deployment', icon:'☁️' },
            ].map(item => (
              <div key={item.label} style={{ padding:16, background:C.bg3, borderRadius:12, textAlign:'center' }}>
                <div style={{ fontSize:24, marginBottom:8 }}>{item.icon}</div>
                <div style={{ fontSize:13, fontWeight:700, color:C.textHi, marginBottom:4 }}>{item.label}</div>
                <div style={{ fontSize:11, color:C.textLo, lineHeight:1.5 }}>{item.desc}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <PublicFooter onNavigate={onNavigate} />
    </div>
  );
}

