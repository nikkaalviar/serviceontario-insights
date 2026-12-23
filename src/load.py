import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])

df = pd.read_csv("data/clean/contact_centre.csv")  

with engine.begin() as conn:
    conn.execute(text(Path("sql/01_schema.sql").read_text()))
    conn.execute(text("DELETE FROM contact_centre"))
    df.to_sql("contact_centre", conn, if_exists="append", index=False)
    count = conn.execute(text("SELECT COUNT(*) FROM contact_centre")).scalar_one()
    print(f"CSV rows: {len(df)}  table rows: {count}")
    if count != len(df):
        raise SystemExit("Row counts differ. Load rolled back.")