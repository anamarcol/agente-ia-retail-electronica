import os

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq


def get_llm():

    provider = os.getenv(
        "LLM_PROVIDER",
        "gemini"
    )

    if provider == "gemini":

        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0,
            max_retries=5
        )

    if provider == "groq":

        return ChatGroq(
            model="llama-3.1-70b-versatile",
            temperature=0
        )

    raise ValueError(
        f"Proveedor no soportado: {provider}"
    )