import pandas as pd
from pathlib import Path

ticket_path = Path("data/Cleaned_TechSolve_Tickets.xlsx")
holiday_path = Path("data/NZ_Public_Holidays.csv")
output_path = Path("data/Prepared_TechSolve_Tickets.xlsx")

# Check if file exists
for file_path in [ticket_path, holiday_path]:
    if not file_path.exists():
        raise FileNotFoundError(f"File Not Found: {file_path.resolve()}")
    
# Load clean and holiday dataset
tickets = pd.read_excel(ticket_path)

holidays = pd.read_csv(holiday_path)

print("Datasets loaded sucessfully");
print(f"Ticket rows: {len(tickets)}")
print(f"Holiday rows: {len(holidays)}")

# Check date type
print("\nTicket created date type:")
print(tickets["ticket_created_date"].dtype)

print("\nHoliday date type")
print(holidays["date"].dtype)

# Convert holiday date [object to datetime]
holidays["date"] = pd.to_datetime(
    holidays["date"],
    errors = "coerce"
)

invalid_holiday_dates = int(holidays["date"].isna().sum())
assert invalid_holiday_dates == 0, (
    f"{invalid_holiday_dates} Invalid holiday dates found."
)

print(f"Holiday date after conversion : {holidays['date'].dtype}")
print("Date validation passed.")
assert (
    tickets["ticket_created_date"] != pd.Timestamp("1970-01-01")
).all(), "Placeholder ticket dates remain in the cleaned dataset."

# Check date ranges before joining

print("\nTicket date range:")
print(f"Minimum: {tickets['ticket_created_date'].min()}")
print(f"Maximum: {tickets['ticket_created_date'].max()}")

print("\nHoliday date range:")
print(f"Minimum: {holidays['date'].min()}")
print(f"Maximum: {holidays['date'].max()}")

# Make ticket and holiday date match
tickets["ticket_created_day"] = tickets["ticket_created_date"].dt.normalize()
holidays["date"] = holidays["date"].dt.normalize()

# Validate holiday dataset
assert holidays["date"].duplicated().sum() == 0, ("Duplicates holidays date found")
assert holidays["date"].isna().sum() == 0, ("Missing holidays date found")
print("Holiday dataset validation passed.")

# Join two datasets
holidays = holidays.rename(
    columns={
        "date": "holiday_date",
        "region": "holiday_scope"
    }
)
prepared_tickets = tickets.merge(
    holidays,
    how = "left",
    left_on = "ticket_created_day",
    right_on = "holiday_date",
    validate = "many_to_one"
)

# Holiday Flag
prepared_tickets["holiday_name"] = (prepared_tickets["holiday_name"].fillna("Non-Holiday"))
prepared_tickets["holiday_scope"] = (prepared_tickets["holiday_scope"].fillna("Not Applicable"))
prepared_tickets["is_public_holiday"] = (prepared_tickets["holiday_name"].ne("Non-Holiday").map({
    True: "Yes",
    False: "No"
}))

# Validate holiday join
assert len(prepared_tickets) == len(tickets), ("Holiday join changed the ticket row count")
holiday_ticket_count = int ((prepared_tickets["is_public_holiday"] == "Yes").sum())
print("\nHoliday join completed")
print(f"Rows before join: {len(tickets):,}")
print(f"Rows after join: {len(prepared_tickets):,}")
print(f"Tickets created on public holidays: {holiday_ticket_count:,}")

print("\nHoliday ticket distribution")
print(prepared_tickets.loc[prepared_tickets["is_public_holiday"] == "Yes","holiday_name"].value_counts())

# Save prepared dataset
prepared_tickets.to_excel(output_path, index=False)

print("\nPrepared dataset saved successfully.")
print(f"Output file: {output_path.resolve()}")
print(f"Rows: {len(prepared_tickets):,}")
print(f"Columns: {prepared_tickets.shape[1]}")


