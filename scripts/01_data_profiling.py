import pandas as pd
from pathlib import Path

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

data_path = Path("data/TechSolve - Ticket Data.xlsx")
df = pd.read_excel(data_path)

print("Dataset loaded successfully!")

# Overview of Dataset
print("\nDataset Shape")
print("-" * 40)

print(f"Rows    : {df.shape[0]:,}")
print(f"Columns : {df.shape[1]}")

print("\nFirst Record")
df.head()

# Check column names
print("\nColumn Names")

for i, col in enumerate(df.columns, start=1):
    print(f"{i:02}. {col}")

# Check data types
print("\nData Types")

print(df.info())

# Summary of profile
profile_summary = pd.DataFrame({
    "Column": df.columns,
    "Data Type": df.dtypes.astype(str).values,
    "Non-Null": df.notna().sum().values,
    "Missing": df.isna().sum().values,
    "Missing %": (df.isna().mean() * 100).round(2).values,
    "Unique Values": df.nunique().values
})

print("\nProfile Summary")
print("-" * 40)

print(profile_summary)

# Export profile to excel

output_path = Path("data/Data_Profile_Report.xlsx")

profile_summary.to_excel(output_path, index=False)

print("\nProfile report saved successfully!")