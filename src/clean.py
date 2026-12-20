# Clean ServiceOntario contact-centre data into one tidy table

import calendar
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

TOTAL_LABELS = {"total", "grand total", "nan", ""}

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

MONTH_LOOKUP = {abbr.lower(): i for i, abbr in enumerate(calendar.month_abbr) if abbr}

def month_to_number(value):
    """Accept a date/Timestamp or text like 'Apr' / 'April' and return 1-12."""
    
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return pd.NA
    if isinstance(value, (dt.datetime, dt.date)):
        return value.month
    return MONTH_LOOKUP.get(str(value).strip().lower()[:3], pd.NA)

def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = [normalize_header(c) for c in df.columns]
    missing = set(COLUMN_MAP) - set(df.columns)
    if missing:
        raise KeyError(f"Columns not found: {missing}. Update COLUMN_MAP.")
    df = df[list(COLUMN_MAP)].rename(columns=COLUMN_MAP).dropna(how="all")
    
    df["line_of_business"] = df["line_of_business"].astype(str).str.strip()

    df = df[~df["line_of_business"].str.lower().isin(TOTAL_LABELS)]

    df["calls"] = to_number(df["calls"]).round().astype("Int64")

    df["avg_wait_min"] = df.pop("avg_wait").map(wait_to_minutes)

    df["year"] = to_number(df["year"]).astype("Int64")
    df["month_num"] = df["month"].map(month_to_number).astype("Int64")
    df = df.dropna(subset=["year", "month_num", "calls"])

    df["period"] = pd.to_datetime(
        {"year": df["year"].astype("int64"),
         "month": df["month_num"].astype("int64"),
         "day": 1}
    )
    df["month"] = df["period"].dt.strftime("%b")

    df = df.drop_duplicates(subset=["line_of_business", "period"])
    df = df.sort_values(["line_of_business", "period"]).reset_index(drop=True)
    return df.drop(columns=["month_num", "period"])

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