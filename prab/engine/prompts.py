
from typing import List

VTE_LINE = "Consider VTE prophylaxis if clinically appropriate — defer to parent team decision based on overall risk/benefit."

# Broader infection keywords
INFECTION_KEYWORDS = [
    "abscess","infection","infective","purulent","fever","sepsis","pyrexia",
    "ring-enhancing","ring enhancing","empyema","subdural collection","wound","craniotomy","craniectomy"
]

# Spinal-specific infection flags
SPINAL_INFECTION_KEYWORDS = [
    "discitis","vertebral osteomyelitis","osteomyelitis","spinal infection","mscc","cauda equina","lumbar","thoracic","cervical","vertebral","spine"
]

def needs_infection_prompts(text: str) -> bool:
    t = (text or "").lower()
    return any(k in t for k in INFECTION_KEYWORDS)

def needs_spinal_infection_prompts(text: str) -> bool:
    t = (text or "").lower()
    # must mention infection AND spinal terms to trigger spinal pathway
    return any(k in t for k in INFECTION_KEYWORDS) and any(k in t for k in SPINAL_INFECTION_KEYWORDS)
