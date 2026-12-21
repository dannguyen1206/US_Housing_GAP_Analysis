"""Create tables in PostgreSQL, load the cleaned data, and create the analysis views."""
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))
OUT = Path("data/processed")

with engine.begin() as conn:
    conn.execute(text(Path("sql/01_schema.sql").read_text(encoding="utf-8")))

loads = [
    ("dim_state.csv", "dim_state"),
    ("permits_annual.csv", "fact_permits_annual"),
    ("population.csv", "fact_population"),
    ("mortgage_annual.csv", "fact_mortgage_rate"),
    ("housing_stock.csv", "fact_housing_stock"),
]
for file, table in loads:
    df = pd.read_csv(OUT / file)
    df.to_sql(table, engine, if_exists="append", index=False)
    print(f"{table}: {len(df)} rows")

# Analysis views (need the tables above)
with engine.begin() as conn:
    conn.execute(text(Path("sql/02_housing_gap.sql").read_text(encoding="utf-8")))
print("Created view v_housing_gap")
