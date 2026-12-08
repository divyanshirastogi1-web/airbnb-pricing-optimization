"""Usage: python src/run_sql.py sql/01_schema_checks.sql"""
import sqlite3
import sys

import pandas as pd

DB_PATH = "data/processed/airbnb.db"

if __name__ == "__main__":
    sql_text = open(sys.argv[1], encoding="utf-8").read()
    with sqlite3.connect(DB_PATH) as conn:
        for stmt in [s.strip() for s in sql_text.split(";") if s.strip()]:
            print(pd.read_sql(stmt, conn).to_string(index=False), "\n")
            
