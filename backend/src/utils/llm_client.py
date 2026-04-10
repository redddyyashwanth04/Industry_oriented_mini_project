import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def get_llm(model_name="llama-3.3-70b-versatile", temperature=0.7):
    """Returns an initialized LangChain Groq LLM (Llama 3.3 70B)."""
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("MISSING API KEY: Add GROQ_API_KEY to your .env file.")

    try:
        return ChatGroq(
            model_name=model_name,
            groq_api_key=api_key,
            temperature=temperature,
            max_tokens=4096,
            timeout=60,
            max_retries=2,
        )
    except Exception as e:
        print(f"❌ Failed to initialize Groq model: {e}")
        return None
