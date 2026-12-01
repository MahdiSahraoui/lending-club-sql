"""
run_queries.py
Runs every .sql file in the sql/ folder and saves each result as a CSV
in results/, so anyone can see the numbers without running anything.

    python run_queries.py
"""

import glob
import os
import sqlite3
import pandas as pd

DB_FILE = "data/lending_club_2015.db"

os.makedirs("results", exist_ok=True)
conn = sqlite3.connect(DB_FILE)

for path in sorted(glob.glob("sql/*.sql")):
    name = os.path.splitext(os.path.basename(path))[0]
    with open(path, encoding="utf-8") as f:
        query = f.read()
    result = pd.read_sql(query, conn)
    result.to_csv(f"results/{name}.csv", index=False)
    print(f"\n=== {name} ===")
    print(result.to_string(index=False))

conn.close()
