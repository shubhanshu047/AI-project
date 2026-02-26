import os
from langchain_community.utilities.sql_database import SQLDatabase

def get_db():
    return SQLDatabase.from_uri(
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}/{os.getenv('DB_NAME')}"
    )
