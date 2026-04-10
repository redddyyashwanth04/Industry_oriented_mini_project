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


def generate_personalized_pitch(user_id: str, prospect_profile: str, product_name: str) -> str:
    """Hyper-personalised 1-on-1 sales pitch bridging prospect pain to product value."""
    print(f"🎯 [User: {user_id}] Generating pitch for: {product_name}")

    context = get_relevant_context(product_name, user_id=user_id)
    if not context:
        return f"⚠️ No product data for '{user_id}'. Please ingest data first."

    llm = get_llm()
    if not llm:
        return "❌ LLM init failed. Check GROQ_API_KEY."

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a High-Ticket Sales Closer.
Connect product value to the prospect's specific pain points.
Be conversational, not corporate. Keep it concise and action-oriented."""),
        ("human", """
PROSPECT BIO: {profile}
PRODUCT CONTEXT: {context}

Write a personalised pitch for: {product}

Format:
- SUBJECT: (hook-driven subject line)
- OPENER: (reference their specific situation)
- VALUE BRIDGE: (connect their pain to a product feature)
- CALL TO ACTION: (low-friction next step)
"""),
    ])

    chain = prompt | llm | StrOutputParser()
    try:
        return chain.invoke({
            "profile": prospect_profile,
            "context": context,
            "product": product_name,
        })
    except Exception as e:
        return f"❌ Pitch generation failed: {e}"
