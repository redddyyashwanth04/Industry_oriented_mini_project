import os
import sys
from dotenv import load_dotenv

load_dotenv()

_current = os.path.dirname(os.path.abspath(__file__))
_src = os.path.dirname(_current)
if _src not in sys.path:
    sys.path.insert(0, _src)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from campaigns.crawler import scrape_url


def get_embeddings():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def build_user_knowledge_base(user_id: str, urls: list) -> str:
    """Scrape URLs and persist vectors into a per-user ChromaDB directory."""
    docs = []
    for url in urls:
        docs.extend(scrape_url(url, user_id=user_id))

    if not docs:
        return "❌ Failed: No content retrieved from the provided URLs."

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    embeddings = get_embeddings()

    base_dir = os.path.dirname(os.path.dirname(_src))
    user_db_path = os.path.join(base_dir, "data", user_id, "chroma_db")
    os.makedirs(user_db_path, exist_ok=True)

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=user_db_path,
    )

    return f"✅ Knowledge base built for '{user_id}' — {len(chunks)} chunks stored."
