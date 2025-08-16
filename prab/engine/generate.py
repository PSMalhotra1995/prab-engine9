
from dataclasses import dataclass
from typing import Dict, List
import re
from .prompts import needs_infection_prompts, needs_spinal_infection_prompts, VTE_LINE

@dataclass
class TriageOutput:
    summary: str
    triage: str  # emoji + label
    plan: List[str]

def _extract_age_gender(text: str) -> str:
    t = text or ""
    m = re.search(r'(\d{1,3})\s*[- ]?(?:year[- ]old|yo)?\s*(male|female|man|woman|m|f)\b', t, re.I)
    if m:
        age = m.group(1)
        sex = m.group(2).strip().upper()
        sex = {"MALE":"M","FEMALE":"F","MAN":"M","WOMAN":"F","M":"M","F":"F"}.get(sex, sex[:1])
        return f"{age}{sex}"
    m2 = re.search(r'\b(\d{1,3})\s*(M|F)\b', t, re.I)
    if m2:
        return f"{m2.group(1)}{m2.group(2).upper()}"
    return "Age/Gender: not specified"

def _triage_label(text: str) -> str:
    low = (text or "").lower()
    if "aneurysm" in low or "subarachnoid" in low:
        return "🔴 Urgent — vascular concern"
    if "pituitary" in low or "sellar" in low or "suprasellar" in low:
        return "🟠 Needs specialist input — pituitary/sellar pathway"
    if needs_infection_prompts(text):
        if needs_spinal_infection_prompts(text):
            return "🟠 Needs specialist input — probable spinal infection"
        return "🔴 Urgent — suspected intracranial infection/abscess or wound infection"
    return "🟠 Needs specialist input"

def _grab_line(patterns: List[str], text: str) -> str:
    low = (text or "")
    for pat in patterns:
        m = re.search(pat, low, re.I|re.M)
        if m:
            return m.group(0).strip()
    return ""

def _summarise_input(text: str) -> Dict[str,str]:
    t = text or ""
    # Presenting + duration: first relevant sentence or header
    pc = _grab_line([r"presenting complaint.*?:.*", r"history.*?:.*", r"chief complaint.*?:.*"], t)
    if not pc:
        # fallback: first line
        pc = (t.strip().splitlines() or [""])[0][:200]
    # PMH: look for glioblastoma, tumour, etc. or "Past medical history:" block
    pmh_block = _grab_line([r"past medical history.*?(?:\n.+)+", r"diagnosis.*?:.*", r"pmh.*?:.*"], t)
    pmh_kw = re.findall(r"\b(glioblastoma|gbm|meningioma|metastasis|epilepsy|stroke|diabetes|hypertension|ihd|pe|dvt)\b", t, re.I)
    pmh = "Not provided."
    if pmh_kw:
        pmh = ", ".join(sorted(set(k.upper() if k.upper()=="GBM" else k.capitalize() for k in pmh_kw)))
    if "past medical history" in pmh_block.lower() or "diagnosis" in pmh_block.lower():
        # compress to a single line
        first = [l.strip() for l in pmh_block.splitlines() if l.strip() and ":" in l][0]
        pmh = first.split(":",1)[1].strip() or pmh

    # MH (neurosurgically relevant)
    meds = []
    if re.search(r"\brivaroxaban|apixaban|edoxaban|dabigatran|warfarin|heparin|enoxaparin\b", t, re.I): meds.append("anticoagulant")
    if re.search(r"\baspirin|clopidogrel|prasugrel|ticagrelor\b", t, re.I): meds.append("antiplatelet")
    if re.search(r"\blevetiracetam|keppra|lamotrigine|valproate|phenytoin|carbamazepine\b", t, re.I): meds.append("antiepileptic")
    if re.search(r"\bdexamethasone|prednisolone|steroid\b", t, re.I): meds.append("steroids")
    # chemo/radiotherapy detection
    if re.search(r"radiotherapy|radiation|chemo", t, re.I): meds.append("chemo/radiotherapy")
    mh = "None reported." if meds else "Not provided."

    # SH baseline
    sh = ""
    m_sh = _grab_line([r"functional baseline.*?:.*", r"baseline mrs.*", r"lives.*", r"independent.*"], t)
    sh = m_sh or "Not provided."

    # O/e
    gcs = _grab_line([r"gcs.*", r"exam.*", r"current examination findings.*"], t)
    wound = _grab_line([r"purulent.*", r"discharge.*", r"wound.*infection.*"], t)
    pupils = _grab_line([r"pupils.*"], t)
    oe_parts = [p for p in [gcs, pupils, wound] if p]
    oe = "; ".join(oe_parts) if oe_parts else "Not provided."

    # Imaging summary
    concl = _grab_line([r"conclusion.*?:.*(?:\n.+)+", r"imaging key findings.*?:.*(?:\n.+)+", r"imaging report.*?:.*(?:\n.+)+"], t)
    if concl:
        # make a short single-line summary
        lines = [l.strip() for l in concl.splitlines() if l.strip()]
        if lines:
            summ = " ".join(lines)[:400]
        else:
            summ = concl[:400]
    else:
        summ = "Extract from referral text (free)."

    return {
        "Presenting complaint + duration": pc,
        "PMH": pmh,
        "MH (neurosurgically relevant)": mh,
        "SH (functional baseline)": sh,
        "O/e": oe,
        "Imaging summary": summ,
    }

def _cranial_infection_missing_prompts() -> List[str]:
    return [
        "Full neurological examination with GCS.",
        "Past medical history.",
        "Neurosurgically relevant medications (anticoagulants/antiplatelets, antiepileptics, steroids, chemo/radiotherapy).",
        "Functional baseline.",
        "CRP, WCC, temperature.",
        "Blood cultures (before antibiotics if possible).",
        "Wound status and any purulent discharge/swabs.",
        "Infection source history (ENT/dental/sinus/chest/skin/wound).",
        "Immunosuppression status (e.g., HIV, chemotherapy, transplant, steroids).",
        "Antibiotics already given (drug, dose, timing).",
        "Coagulation screen (PT, APTT, platelets) in case of urgent procedure.",
    ]

def _spinal_infection_missing_prompts() -> List[str]:
    return [
        "Full neurological exam including dermatomal/myotomal mapping.",
        "Cauda equina screen (saddle anaesthesia, urinary retention/incontinence, bowel symptoms).",
        "Post-void residual bladder scan if CES suspected and not already provided.",
        "Past medical history.",
        "Neurosurgically relevant medications (anticoagulants/antiplatelets, antiepileptics, steroids, chemo/radiotherapy).",
        "Functional baseline.",
        "CRP, WCC, temperature, ESR.",
        "Blood cultures (before antibiotics if possible).",
        "Infection source history (ENT/dental/sinus/chest/skin/UTI/IVDU/wound).",
        "Immunosuppression status (e.g., HIV, chemotherapy, transplant, steroids).",
        "Recent spinal procedures/instrumentation and wound status.",
        "Antibiotics already given (drug, dose, timing).",
    ]

def _generic_missing_prompts() -> List[str]:
    return [
        "Past medical history.",
        "Neurosurgically relevant medications (anticoagulants/antiplatelets, antiepileptics, steroids, chemo/radiotherapy).",
        "Functional baseline.",
        "Full neurological examination with GCS.",
    ]

def initial_phase(text: str) -> TriageOutput:
    age_gender = _extract_age_gender(text)
    triage = _triage_label(text)
    fields = _summarise_input(text)
    lines = [f"**{age_gender}**"]
    for k in ["Presenting complaint + duration","PMH","MH (neurosurgically relevant)","SH (functional baseline)","O/e","Imaging summary"]:
        lines.append(f"- **{k}:** {fields[k]}")
    summary = "\n".join(lines)

    # Decide which missing prompts to show
    if needs_spinal_infection_prompts(text):
        prompts = _spinal_infection_missing_prompts()
    elif needs_infection_prompts(text):
        prompts = _cranial_infection_missing_prompts()
    else:
        prompts = _generic_missing_prompts()

    plan = ["Please provide:"] + [f"- {p}" for p in prompts]
    return TriageOutput(summary=summary, triage=triage, plan=plan)

def final_phase(original_text: str, updates_text: str) -> TriageOutput:
    age_gender = _extract_age_gender(original_text)
    triage = _triage_label(original_text)
    low = original_text.lower()
    plan: List[str] = []
    if "pituitary" in low or "sellar" in low or "suprasellar" in low:
        plan = [
            "MRI pituitary protocol with contrast (dynamic sequences).",
            "Baseline pituitary panel: cortisol, ACTH, TSH, free T4, prolactin (check for hook effect), LH, FSH, sex hormone as applicable, IGF-1; plus U&Es, sodium, glucose.",
            "Endocrinology review at DGH for assessment and replacement if deficient.",
            "Route to CUH Pituitary MDT (single pathway).",
        ]
    elif needs_infection_prompts(original_text) and not needs_spinal_infection_prompts(original_text):
        plan = [
            "Admit under neurosurgery at CUH.",
            "Start empiric IV antibiotics per CUH protocol (defer regimen to microbiology).",
            "Urgent MRI brain with contrast + DWI.",
            "Pre-op bloods including PT, APTT, platelets.",
            "Discuss with CUH microbiology once cultures available.",
        ]
    elif needs_spinal_infection_prompts(original_text):
        plan = [
            "MRI whole spine with contrast to define extent.",
            "Blood cultures if not already taken; liaise with microbiology for targeted antibiotics.",
            "ESR/CRP trend and repeat inflammatory markers.",
            "Consider CT-guided biopsy if diagnostic uncertainty after imaging and labs.",
            "Route to Complex Spine MDT.",
        ]
    else:
        plan = ["Single most-appropriate MDT referral based on registrar review."]

    # Build an updated summary header; in a full engine we'd parse updates_text
    summary = (
        f"**{age_gender}**\n"
        "- **Presenting complaint + duration:** Updated from referral and referrer reply.\n"
        "- **PMH:** From referrer update.\n"
        "- **MH (neurosurgically relevant):** From referrer update.\n"
        "- **SH (functional baseline):** From referrer update.\n"
        "- **O/e:** From referrer update.\n"
        "- **Imaging summary:** From referral."
    )

