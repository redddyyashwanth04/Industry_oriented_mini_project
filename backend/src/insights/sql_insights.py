import os
import sys
from dotenv import load_dotenv

load_dotenv()

_current = os.path.dirname(os.path.abspath(__file__))
_src = os.path.dirname(_current)
if _src not in sys.path:
    sys.path.insert(0, _src)

from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from utils.llm_client import get_llm


def get_saas_business_insights(user_id: str, user_question: str) -> str:
    """Natural-language → SQL agent over the tenant's private SQLite database."""
    base_dir = os.path.dirname(os.path.dirname(_src))
    db_path = os.path.join(base_dir, "data", user_id, "database.db")

    if not os.path.exists(db_path):
        return (
            f"⚠️ No database found for '{user_id}'. "
            "Run the seed script first: python backend/seed_data.py"
        )

    db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
    llm = get_llm()
    if not llm:
        return "❌ LLM init failed. Check GROQ_API_KEY."

    try:
        agent = create_sql_agent(llm, db=db, agent_type="tool-calling", verbose=False)
        result = agent.invoke({"input": user_question})
        return result.get("output", "No answer returned.")
    except Exception as e:
        return f"❌ SQL insight failed: {e}"
