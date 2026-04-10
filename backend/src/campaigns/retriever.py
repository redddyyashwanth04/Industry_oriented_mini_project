import os
import sys
from dotenv import load_dotenv

load_dotenv()

_current = os.path.dirname(os.path.abspath(__file__))
_src = os.path.dirname(_current)
if _src not in sys.path:
    sys.path.insert(0, _src)

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


def get_embeddings():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def get_relevant_context(query: str, user_id: str, k: int = 3) -> str:
    """Semantic search over the user's private ChromaDB vector store."""
    base_dir = os.path.dirname(os.path.dirname(_src))
    user_db_path = os.path.join(base_dir, "data", user_id, "chroma_db")

    if not os.path.exists(user_db_path):
        print(f"⚠️  No vector DB for user: {user_id}")
        return ""

    try:
        embeddings = get_embeddings()
        db = Chroma(persist_directory=user_db_path, embedding_function=embeddings)
        docs = db.similarity_search(query, k=k)
        return "\n\n".join(d.page_content for d in docs)
    except Exception as e:
        print(f"❌ Retrieval error for {user_id}: {e}")
        return ""