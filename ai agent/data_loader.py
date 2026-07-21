import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
data_path = BASE_DIR / "data" / "TechSolve_Analytics_Dataset.csv"

if not data_path.exists():
    raise FileNotFoundError(f"Dataset not found:\n{data_path}")

date_columns = [
    "ticket_created_date",
    "ticket_resolved_date",
    "holiday_date",
]

header = pd.read_csv(data_path, nrows=0)
available_date_columns = [
    column for column in date_columns
    if column in header.columns
]

df = pd.read_csv(
    data_path,
    low_memory=False,
    parse_dates=available_date_columns,
)

if "ticket_created_date" in df.columns:
    loaded_years = sorted(
        df["ticket_created_date"]
        .dropna()
        .dt.year
        .astype(int)
        .unique()
        .tolist()
    )

    if not set(loaded_years).issubset({2024, 2025}):
        raise ValueError(
            "The AI-agent dataset contains years outside 2024–2025: "
            f"{loaded_years}"
        )

    print(f"Reporting years: {loaded_years}")

print(f"Loaded {len(df):,} rows and {len(df.columns)} columns")