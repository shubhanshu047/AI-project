import os
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI

def get_llm():
    return ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=os.getenv("GROQ_API_KEY")
    )
    # return ChatGoogleGenerativeAI(
    #     model="gemini-3-flash-preview", 
    #     google_api_key=os.getenv("GOOGLE_API_KEY")
    # )

