"""Regex extraction for ERKUR project entities and measurement values."""
import re
PATTERNS={
 'machine_id':r'\b(?:ER\s?90[- ]?4|FP-ER90-4-SIM)\b',
 'fault_code':r'\b(?:SIM-\d{3}|[EF]-?\d{2,4}|TWF|HDF|PWF|OSF|RNF)\b',
 'rpm_or_cycles_per_min':r'\b\d+(?:\.\d+)?\s*(?:rpm|cycles\s*/\s*min|cycles per minute)\b',
 'temperature':r'\b-?\d+(?:\.\d+)?\s*°?\s*[CF]\b',
 'pressure':r'\b\d+(?:\.\d+)?\s*bar\b',
 'vibration':r'\b\d+(?:\.\d+)?\s*mm\s*/\s*s\b',
}
def extract_entities(text):
 out={}
 for name,pat in PATTERNS.items():
  found=re.findall(pat,text,flags=re.I)
  if found: out[name]=[x.strip() for x in found]
 return out
