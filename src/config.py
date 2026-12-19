import os
from dotenv import load_dotenv

load_dotenv()


def get_setting(name, default=""):
    """Read settings from Streamlit Secrets or local environment variables."""
    try:
        import streamlit as st
        value = st.secrets.get(name, "")
        if value:
            return value
    except Exception:
        pass

    return os.getenv(name, default)


class Settings:
    # Gemini API configuration
    GEMINI_API_KEY = get_setting("GEMINI_API_KEY")
    GEMINI_MODEL = get_setting(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    # Embedding model
    EMBEDDING_MODEL = get_setting(
        "EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    # ChromaDB configuration
    CHROMA_PATH = get_setting(
        "CHROMA_PATH",
        "./chroma_db"
    )

    CHROMA_COLLECTION = get_setting(
        "CHROMA_COLLECTION",
        "pharmaguide"
    )

    # Database configuration
    DATABASE_PATH = get_setting(
        "DATABASE_PATH",
        "./data/pharmaguide.sqlite3"
    )

    # Retrieval configuration
    TOP_K = int(get_setting("TOP_K", "6"))


settings = Settings()
