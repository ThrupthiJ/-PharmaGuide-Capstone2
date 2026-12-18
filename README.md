# PharmaGuide Capstone 2

Advanced multi-agent RAG upgrade of your existing PharmaGuide drug-label assistant.

## Features included
- Seven LangGraph workflow stages: Supervisor, Retrieval, Evidence Analyst, Answer Generator, Verifier, Medical Safety Reviewer, Finalizer.
- ChromaDB retrieval using the existing `pharmaguide` collection and Sentence Transformers.
- Evidence-only OpenAI generation, source metadata and explicit insufficient-evidence behavior.
- PDF upload, text extraction, chunking, embedding and Chroma indexing.
- FastAPI backend, responsive web interface and Swagger API docs.
- SQLite conversation history, feedback, human approval queue and evaluation endpoint.
- Dockerfile and Render Blueprint with persistent-disk configuration.

## Important: reuse Capstone-1 data
Copy your existing `chroma_db/` folder into this project root. It must contain the `pharmaguide` collection. The vector database is intentionally not included in this ZIP. If you do not have the old index, run the app and upload official drug-label PDFs from the UI.

## Run locally (Python 3.11 or 3.12 recommended)
Create and activate a virtual environment, then:
```bash
pip install -r requirements.txt
cp .env.example .env
```
Put your API key in `.env` as `OPENAI_API_KEY`. Do not commit `.env`.
Start:
```bash
uvicorn src.api:app --host 127.0.0.1 --port 8001 --reload
```
Open `http://127.0.0.1:8001/docs` for API docs. Open `frontend/index.html` directly in a browser for the UI; it connects to `http://127.0.0.1:8001`.

## Render
Root Directory: blank. Build Command: `pip install -r requirements.txt`. Start Command: `uvicorn src.api:app --host 0.0.0.0 --port $PORT`. Add `OPENAI_API_KEY`. Use Python 3.11/3.12 or Docker. Configure a persistent disk for ChromaDB and SQLite. Do not use an ephemeral filesystem for the live vector database.

## Endpoints
`GET /health`, `GET /metrics`, `POST /ask`, `GET /history/{session_id}`, `POST /feedback`, `POST /documents/upload`, `POST /approvals`, `GET /approvals`, `POST /approvals/{id}/{approved|rejected}`, `POST /evaluate`.

## Research/evaluation honesty
The evaluation endpoint is a smoke test only. Keyword coverage is not clinical accuracy. Before reporting precision/recall, faithfulness, citation accuracy or safety metrics, prepare a human-reviewed benchmark grounded in the exact corpus and have a domain expert review clinical claims.

## Safety boundary
This is an educational drug-label reference tool, not a medical device or clinical decision system. It must not diagnose, prescribe, suggest personal dose changes or claim drug-interaction safety without a dedicated reliable evidence source and expert review. The human approval endpoints store decisions; they do not authorize clinical advice.

## Implementation note
The seven workflow stages are real sequential LangGraph nodes. The supervisor currently classifies query intent but does not yet dispatch to different specialist subgraphs. The approval queue is a workflow primitive, not a clinical sign-off system.
