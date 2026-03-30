"""Database connection and query execution layer."""

import sqlite3
from pathlib import Path

import pandas as pd

QUERIES_DIR = Path("queries")

def _get_connection(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn

def run_query(df_path: str, query_file: str) -> pd.DataFrame:
    """Execute a SQL file and return results as a DataFrame.
    
    Args:
        db_path: Path to the SQLite database file.
        query_file: File name within queries/ .
    
    Returns:
        DataFrame with query results.
    """
    sql_path = QUERIES_DIR / query_file
    if not sql_path.exists():
        raise FileNotFoundError(f"Query file does not exist: {sql_path}")
    sql = sql_path.read_text(encoding="utf-8")
    conn = _get_connection(df_path)

    try:
        df = pd.read_sql_query(sql, conn)
    finally:
        conn.close()
    return df

def load_all(db_path: str) -> dict[str, pd.DataFrame]:
    """Execute all analitical queries and return a dictionary of DataFrames.

    Returns:
        Dictionary with keys: revenue, clients, overdue, payments.
    """
    return {
        "revenue": run_query(db_path, "revenue_by_month.sql"),
        "clients": run_query(db_path, "top_clients.sql"),
        "overdue": run_query(db_path, "overdue_summary.sql"),
        "payments": run_query(db_path, "payment_methods.sql")
    }