
import os
from dotenv import load_dotenv

load_dotenv()


def get_setting(name, default=""):
    """
    Read configuration in this order:
    1. Streamlit Secrets
    2. Environment variables (.env)
    3. Default value
    """

    # Read Streamlit Secrets
    try:
        import streamlit as st

        value = st.secrets.get(name, None)

        if value is not None and str(value).strip():
            return str(value).strip()

    except Exception:
        pass

    # Read local environment variables
    value = os.getenv(name)

    if value is not None and value.strip():
        return value.strip()

    return default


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
