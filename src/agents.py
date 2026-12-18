from typing import TypedDict
from langgraph.graph import StateGraph,END
from openai import OpenAI
from .config import settings
from .retrieval import get_retriever
RULES=("You are PharmaGuide, an evidence-grounded drug-label assistant. Use only provided label passages. "
"Never invent dosage, interactions, warnings, contraindications, or clinical recommendations. "
"Say when evidence is insufficient. Do not diagnose, prescribe, or advise personal medication changes.")
class State(TypedDict,total=False):
    question:str; route:str; evidence:list; sources:list; analysis:str; draft:str; verification:str; safe_answer:str; answer:str

def call_llm(prompt):
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("Set GEMINI_API_KEY in .env")

    client = OpenAI(
        api_key=settings.GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )

    response = client.chat.completions.create(
        model=settings.GEMINI_MODEL,
        temperature=0.1,
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content or ""

def supervisor(s):
    q=s["question"].lower()
    return {"route":"comparison" if "compare" in q or "difference" in q else "label_question"}
def retrieval(s):
    ev=get_retriever().search(s["question"]); src=[]; seen=set()
    for x in ev:
        m=x["metadata"]; key=(m.get("set_id"),m.get("section"),m.get("page"))
        if key not in seen:
            seen.add(key); src.append({k:m.get(k) for k in ["drug_name","section","page","set_id","source_url"]})
    return {"evidence":ev,"sources":src}
def analyst(s):
    if not s.get("evidence"): return {"analysis":"No matching label passages were retrieved."}
    p="\n\n".join(f"[{i}] {x['metadata']}\n{x['text']}" for i,x in enumerate(s["evidence"],1))
    return {"analysis":call_llm("Extract relevant label facts, preserve source numbers, flag conflicts and missing evidence.\nQUESTION: "+s["question"]+"\nPASSAGES:\n"+p)}
def generator(s):
    return {"draft":call_llm("Answer clearly and cite sources [1], [2]. State limitations and avoid individual medical advice.\nQUESTION: "+s["question"]+"\nEVIDENCE ANALYSIS:\n"+s.get("analysis",""))}
def verifier(s):
    return {"verification":call_llm("Audit this answer for unsupported claims, incorrect citations, missing caveats and overconfidence. Give concise corrections.\nDRAFT:\n"+s.get("draft","")+"\nEVIDENCE:\n"+s.get("analysis",""))}
def safety(s):
    return {"safe_answer":call_llm("Rewrite the draft safely, applying the verification notes. Remove diagnosis, prescribing, personal dosage changes and unsupported claims.\nQUESTION:"+s["question"]+"\nDRAFT:"+s.get("draft","")+"\nAUDIT:"+s.get("verification",""))}
def final(s):
    if not s.get("evidence"): return {"answer":"I could not find relevant passages in the current drug-label knowledge base. Upload the relevant official label or try a more specific query. I cannot answer from unsupported information."}
    return {"answer":s.get("safe_answer") or s.get("draft","Insufficient evidence.")}
def build():
    g=StateGraph(State)
    for n,f in [("supervisor",supervisor),("retrieval",retrieval),("analyst",analyst),("generator",generator),("verifier",verifier),("safety",safety),("final",final)]: g.add_node(n,f)
    g.set_entry_point("supervisor")
    for a,b in zip(["supervisor","retrieval","analyst","generator","verifier","safety","final"],["retrieval","analyst","generator","verifier","safety","final",END]): g.add_edge(a,b)
    return g.compile()
graph=build()
def answer_question(q):
    s=graph.invoke({"question":q})
    return s["answer"],s.get("sources",[])
