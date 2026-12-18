import uuid,shutil
from pathlib import Path
from fastapi import FastAPI,HTTPException,UploadFile,File,Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field
from .agents import answer_question
from .storage import init_db,save_chat,history,db
from .ingestion import ingest_pdf
from .retrieval import get_retriever
from fastapi.responses import FileResponse
app=FastAPI(title="PharmaGuide Capstone 2",version="2.0.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])
@app.on_event("startup")
def startup(): init_db()
class Ask(BaseModel):
    question:str=Field(min_length=3,max_length=1200)
    session_id:str=Field(default_factory=lambda:str(uuid.uuid4()))
@app.get("/")
def root():
    return FileResponse("frontend/index.html")
@app.get("/health")
def health(): return {"status":"healthy"}
@app.get("/metrics")
def metrics():
    try: n=get_retriever().collection.count() if get_retriever().collection else 0
    except Exception: n=0
    return {"indexed_chunks":n}
@app.post("/ask")
def ask(x: Ask):
    try:
        a, s = answer_question(x.question)
        save_chat(x.session_id, x.question, a, s)

        return {
            "session_id": x.session_id,
            "question": x.question,
            "answer": a,
            "sources": s
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.get("/history/{session_id}")
def get_history(session_id:str): return {"messages":history(session_id)}
@app.post("/feedback")
def feedback(session_id:str=Form(...),rating:int=Form(...),comment:str=Form("")):
    if rating<1 or rating>5: raise HTTPException(400,"Rating must be 1 to 5")
    with db() as c: c.execute("INSERT INTO feedback(session,rating,comment) VALUES(?,?,?)",(session_id,rating,comment))
    return {"saved":True}
@app.post("/approvals")
def approval(session_id:str=Form(...),summary:str=Form(...)):
    with db() as c: cur=c.execute("INSERT INTO approvals(session,summary) VALUES(?,?)",(session_id,summary)); return {"id":cur.lastrowid,"status":"pending"}
@app.get("/approvals")
def approvals():
    with db() as c: return {"items":[dict(r) for r in c.execute("SELECT * FROM approvals ORDER BY id DESC")]}
@app.post("/approvals/{item_id}/{decision}")
def decide(item_id:int,decision:str):
    if decision not in ["approved","rejected"]: raise HTTPException(400,"Use approved or rejected")
    with db() as c: c.execute("UPDATE approvals SET status=? WHERE id=?",(decision,item_id))
    return {"id":item_id,"status":decision}
@app.post("/documents/upload")
async def upload(file:UploadFile=File(...),drug_name:str=Form("Uploaded drug label")):
    if not file.filename.lower().endswith(".pdf"): raise HTTPException(400,"PDF only")
    Path("uploads").mkdir(exist_ok=True); path=Path("uploads")/Path(file.filename).name
    with path.open("wb") as f: shutil.copyfileobj(file.file,f)
    try: return {"status":"indexed","filename":path.name,**ingest_pdf(str(path),drug_name)}
    except Exception as e: raise HTTPException(500,str(e))
@app.post("/evaluate")
def evaluate():
    cases=[("What warnings are listed for metformin?",["warning"]),("What contraindications are listed?",["contraindication"])]
    results=[]
    for q,terms in cases:
        a,_=answer_question(q); score=sum(t in a.lower() for t in terms)/len(terms)
        results.append({"question":q,"keyword_coverage":score,"passed":score>=0.5})
    return {"results":results,"warning":"Smoke-test metric only; not clinical validation."}
