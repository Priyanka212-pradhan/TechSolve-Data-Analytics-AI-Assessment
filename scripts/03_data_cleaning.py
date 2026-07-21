import pandas as pd
from pathlib import Path

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# Set file paths
input_path = Path("data/TechSolve - Ticket Data.xlsx")
cleaned_output_path = Path("data/Cleaned_TechSolve_Tickets.xlsx")
cleaning_log_path = Path("data/CleaningLog.xlsx")

if not input_path.exists():
    raise FileNotFoundError(
        f"Input file not found : {input_path.resolve()}"
    )

# Load raw data
df_raw = pd.read_excel(input_path)

# Make a copy
df = df_raw.copy()

print("Data Cleaning")
print(f"Original rows: {len(df_raw)}")
print(f"Original Columns: {df_raw.shape[1]}")

# Cleaning Log

cleaning_log = []

def log_cleaning_step(
        step: str,
        affected_rows: int,
        details: str
) -> None: 
    "Add one transformation to cleaning log." 

    cleaning_log.append({
        "Step": step,
        "Affected Rows": affected_rows,
        "Details": details

    })

# Remove invalid ticket dates
resolved_before_created = (df["ticket_resolved_date"] < df["ticket_created_date"])
placeholder_date = (df["ticket_created_date"] == pd.Timestamp("1970-01-01"))

invalid_date = (resolved_before_created | placeholder_date)
invalid_date_count = int (invalid_date.sum())

df = df.loc[~invalid_date].copy()

log_cleaning_step(
    step="Removed invalid ticket date records",
    affected_rows=invalid_date_count,
    details=(
        "Removed records where ticket_resolved_date was earlier than ticket_created_date, or where "
        "ticket_created_date contained the placeholder value 1970-01-01. The placeholder records had "
        "non-zero response and resolution times, so the dates were internally inconsistent."
    )
)
print(f"\nInvalid data records removed: {invalid_date_count:,}")
print(f"\nRows Remaining: {len(df):,}")

remaining_resolved_before_created = (df["ticket_resolved_date"] < df["ticket_created_date"]).sum()
remaining_placeholder_dates = int((df["ticket_created_date"] == pd.Timestamp("1970-01-01")).sum())

assert remaining_resolved_before_created == 0, (f"{remaining_resolved_before_created} records still have resolution dates before creation dates.")

assert remaining_placeholder_dates == 0, (f"{remaining_placeholder_dates} placeholder dates remain.")

print("Date validation passed.")

# Standardize categories

category_mapping = {
    "Refund Req" : "Refund Request",
    "refund_request" : "Refund Request",

    "Subscription Cancel" : "Subscription Cancellation",
    "sub_cancellation" : "Subscription Cancellation",

    "account_suspension" : "Account Suspension",
    "Acct Suspension" : "Account Suspension",

    "Perf Issue" : "Performance Issue",
    "performance_issue": "Performance Issue",

    "feature_request" : "Feature Request",
    "Feature Req" : "Feature Request",

    "security_concern" : "Security Concern",
    "Security" : "Security Concern",

    "payment_problem" : "Payment Problem",
    "Payment problem" : "Payment Problem",

    "Data Sync" : "Data Sync Issue",
    "data_sync" : "Data Sync Issue",

    "BUG" : "Bug Report",
    "Bug report" : "Bug Report",
    "bug_report" : "Bug Report",

    "LOGIN ISSUE" : "Login Issue",
    "login_issue" : "Login Issue",
    "Login issue" : "Login Issue"
}

category_change_count = int(df["category"].isin(category_mapping.keys()).sum())
print(f"\nCategory values standardized: {category_change_count:,}")

df["category"] = df["category"].replace(category_mapping)

log_cleaning_step(
    step="Standardized ticket categories",
    affected_rows=int(category_change_count),
    details=(
        "Mapped abbreviated, lowercase, uppercase and underscore-separated category variants to consistent business-friendly category names."
    )
)

print(f"\nStandard Category Distribution")
print(df["category"].value_counts())

expected_categories = {
    "Feature Request",
    "Payment Problem",
    "Performance Issue",
    "Account Suspension",
    "Subscription Cancellation",
    "Data Sync Issue",
    "Refund Request",
    "Security Concern",
    "Login Issue",
    "Bug Report"
}
unexpected_categories = set(df["category"].dropna().unique()) - expected_categories

if not unexpected_categories:
    print("Category validation passed.")
else:
    print("Unexpected categories found:")
    print(unexpected_categories)

# Fill missing assignment values
fill_values = {
    "team": "Unassigned",
    "assigned_to": "Unassigned"
}

for column, replacement_value in fill_values.items():

    missing_count = int(df[column].isna().sum())

    df[column] = df[column].fillna(replacement_value)

    log_cleaning_step(
        step=f"Filled missing values in {column}",
        affected_rows=missing_count,
        details=(
            f"Replaced missing values in '{column}' with "
            f"'{replacement_value}' to improve reporting."
        )
    )

    print(
        f"{column}: {missing_count:,} values replaced "
        f"with '{replacement_value}'."
    )

# Validate assignment fields

assert df["team"].isna().sum() == 0
assert df["assigned_to"].isna().sum() == 0

print("Assignment field validation passed.")

# Treat missing account manager and browser values

additional_fill_values = {
    "account_manager": "Not Assigned",
    "browser": "Not Recorded"
}

for column, replacement_value in additional_fill_values.items():

    missing_count = int(df[column].isna().sum())

    df[column] = df[column].fillna(replacement_value)

    log_cleaning_step(
        step=f"Filled missing values in {column}",
        affected_rows=missing_count,
        details=(
            f"Replaced missing values in '{column}' with "
            f"'{replacement_value}' because missing records occurred across multiple business groups and " 
            "were treated as unrecorded operational information."
        )
    )

    print(
        f"{column}: {missing_count:,} values replaced "
        f"with '{replacement_value}'."
    )

assert df["account_manager"].isna().sum() == 0, (
    "Missing account_manager values remain."
)

assert df["browser"].isna().sum() == 0, (
    "Missing browser values remain."
)

print("Account manager and browser validation passed.")


# Final validation
expected_row_count = len(df_raw) - invalid_date_count

assert len(df) == expected_row_count, (
    f"Unexpected row count. Expected {expected_row_count:,}, "
    f"but found {len(df):,}."
)

assert df["ticket_id"].duplicated().sum() == 0, (
    "Duplicate ticket IDs found in cleaned data."
)

assert (
    df["ticket_resolved_date"] < df["ticket_created_date"]
).sum() == 0, (
    "Invalid ticket dates remain."
)

assert not unexpected_categories, (
    f"Unexpected categories remain: {unexpected_categories}"
)

assert df["team"].isna().sum() == 0, (
    "Missing team values remain."
)

assert df["assigned_to"].isna().sum() == 0, (
    "Missing assigned_to values remain."
)

assert df["account_manager"].isna().sum() == 0, (
    "Missing account_manager values remain."
)

assert df["browser"].isna().sum() == 0, (
    "Missing browser values remain."
)

print("\nFinal cleaning validation passed.")

# Create cleaning log
cleaning_log_df = pd.DataFrame(cleaning_log)

print("\nCleaning Log")
print(cleaning_log_df.to_string(index=False))


# Save cleaned dataset and cleaning log to excel
df.to_excel(
    cleaned_output_path,
    index=False
)

cleaning_log_df.to_excel(
    cleaning_log_path,
    index=False
)

print("\nFiles saved successfully.")
print(f"Cleaned dataset: {cleaned_output_path.resolve()}")
print(f"Cleaning log: {cleaning_log_path.resolve()}")
print(f"Final rows: {len(df):,}")
print(f"Final columns: {df.shape[1]}")


