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


def perform_saas_market_analysis(user_id: str, product_query: str) -> str:
    """SWOT + USP + strategic recommendation grounded in user's vector data."""
    print(f"📊 [User: {user_id}] Market analysis for: {product_query}")

    context = get_relevant_context(product_query, user_id=user_id)
    if not context or len(context.strip()) < 10:
        return (
            f"⚠️ No data found for '{user_id}'. "
            "Please ingest a product URL first."
        )

    llm = get_llm()
    if not llm:
        return "❌ LLM could not be initialised. Check your GROQ_API_KEY."

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Senior SaaS Market Research Analyst.
Provide deep market analysis ONLY from the provided context.
Be data-driven, professional, and avoid hallucinations."""),
        ("human", """
PRODUCT/TOPIC: {query}
CONTEXT: {context}

Output format:

## SWOT ANALYSIS
**Strengths**: (list internal advantages)
**Weaknesses**: (list internal limitations)
**Opportunities**: (list external growth factors)
**Threats**: (list external risks)

## UNIQUE SELLING PROPOSITIONS
(List specific differentiators found in the context)

## STRATEGIC RECOMMENDATION
(One clear executive-level recommendation)
"""),
    ])

    chain = prompt | llm | StrOutputParser()
    try:
        return chain.invoke({"query": product_query, "context": context})
    except Exception as e:
        return f"❌ Market analysis failed: {e}"
