
import os
from dotenv import load_dotenv

load_dotenv()


def get_gemini_api_key():
    key = os.getenv("GEMINI_API_KEY", "")

    if key:
        return key

    try:
        import streamlit as st
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return ""


class Settings:
    GEMINI_API_KEY = get_gemini_api_key()

    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL", "gemini-3.5-flash-lite"
    )

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")
    CHROMA_COLLECTION = os.getenv(
        "CHROMA_COLLECTION", "pharmaguide"
    )
    DATABASE_PATH = os.getenv(
        "DATABASE_PATH", "./data/pharmaguide.sqlite3"
    )
    TOP_K = int(os.getenv("TOP_K", "6"))


settings = Settings()
