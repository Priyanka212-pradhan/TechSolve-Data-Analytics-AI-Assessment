import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

excel_path = (
    PROJECT_ROOT
    / "data"
    / "TechSolve_Analytics_Dataset.xlsx"
)

csv_path = (
    PROJECT_ROOT
    / "data"
    / "TechSolve_Analytics_Dataset.csv"
)

if not excel_path.exists():
    raise FileNotFoundError(f"Excel dataset not found:\n{excel_path}")

print("Reading Excel dataset...")
df = pd.read_excel(excel_path)

print(f"Loaded {len(df):,} rows and {len(df.columns)} columns")

print("Writing CSV dataset...")
df.to_csv(csv_path, index=False, encoding="utf-8-sig")

print(f"CSV created successfully:\n{csv_path}")
print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")