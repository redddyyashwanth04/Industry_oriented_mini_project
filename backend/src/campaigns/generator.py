import os
import sys
from dotenv import load_dotenv

load_dotenv()

_current = os.path.dirname(os.path.abspath(__file__))
_src = os.path.dirname(_current)
if _src not in sys.path:
    sys.path.insert(0, _src)

from utils.llm_client import get_llm
from campaigns.retriever import get_relevant_context
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def generate_smart_campaign(user_id: str, product_query: str) -> str:
    """RAG-grounded campaign generator — email, LinkedIn, and pitch."""
    print(f"🔍 [User: {user_id}] Generating campaign for: {product_query}")

    context = get_relevant_context(product_query, user_id=user_id)
    if not context or len(context.strip()) < 10:
        return (
            f"⚠️ No product context found for '{user_id}'. "
            "Please ingest a URL or PDF first via the Dashboard."
        )

    llm = get_llm()
    if not llm:
        return "❌ LLM could not be initialised. Check your GROQ_API_KEY."

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an elite B2B copywriter.
Create marketing content strictly using the provided context.
Follow the AIDA framework. Do NOT invent features not mentioned in the context."""),
        ("human", """
USER QUERY: {query}
RETRIEVED CONTEXT: {context}

Provide ALL three of the following:

1. EMAIL SUBJECT LINE
2. COLD EMAIL (AIDA format, 150-200 words)
3. LINKEDIN POST (hook + body + 3 hashtags, 100-150 words)
"""),
    ])

    chain = prompt | llm | StrOutputParser()
    try:
        return chain.invoke({"query": product_query, "context": context})
    except Exception as e:
        return f"❌ Campaign generation failed: {e}"
