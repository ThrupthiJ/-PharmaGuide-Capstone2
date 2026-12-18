from pathlib import Path
import uuid, fitz, chromadb
from sentence_transformers import SentenceTransformer
from .config import settings
def ingest_pdf(path,drug_name):
    doc=fitz.open(path); chunks=[]; metadata=[]
    for pn,page in enumerate(doc,1):
        words=page.get_text().split()
        for i in range(0,len(words),220):
            text=" ".join(words[max(0,i-30):i+220])
            if len(text)>80:
                chunks.append(text); metadata.append({"drug_name":drug_name,"section":"PDF page","page":pn,"set_id":Path(path).stem,"source_url":Path(path).name})
    if not chunks: raise ValueError("No selectable text found in PDF.")
    model=SentenceTransformer(settings.EMBEDDING_MODEL)
    vectors=model.encode(chunks,normalize_embeddings=True).tolist()
    client=chromadb.PersistentClient(path=settings.CHROMA_PATH)
    col=client.get_or_create_collection(settings.CHROMA_COLLECTION)
    col.add(ids=[str(uuid.uuid4()) for _ in chunks],documents=chunks,metadatas=metadata,embeddings=vectors)
    return {"pages":len(doc),"chunks_added":len(chunks)}
