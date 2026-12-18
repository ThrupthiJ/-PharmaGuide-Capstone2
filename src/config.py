import os
from dotenv import load_dotenv
load_dotenv()
class Settings:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL","sentence-transformers/all-MiniLM-L6-v2")
    CHROMA_PATH=os.getenv("CHROMA_PATH","./chroma_db")
    CHROMA_COLLECTION=os.getenv("CHROMA_COLLECTION","pharmaguide")
    DATABASE_PATH=os.getenv("DATABASE_PATH","./data/pharmaguide.sqlite3")
    TOP_K=int(os.getenv("TOP_K","6"))
settings=Settings()
