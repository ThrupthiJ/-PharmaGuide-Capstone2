
import chromadb
from sentence_transformers import SentenceTransformer
from .config import settings


class Retriever:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PATH
        )
        self.collection = None
        self.model = None
        self.refresh_collection()

    def refresh_collection(self):
        try:
            self.collection = self.client.get_collection(
                settings.CHROMA_COLLECTION
            )
        except Exception:
            self.collection = None

    def get_model(self):
        if self.model is None:
            self.model = SentenceTransformer(
                settings.EMBEDDING_MODEL
            )
        return self.model

    def search(self, q, k=None):
        # Refresh in case documents were uploaded after startup
        self.refresh_collection()

        if self.collection is None:
            return []

        count = self.collection.count()

        if count == 0:
            return []

        emb = self.get_model().encode(
            [q],
            normalize_embeddings=True
        ).tolist()

        r = self.collection.query(
            query_embeddings=emb,
            n_results=min(k or settings.TOP_K, count),
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        return [
            {
                "text": t,
                "metadata": m or {},
                "distance": float(d)
            }
            for t, m, d in zip(
                r["documents"][0],
                r["metadatas"][0],
                r["distances"][0]
            )
        ]


retriever = None


def get_retriever():
    global retriever

    if retriever is None:
        retriever = Retriever()

    return retriever
