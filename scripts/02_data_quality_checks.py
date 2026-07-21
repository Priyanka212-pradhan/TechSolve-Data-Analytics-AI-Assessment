import pandas as pd
from pathlib import Path

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# Load dataset
data_path = Path("data/TechSolve - Ticket Data.xlsx")
df = pd.read_excel(data_path)


print("DATA QUALITY CHECKS")

# Check Duplicate Rows
duplicate_rows = df.duplicated().sum()
print(f"\n Duplicate rows : {duplicate_rows}")

# Check duplicate ticket ids
duplicate_ticket_id = df.duplicated(subset=["ticket_id"]).sum()
print(f"\n Duplicate ticket ids : {duplicate_ticket_id}")

# Check missing values
missing = (df.isnull().sum().reset_index())
missing.columns = ["Column", "Missing Values"]
print (missing)

# Check inconsistency

columns_to_check = [
    "status",
    "priority",
    "category",
    "team",
    "channel",
    "sla_breached",
    "escalated"
]

for col in columns_to_check:
    print (f"\n{col.upper()}")
    # print(df[col].unique())
    print(df[col].value_counts(dropna=False))

# Check summary of numerical columns

numeric_columns = [
    "monthly_contract_value",
    "customer_tenure_months",
    "sla_target_hours",
    "first_response_time_hours",
    "resolution_time_hours",
    "csat_score",
    "issue_complexity_score",
    "previous_tickets"
]

print("\nNumeric Summary")

numeric_summary = df[numeric_columns].describe().T.round(2)
print(numeric_summary)

numeric_summary.to_excel("data/Numeric_Summary.xlsx")
print("Numeric summary saved successfully")

# Check invalid dates for ticket resolved

invalid_dates = df[
    df["ticket_resolved_date"] < df["ticket_created_date"]
].copy()

print(f"\nTickets resolved before creation: {len(invalid_dates)}")

# Calculate how many days the dates differ
invalid_dates["day_difference"] = (invalid_dates["ticket_created_date"] - invalid_dates["ticket_resolved_date"]
).dt.days

print("\nInvalid Date Records")
print("-" * 80)

print(
    invalid_dates[
        [
            "ticket_id",
            "ticket_created_date",
            "ticket_resolved_date",
            "status",
            "resolution_time_hours",
            "day_difference",
        ]
    ].to_string(index=False)
)

print("\nDay Difference Counts")
print(invalid_dates["day_difference"].value_counts())

# Save invalid-date records
invalid_dates.to_excel("data/Invalid_Date_Records.xlsx", index=False)

print("\nInvalid date records saved successfully.")

# Check for negative values
numeric_columns = [
    "monthly_contract_value",
    "sla_target_hours",
    "first_response_time_hours",
    "resolution_time_hours",
    "customer_tenure_months",
    "previous_tickets"
]

for col in numeric_columns:
    negative_count = (df[col] < 0).sum()
    print(f"{col}: {negative_count}")

# Check account type against company and industry

print("\nCompany Name by Account Type")
print(
    pd.crosstab(
        df["account_type"],
        df["company_name"].isna(),
        margins=True
    )
)

print("\nIndustry by Account Type")
print(
    pd.crosstab(
        df["account_type"],
        df["industry"].isna(),
        margins=True
    )
)

residential_company = df[
    (df["account_type"] == "Residential") &
    (df["company_name"].notna())
]

print(residential_company[
    ["customer_id", "customer_name", "company_name"]
].head(10))

# Check assignment rows and team by status
print("\nMissing team by status:")
print(
    df.loc[df["team"].isna(), "status"]
    .value_counts(dropna=False)
)

print("\nMissing assigned_to by status:")
print(
    df.loc[df["assigned_to"].isna(), "status"]
    .value_counts(dropna=False)
)

print(
    "\nSame rows missing team and assigned_to:",
    (
        df["team"].isna() ==
        df["assigned_to"].isna()
    ).all()
)

# Investigate account_manager missing values
print("\nAccount Manager Missing by Account Type")
print(
    pd.crosstab(
        df["account_type"],
        df["account_manager"].isna(),
        margins=True
    )
)
# Investigate browser missing values

print("\nBrowser Missing by Channel")
print(pd.crosstab(df["channel"], df["browser"].isna(), margins=True))