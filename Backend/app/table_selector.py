import os
import pandas as pd
from typing import List
from pydantic import BaseModel, Field
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from typing import Literal

class Table(BaseModel):
    name: str

class TableSelection(BaseModel):
    tables: List[Table] = Field(description="List of tables needed. If the question requires connecting data, select all necessary tables for JOINs.")

def load_table_details():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_dir, "database_table_description.csv")

    df = pd.read_csv(csv_path)

    text = ""
    for _, row in df.iterrows():
        text += f"Table Name: {row['Table']}\nDescription: {row['Description']}\n\n"
    return text

def get_table_chain(llm):
    parser = PydanticOutputParser(pydantic_object=TableSelection)

    table_descriptions = load_table_details()

    prompt = PromptTemplate(
        template="""
        You are a database expert.

        Your task is to select ONLY the relevant tables needed to answer the user question.

        STRICT RULES:
        - Return ONLY valid JSON
        - NO SQL
        - NO explanation
        - NO markdown
        - Use ONLY table names provided
        - If unsure, choose the closest matching table

        Available tables:
        {table_descriptions}

        User question:
        {question}

        {format_instructions}
        """,
        input_variables=["question"],
        partial_variables={
            "format_instructions": parser.get_format_instructions(),
            "table_descriptions": table_descriptions,
        },
    )

    return prompt | llm | parser
