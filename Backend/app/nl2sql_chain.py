import ast
from operator import itemgetter
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_community.tools.sql_database.tool import QuerySQLDataBaseTool
from app.sql_validator import validate_sql
from app.table_selector import get_table_chain
from app.few_shot_examples import examples
from app.memory import history
from app.table_selector import Table

def generate_sql_with_retry(chain, input_data, max_attempts=3):
    last_error = None
    for attempt in range(max_attempts):
        try:
            return chain.invoke(input_data)
        except Exception as e:
            last_error = e
    raise last_error

def format_examples():
    return "\n".join(f"Question: {ex['input']}\nSQL: {ex['query']}" for ex in examples)

def get_chat_history():
    return "\n".join(f"{msg.type}: {msg.content}" for msg in history.messages)

def filter_schema(db, tables):
    schema = ""
    for table in tables:
        table_name = table.name if hasattr(table, "name") else table
        schema += db.get_table_info([table_name])
    return schema

def build_chain(llm, db):
    table_chain = get_table_chain(llm)

    sql_prompt = PromptTemplate.from_template(f"""
    You are a senior MySQL expert.
    STRICT RULES:
    - Output ONLY SQL
    - Use ONLY tables and columns from the Schema
    - Use JOINs for multi-table queries
    
    Conversation history:
    {{history}}

    Few-shot examples:
    {format_examples()}

    Schema:
    {{schema}}

    Question:
    {{question}}

    SQL Query:
    """)

    def safe_table_select(question):
        try:
            result = table_chain.invoke({"question": question})
            return result.tables
        except Exception:
            return [Table(name=t) for t in db.get_usable_table_names()]

    generate_sql = (
        RunnablePassthrough.assign(
            history=lambda _: get_chat_history(),
            tables=lambda x: safe_table_select(x["question"]),
        )
        .assign(schema=lambda x: filter_schema(db, x["tables"]))
        | sql_prompt | llm | StrOutputParser() | validate_sql
    )

    def sql_runner(input_data):
        try:
            query = generate_sql_with_retry(generate_sql, input_data)
            print(f"\n================ GENERATED SQL ================\n{query}\n")
            return query
        except Exception:
            return None

    # REPHRASER LOGIC
    answer_prompt = PromptTemplate.from_template("""
        You are a helpful assistant. Use the following SQL result to answer the user's question.
        RULES:
        - Provide ONLY the direct answer in natural English.
        - Do NOT mention SQL, queries, or "translations".
        - Do NOT mention technical details like hashes or IDs unless asked.
        - Do NOT miss any part of data that is asked.

        Question: {question}
        Data: {result}
        Answer:
    """)
    rephrase_answer = answer_prompt | llm | StrOutputParser()

    def internal_safe_execute(query):
        if not query:
            return []
        try:
            result = db.run(query, fetch="all", include_columns=True)
            
            if isinstance(result, str):
                try:
                    result = ast.literal_eval(result)
                except (ValueError, SyntaxError):
                    print("[ERROR] Failed to parse result string into list")
                    return []

            print(f"\n[DEBUG] FIXED Database Result Type: {type(result)}")
            return result
            
        except Exception as e:
            print(f"DB Error: {e}")
            return []

    def full_chain_logic(inputs):
        query = sql_runner(inputs)
        result_data = internal_safe_execute(query)
        
        user_mode = inputs.get("mode", "chat")
        
        if user_mode == "tabular":
            return {
                "answer": "Data fetched successfully.",
                "data": result_data,
                "type": "tabular"
            }
        else:
            human_answer = rephrase_answer.invoke({
                "question": inputs["question"],
                "query": query,
                "result": result_data
            })
            return {
                "answer": human_answer,
                "data": [],
                "type": "chat"
            }

    return full_chain_logic