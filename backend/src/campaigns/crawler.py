import os
from dotenv import load_dotenv

load_dotenv()

if not os.environ.get("USER_AGENT"):
    os.environ["USER_AGENT"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36"

from langchain_community.document_loaders import WebBaseLoader
from bs4 import BeautifulSoup


def scrape_url(url: str, user_id: str) -> list:
    """Crawl a URL and return cleaned LangChain documents tagged with user_id."""
    try:
        print(f"🌐 [User: {user_id}] Crawling: {url}")
        loader = WebBaseLoader(url)
        docs = loader.load()

        for doc in docs:
            doc.metadata["user_id"] = user_id
            soup = BeautifulSoup(doc.page_content, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            doc.page_content = soup.get_text(separator=" ", strip=True)

        return docs

    except Exception as e:
        print(f"❌ Crawl failed for {user_id}: {e}")
        return []
