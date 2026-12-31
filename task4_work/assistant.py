"""ERKUR-specific retrieval assistant; never invents machine procedures."""
from rag import BowRetriever, load_chunks
from entities import extract_entities

DISCLAIMER = ("Educational decision-support prototype using mixed-source ERKUR references and synthetic datasets. "
              "This is not an OEM operating/maintenance manual. Do not use it to operate, adjust, reset, isolate, "
              "or repair machinery; refer physical work to authorised site personnel and serial-specific OEM documents.")

class MaintenanceAssistant:
    def __init__(self, chunks_path, k=4, min_score=2):
        self.ret=BowRetriever(load_chunks(chunks_path)); self.k=k; self.min_score=min_score
    def answer(self,query,predicted_class=None,confidence=None):
        q=(query or '').strip(); entities=extract_entities(q)
        if not q:
            return {'status':'empty','message':'Please enter a question about ERKUR ER 90-4.', 'entities':entities,'evidence':[],'disclaimer':DISCLAIMER}
        if len(q.split())<=1:
            return {'status':'ambiguous','message':'Please add a little context, such as the subsystem, symptom, or parameter.', 'entities':entities,'evidence':[],'disclaimer':DISCLAIMER}
        search_text=f"{q} {predicted_class or ''}".strip()
        hits=self.ret.search(search_text,self.k,self.min_score)
        if not hits:
            return {'status':'no_evidence','message':'No sufficiently relevant ERKUR evidence was found in the loaded knowledge base. The assistant will not guess; check the serial-specific OEM manual or authorised maintenance staff.', 'entities':entities,'predicted_class':predicted_class,'confidence':confidence,'evidence':[],'disclaimer':DISCLAIMER}
        return {'status':'ok','message':'The following source passages are relevant. Check each source type and provenance: educational synthesis is not an OEM procedure, and simulated data are not factory records.', 'entities':entities,'predicted_class':predicted_class,'confidence':confidence,'evidence':hits,'disclaimer':DISCLAIMER}
