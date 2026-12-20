# Clean ServiceOntar contact-centre data into one tidy table

import datetime as dt
import re
import sys
from pathlib import Path
import pandas as pd

SHEET = 'Jan2016-Sep2022'
HEADER_ROW = 0
COLUMN_MAP = {
    "queue_group_line_of_business" : "line_of_business",
    "month" : "month", 
    "year" : "year",
    "calls_handled" : "calls",
    "average_wait_time_minutes" : "avg_wait"
}
TOTAL_LABELS = {"nan", ""}

def normalize_header(name) -> str:
    name = str(name).replace("\xa0", " ").strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_")

def to_number(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace(r"[,\s]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")

def wait_to_minutes(value) -> float:
    """ Accept ',,:ss', 'hh:mm:ss', a time, a timedelta or a number """

    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return float("nan")
    
    if isinstance(value, dt.time):
        return value.hour * 60 + value.minute + value.second / 60
    
    if isinstance(value, (dt.timedelta, pd.Timedelta)):
        return value.total_seconds() / 60
    
    text = str(value).strip()
    try:
        if ":" in text:
            parts = [float(p) for p in text.split(":")]
            while len(parts) < 3:
                parts.insert(0, 0.0)
            hours, minutes, seconds = parts
            return hours * 60 + minutes + seconds / 60
        return float(text)
    except ValueError:
        return float("nan")

def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = [normalize_header(c) for c in df.columns]
    missing = set(COLUMN_MAP) - set(df.columns)
    if missing:
        raise KeyError(f"Columns not found: {missing}. Update COLUMN_MAP.")
    df = df[list(COLUMN_MAP)].rename(columns=COLUMN_MAP).dropna(how="all")

    df["month"] = (pd.to_datetime(df["month"], errors="coerce")
                   .dt.to_period("M").dt.to_timestamp())
    
    df["line_of_business"] = df["line_of_business"].astype(str).str.strip()

    df = df[~df["line_of_business"].str.lower().isin(TOTAL_LABELS)]

    df["calls"] = to_number(df["calls"]).round().astype("Int64")

    df["avg_wait_min"] = df.pop("avg_wait").map(wait_to_minutes)

    df = df.dropna(subset=["month", "calls"])
    df = df.drop_duplicates(subset=["month", "line_of_business"])
    return df.sort_values(["line_of_business", "month"]).reset_index(drop=True)

def main(
        src: str = "data/raw/serviceontario_wait_times.xlsx", 
        out: str = "data/clean/contact_centre.csv") -> None:
        raw = pd.read_excel(src,sheet_name=SHEET, header=HEADER_ROW)
        tidy = clean(raw)
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        tidy.to_csv(out, index=False)
        print(f"Rows in: {len(raw)} | Rows out: {len(tidy)}")
        print(tidy.describe(include="all").T)

if __name__ == "__main__":
    main(sys.argv[1]) if len(sys.argv) > 1 else main()