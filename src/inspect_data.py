import sys
import pandas as pd

raw = pd.read_excel("data/raw/serviceontario_wait_times.xlsx", sheet_name="Jan2016-Sep2022")
print(raw["Month"].map(type).value_counts())   # use your real header name
print(raw["Month"].head(10).tolist())
    