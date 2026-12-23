import os
from urllib.parse import quote_plus
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Find the .env file in the main project folder (one level above streamlit/)
ENV_PATH = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(ENV_PATH)


def get_engine():
    """Create and return a MySQL database connection."""
    db_user = os.getenv("DB_USER")
    db_pass = quote_plus(str(os.getenv("DB_PASSWORD")))
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "3306")
    db_name = os.getenv("DB_NAME")

    db_url = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"
    return create_engine(db_url)


@st.cache_data(ttl=600)
def run_query(sql):
    """Run a SQL query in MySQL and return the result as a Pandas DataFrame."""
    engine = get_engine()
    df = pd.read_sql(sql, engine)
    return df
