import os
from dotenv import load_dotenv
from app.db import get_db
from app.llm import get_llm
from app.nl2sql_chain import build_chain
from app.memory import history

load_dotenv()

db = get_db()
llm = get_llm()
chain = build_chain(llm, db)

while True:

    question = input("\nAsk: ")
    if question.lower() in ["exit", "quit"]:
        break

    try:
        response = chain.invoke({"question": question})
        print("Answer:", response)
        history.add_user_message(question)
        history.add_ai_message(response)

    except Exception as e:
        print("\n SYSTEM ERROR (main.py)")
        print(type(e).__name__)
        print(str(e))
        print("────────────────────────────\n")
        print("Answer: Unable to fetch the requested information.")
