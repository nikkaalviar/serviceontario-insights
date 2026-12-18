import sys
import pandas as pd

path = r"data\raw\serviceontario_wait_times_and_call_volumes.xlsx"
sheets = pd.read_excel(path, sheet_name=None, header=None)
for name, df in sheets.items():
    print(f"\n=== Sheet: {name} shape={df.shape}")
    print(df.head(15).to_string())