# Clean ServiceOntario contact-centre data into one tidy table

import datetime as dt
import sys
from pathlib import Path

import pandas as pd

SHEET = "Jan2016-Sep2022"
COLUMN_MAP = {
    "queue_group_line_of_business": "line_of_business",
    "month": "month",
    "year": "year",
    "calls_handled": "calls",
    "average_wait_time_minutes": "avg_wait_min",
}
TOTAL_LABELS = {"total", "grand total", "nan", ""}


def to_number(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace(r"[,\s]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def wait_to_minutes(value) -> float:
    """Accept 'mm:ss', 'hh:mm:ss', a time, a timedelta or a number."""
    if not isinstance(value, dt.timedelta):
        value = str(value).strip()
        if ":" not in value:
            return pd.to_numeric(value, errors="coerce")
        if value.count(":") == 1:
            value = "00:" + value
    return pd.to_timedelta(value, errors="coerce").total_seconds() / 60


def month_abbr(value) -> str:
    """Accept a date or text like 'Apr' / 'April' and return 'Apr'."""
    if isinstance(value, dt.date):
        return value.strftime("%b")
    return str(value).strip()[:3].title()


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = (
        df.columns.astype(str).str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    missing = set(COLUMN_MAP) - set(df.columns)
    if missing:
        raise KeyError(f"Columns not found: {missing}. Update COLUMN_MAP.")

    df = df[list(COLUMN_MAP)].rename(columns=COLUMN_MAP).dropna(subset=["month"])
    df["line_of_business"] = df["line_of_business"].astype(str).str.strip()
    df = df[~df["line_of_business"].str.lower().isin(TOTAL_LABELS)]

    df["year"] = to_number(df["year"]).astype("Int64")
    df["calls"] = to_number(df["calls"]).round().astype("Int64")
    df["avg_wait_min"] = df["avg_wait_min"].map(wait_to_minutes).astype("float")

    # Invalid months or years become NaT and are dropped.
    df["date"] = pd.to_datetime(
        df["year"].astype(str) + "-" + df["month"].map(month_abbr),
        format="%Y-%b",
        errors="coerce",
    )
    df["month"] = df["date"].dt.strftime("%b")  # CHANGED: Jan, Feb, Mar...

    return (
        df.dropna(subset=["date", "calls"])
        .drop_duplicates(subset=["line_of_business", "date"])
        .sort_values(["line_of_business", "date"])
        .drop(columns="date")
        .reset_index(drop=True)
    )


def main(
    src: str = "data/raw/serviceontario_wait_times.xlsx",
    out: str = "data/clean/contact_centre.csv",
) -> None:
    raw = pd.read_excel(src, sheet_name=SHEET)
    tidy = clean(raw)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    tidy.to_csv(out, index=False)
    print(f"Rows in: {len(raw)} | Rows out: {len(tidy)}")
    print(tidy.describe().T.to_string())
    print("\nUnique values per column:")
    print(tidy.nunique())


if __name__ == "__main__":
    main(*sys.argv[1:])