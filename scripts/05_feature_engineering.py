import pandas as pd
from pathlib import Path

input_path = Path("data/Prepared_TechSolve_Tickets.xlsx")
output_path = Path("data/TechSolve_Analytics_Dataset.xlsx")

if not input_path.exists():
    raise FileNotFoundError(
        f"Prepared dataset not found: {input_path.resolve()}"
    )

df = pd.read_excel(input_path)
input_row_count = len(df)


print("Feature Engineering")
print(f"Input rows: {len(df):,}")
print(f"Input columns: {df.shape[1]}")

# Create reporting category and subcategory fields
df["reporting_category"] = (df["category"].astype("string").str.strip())
df["reporting_subcategory"] = (df["service_area"].astype("string").str.strip())

# Create combined reporting label
df["category_service_area"] = (df["reporting_category"] + " - " + df["reporting_subcategory"])
print("\nSample category-service area values:")
print(
    df[
        [
            "category",
            "service_area",
            "reporting_category",
            "reporting_subcategory",
            "category_service_area"
        ]
    ].head(10)
)
assert df["reporting_category"].isna().sum() == 0, ("Missing reporting_category values found.")
assert df["reporting_subcategory"].isna().sum() == 0, ("Missing reporting_subcategory values found.")
assert df["category_service_area"].isna().sum() == 0, ("Missing category_service_area values found.")

expected_combinations = (df["category"].nunique() * df["service_area"].nunique())
actual_combinations = df["category_service_area"].nunique()

print(
    f"\nUnique category-service combinations: "
    f"{actual_combinations:,}"
)

print(
    f"Maximum possible combinations: "
    f"{expected_combinations:,}"
)

# Create month and quarter reporting fields
created_dates = pd.to_datetime(df["ticket_created_date"], errors="coerce",)

# Validate dates before filtering
assert created_dates.isna().sum() == 0, ("Invalid ticket_created_date values found.")

# Restrict the final analytical dataset to the required reporting period
reporting_years = [2024, 2025]

df = df[created_dates.dt.year.isin(reporting_years)].copy()
filtered_row_count = len(df)
removed_row_count = input_row_count - filtered_row_count

print(
    f"Rows excluded outside 2024–2025: "
    f"{removed_row_count:,}"
)

# Recreate the date series after filtering so its index matches df
created_dates = pd.to_datetime(df["ticket_created_date"], errors="coerce",)

print("\nReporting-period filter applied: 2024–2025")
print(f"Rows after reporting-period filter: {len(df):,}")
print(created_dates.dt.year.value_counts().sort_index())

df["ticket_created_month"] = created_dates.dt.month_name()
df["ticket_created_month_number"] = created_dates.dt.month
df["ticket_created_quarter"] = (
    "Q"
    + created_dates.dt.quarter.astype("Int64").astype("string")
)
df["ticket_created_year"] = created_dates.dt.year

# Validate
assert set(df["ticket_created_year"].unique()).issubset({2024, 2025}), "Years outside the 2024–2025 reporting period were found."

assert df["ticket_created_year"].between(2024, 2025).all(), ("Invalid reporting year found.")
assert df["ticket_created_month"].isna().sum() == 0, ("Missing ticket_created_month values found.")
assert df["ticket_created_month_number"].isna().sum() == 0, ("Missing ticket_created_month_number values found.")
assert df["ticket_created_month_number"].between(1, 12).all(), ("Invalid month numbers found.")
assert df["ticket_created_quarter"].isna().sum() == 0, ("Missing ticket_created_quarter values found.")
assert df["ticket_created_year"].isna().sum() == 0, ("Missing ticket_created_year values found.")

print("Date feature validation passed.")
print(df["ticket_created_year"].value_counts().sort_index())

# Save to excel
df.to_excel(output_path, index=False)

print("\nFeature engineering completed.")
print(f"Output file: {output_path.resolve()}")
print(f"Final rows: {len(df):,}")
print(f"Final columns: {df.shape[1]}")
