import pandas as pd


def _exclude_unassigned(
    df: pd.DataFrame,
    col: str = "team",
) -> pd.DataFrame:
    """Return a copy excluding rows assigned to the Unassigned group."""

    working_df = df.copy()

    return working_df[
        working_df[col]
        .astype(str)
        .str.strip()
        .str.lower()
        .ne("unassigned")
    ].copy()


def highest_sla_breach_team(df: pd.DataFrame) -> str:
    """Find operational teams with the highest SLA breach rate."""

    working_df = _exclude_unassigned(df)

    working_df["sla_breach_flag"] = (
        working_df["sla_breached"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .astype(int)
    )

    result = (
        working_df.groupby("team", dropna=False)
        .agg(
            total_tickets=("ticket_id", "nunique"),
            breached_tickets=("sla_breach_flag", "sum"),
            sla_breach_rate=("sla_breach_flag", "mean"),
        )
        .reset_index()
        .sort_values(
            ["sla_breach_rate", "total_tickets"],
            ascending=[False, False],
        )
    )

    result["sla_breach_rate"] = result["sla_breach_rate"] * 100

    top_rows = result.head(5)

    return (
        "SLA breach rate by operational team:\n\n"
        + top_rows.to_string(
            index=False,
            formatters={
                "sla_breach_rate": lambda value: f"{value:.2f}%"
            },
        )
    )


def fastest_resolution_team(df: pd.DataFrame) -> str:
    """Find teams with the lowest average resolution time."""

    working_df = df.dropna(
        subset=["team", "resolution_time_hours"]
    ).copy()

    working_df = _exclude_unassigned(working_df)

    result = (
        working_df.groupby("team", dropna=False)
        .agg(
            total_resolved_tickets=("ticket_id", "nunique"),
            average_resolution_hours=(
                "resolution_time_hours",
                "mean",
            ),
        )
        .reset_index()
        .sort_values(
            ["average_resolution_hours", "total_resolved_tickets"],
            ascending=[True, False],
        )
    )

    top_rows = result.head(5)

    return (
        "Teams with the fastest average resolution time:\n\n"
        + top_rows.to_string(
            index=False,
            formatters={
                "average_resolution_hours": (
                    lambda value: f"{value:.2f} hours"
                )
            },
        )
    )


def lowest_csat_team(df: pd.DataFrame) -> str:
    """Find teams with the lowest average customer satisfaction."""

    minimum_responses = 30

    working_df = df.dropna(
        subset=["team", "csat_score"]
    ).copy()

    working_df = _exclude_unassigned(working_df)

    result = (
        working_df.groupby("team", dropna=False)
        .agg(
            csat_responses=("csat_score", "count"),
            average_csat=("csat_score", "mean"),
        )
        .reset_index()
    )

    result = result[
        result["csat_responses"] >= minimum_responses
    ].copy()

    result = result.sort_values(
        ["average_csat", "csat_responses"],
        ascending=[True, False],
    )

    bottom_rows = result.head(5)

    if bottom_rows.empty:
        return (
            "No operational team had at least "
            f"{minimum_responses} valid CSAT responses."
        )

    return (
        "Teams with the lowest average customer satisfaction:\n\n"
        + bottom_rows.to_string(
            index=False,
            formatters={
                "average_csat": lambda value: f"{value:.2f}"
            },
        )
    )


def highest_ticket_category(df: pd.DataFrame) -> str:
    """Find reporting categories generating the most unique tickets."""

    category_column = (
        "reporting_category"
        if "reporting_category" in df.columns
        else "category"
    )

    result = (
        df.groupby(category_column, dropna=False)
        .agg(
            total_tickets=("ticket_id", "nunique")
        )
        .reset_index()
        .sort_values(
            "total_tickets",
            ascending=False,
        )
    )

    top_rows = result.head(5)

    return (
        "Categories with the highest ticket volume:\n\n"
        + top_rows.to_string(index=False)
    )


def highest_escalation_team(df: pd.DataFrame) -> str:
    """Find operational teams with the highest escalation rate."""

    working_df = _exclude_unassigned(df)

    working_df["escalated_flag"] = (
        working_df["escalated"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .astype(int)
    )

    result = (
        working_df.groupby("team", dropna=False)
        .agg(
            total_tickets=("ticket_id", "nunique"),
            escalated_tickets=("escalated_flag", "sum"),
            escalation_rate=("escalated_flag", "mean"),
        )
        .reset_index()
        .sort_values(
            ["escalation_rate", "total_tickets"],
            ascending=[False, False],
        )
    )

    result["escalation_rate"] = result["escalation_rate"] * 100

    top_rows = result.head(5)

    return (
        "Escalation rate by operational team:\n\n"
        + top_rows.to_string(
            index=False,
            formatters={
                "escalation_rate": lambda value: f"{value:.2f}%"
            },
        )
    )


def ticket_trend_over_time(
    df: pd.DataFrame,
    period: str = "month",
) -> str:
    """
    Show ticket volume, average resolution time, and SLA breach rate
    over time.

    Args:
        period: Either "month" or "quarter".
    """

    period = period.strip().lower()

    if period not in {"month", "quarter"}:
        return "Invalid period. Please use 'month' or 'quarter'."

    working_df = df.dropna(
        subset=["ticket_created_date"]
    ).copy()

    working_df["ticket_created_date"] = pd.to_datetime(
        working_df["ticket_created_date"],
        errors="coerce",
    )

    working_df = working_df.dropna(
        subset=["ticket_created_date"]
    ).copy()

    frequency = "M" if period == "month" else "Q"

    period_column = (
        "ticket_created_month"
        if period == "month"
        else "ticket_created_quarter"
    )

    # Create a consistently sortable year-period field rather than relying
    # on month names such as January, February, and March.
    working_df[period_column] = (
        working_df["ticket_created_date"]
        .dt.to_period(frequency)
        .astype(str)
    )

    working_df["sla_breach_flag"] = (
        working_df["sla_breached"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .astype(int)
    )

    result = (
        working_df.groupby(period_column, dropna=False)
        .agg(
            tickets=("ticket_id", "nunique"),
            avg_resolution_hours=(
                "resolution_time_hours",
                "mean",
            ),
            sla_breach_rate=("sla_breach_flag", "mean"),
        )
        .reset_index()
        .sort_values(period_column)
    )

    result["sla_breach_rate"] = (
        result["sla_breach_rate"] * 100
    )

    return (
        f"Ticket trend by {period}:\n\n"
        + result.to_string(
            index=False,
            formatters={
                "avg_resolution_hours": (
                    lambda value: f"{value:.1f} hrs"
                ),
                "sla_breach_rate": (
                    lambda value: f"{value:.1f}%"
                ),
            },
        )
    )


def holiday_vs_regular_day(df: pd.DataFrame) -> str:
    """
    Compare ticket performance on holiday-enriched dates and regular days.
    """

    required_columns = {
        "is_public_holiday",
        "holiday_name",
        "ticket_id",
        "resolution_time_hours",
        "sla_breached",
    }

    missing_columns = required_columns.difference(df.columns)

    if missing_columns:
        return (
            "Holiday analysis cannot be completed because these columns "
            f"are missing: {sorted(missing_columns)}"
        )

    working_df = df.copy()

    working_df["sla_breach_flag"] = (
        working_df["sla_breached"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .astype(int)
    )

    result = (
        working_df.groupby(
            "is_public_holiday",
            dropna=False,
        )
        .agg(
            tickets=("ticket_id", "nunique"),
            avg_resolution_hours=(
                "resolution_time_hours",
                "mean",
            ),
            sla_breach_rate=("sla_breach_flag", "mean"),
        )
        .reset_index()
    )

    result["sla_breach_rate"] = (
        result["sla_breach_rate"] * 100
    )

    holiday_mask = (
        working_df["is_public_holiday"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
    )

    top_holidays = (
        working_df.loc[holiday_mask, "holiday_name"]
        .dropna()
        .value_counts()
        .head(5)
    )

    holiday_text = (
        top_holidays.to_string()
        if not top_holidays.empty
        else "No holiday ticket records were found."
    )

    return (
        "Holiday-enriched date versus regular day comparison:\n\n"
        + result.to_string(
            index=False,
            formatters={
                "avg_resolution_hours": (
                    lambda value: f"{value:.1f} hrs"
                ),
                "sla_breach_rate": (
                    lambda value: f"{value:.1f}%"
                ),
            },
        )
        + "\n\nTop holiday names by ticket volume:\n\n"
        + holiday_text
    )


def region_performance(df: pd.DataFrame) -> str:
    """
    Show ticket volume, average resolution time, and SLA breach rate by
    New Zealand region.
    """

    working_df = df.dropna(
        subset=["region"]
    ).copy()

    working_df["sla_breach_flag"] = (
        working_df["sla_breached"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .astype(int)
    )

    result = (
        working_df.groupby("region", dropna=False)
        .agg(
            tickets=("ticket_id", "nunique"),
            avg_resolution_hours=(
                "resolution_time_hours",
                "mean",
            ),
            sla_breach_rate=("sla_breach_flag", "mean"),
        )
        .reset_index()
        .sort_values(
            "tickets",
            ascending=False,
        )
    )

    result["sla_breach_rate"] = (
        result["sla_breach_rate"] * 100
    )

    return (
        "Performance by region:\n\n"
        + result.to_string(
            index=False,
            formatters={
                "avg_resolution_hours": (
                    lambda value: f"{value:.1f} hrs"
                ),
                "sla_breach_rate": (
                    lambda value: f"{value:.1f}%"
                ),
            },
        )
    )


def custom_data_query(
    df: pd.DataFrame,
    group_by: str,
    agg_column: str,
    agg_function: str,
    sort_order: str = "highest",
) -> str:
    """
    Group ticket data by an approved field and apply an approved
    aggregation.

    This provides flexible analysis without executing model-generated
    Python code.
    """

    allowed_group_cols = {
        "channel",
        "priority",
        "region",
        "customer_segment",
        "category",
        "reporting_category",
        "status",
        "service_area",
        "team",
        "sla_breached",
        "escalated",
        "is_public_holiday",
    }

    allowed_agg_cols = {
        "csat_score",
        "resolution_time_hours",
        "ticket_id",
        "issue_complexity_score",
        "customer_tenure_months",
    }

    allowed_functions = {
        "mean",
        "count",
        "nunique",
        "sum",
        "median",
    }

    allowed_sort_orders = {
        "highest",
        "lowest",
    }

    group_by = group_by.strip().lower()
    agg_column = agg_column.strip().lower()
    agg_function = agg_function.strip().lower()
    sort_order = sort_order.strip().lower()

    if group_by not in allowed_group_cols:
        return (
            f"Cannot group by '{group_by}'. "
            f"Allowed columns: {sorted(allowed_group_cols)}"
        )

    if agg_column not in allowed_agg_cols:
        return (
            f"Cannot aggregate '{agg_column}'. "
            f"Allowed columns: {sorted(allowed_agg_cols)}"
        )

    if agg_function not in allowed_functions:
        return (
            f"Unknown aggregation '{agg_function}'. "
            f"Allowed functions: {sorted(allowed_functions)}"
        )

    if sort_order not in allowed_sort_orders:
        return (
            "Sort order must be either 'highest' or 'lowest'."
        )

    requested_columns = {
        group_by,
        agg_column,
    }

    missing_columns = requested_columns.difference(df.columns)

    if missing_columns:
        return (
            "The requested analysis cannot be completed because these "
            f"columns are missing: {sorted(missing_columns)}"
        )

    working_df = df.copy()

    if group_by == "team":
        working_df = _exclude_unassigned(
            working_df,
            col="team",
        )

    # Remove missing values from the aggregation field so that averages and
    # other calculations use only valid observations.
    working_df = working_df.dropna(
        subset=[group_by, agg_column]
    ).copy()

    if working_df.empty:
        return (
            "No valid records were available for the requested analysis."
        )

    result = (
        working_df.groupby(
            group_by,
            dropna=False,
        )[agg_column]
        .agg(agg_function)
        .round(2)
        .reset_index()
        .sort_values(
            agg_column,
            ascending=(sort_order == "lowest"),
        )
    )

    return (
        f"{agg_function.title()} of {agg_column} by {group_by}, "
        f"ordered from {sort_order}:\n\n"
        + result.to_string(index=False)
    )


def unsupported_question() -> str:
    """Return guidance when no approved function matches."""

    return (
        "I could not answer that question using the available ticket-data "
        "tools. Try asking about ticket trends, team performance, SLA "
        "breaches, escalation rates, categories, regions, channels, "
        "priorities, CSAT, resolution time, or holidays."
    )