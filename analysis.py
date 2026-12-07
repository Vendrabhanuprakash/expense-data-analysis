"""Clean fictional expenses and summarize spending by category."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save charts without opening a desktop window.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

COLUMNS = ["Expense_ID", "Date", "Category", "Description", "Amount"]


def load_expenses(path):
    """Read the CSV as text so validation can inspect the original values."""
    try:
        return pd.read_csv(path, dtype="string")
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=COLUMNS, dtype="string")


def clean_expenses(raw):
    """Return the cleaned data and counts for the cleaning report."""
    missing_columns = [column for column in COLUMNS if column not in raw]
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    data = raw[COLUMNS].astype("string")
    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().apply(lambda column: column.str.strip())
    data = data.replace("", pd.NA)
    missing_values = data.isna().sum()

    dates = pd.to_datetime(data["Date"], format="%Y-%m-%d", errors="coerce")
    # A round-trip check also rejects dates with non-padded months or days.
    valid_dates = dates.dt.strftime("%Y-%m-%d").eq(data["Date"]).fillna(False)
    invalid_dates = int((data["Date"].notna() & ~valid_dates).sum())
    amounts = pd.to_numeric(data["Amount"], errors="coerce").to_numpy(
        dtype=float, na_value=np.nan
    )
    valid_amounts = np.isfinite(amounts) & (amounts > 0)
    keep = data["Expense_ID"].notna() & valid_dates & valid_amounts

    data["Date"] = dates
    data["Amount"] = amounts
    data["Category"] = (
        data["Category"].str.replace(r"\s+", " ", regex=True).str.title()
        .fillna("Uncategorized")
    )
    data["Description"] = data["Description"].fillna("No description")
    report = {
        "duplicates": duplicates,
        "missing_values": missing_values,
        "invalid_dates": invalid_dates,
        "invalid_amounts": int((~valid_amounts).sum() - missing_values["Amount"]),
        "rejected_rows": int((~keep).sum()),
    }
    return data.loc[keep].reset_index(drop=True), report


def summarize_expenses(cleaned):
    """Return category totals, overall statistics and the leading category."""
    totals = (
        cleaned.groupby("Category", as_index=False)["Amount"].sum()
        .rename(columns={"Amount": "Total_Amount"})
        .sort_values(["Total_Amount", "Category"], ascending=[False, True])
        .reset_index(drop=True)
    )
    amounts = cleaned["Amount"].to_numpy(dtype=float)
    stats = {"total": 0.0, "average": None, "minimum": None, "maximum": None}
    highest_category = None
    if amounts.size:
        stats = {
            "total": float(np.sum(amounts)),
            "average": float(np.mean(amounts)),
            "minimum": float(np.min(amounts)),
            "maximum": float(np.max(amounts)),
        }
        highest_category = totals.loc[0, "Category"]
    return totals, stats, highest_category


def save_chart(totals, path):
    """Save a labeled horizontal bar chart, including an empty-data state."""
    fig, ax = plt.subplots(figsize=(8, max(3.4, 1.5 + 0.48 * len(totals))),
                           layout="constrained")
    ax.set_title("Expenses by category", loc="left", fontsize=17,
                 fontweight="bold", pad=14)
    ax.set_xlabel("Total spending (INR)")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_axisbelow(True)

    if totals.empty:
        ax.set_yticks([])
        ax.text(0.5, 0.5, "No valid expenses to display",
                transform=ax.transAxes, ha="center", va="center")
    else:
        colors = ["#134e4a"] + ["#3686a0"] * (len(totals) - 1)
        bars = ax.barh(totals["Category"], totals["Total_Amount"], color=colors)
        ax.invert_yaxis()
        ax.bar_label(bars, labels=[f"{value:,.2f}" for value in totals["Total_Amount"]],
                     padding=5)
        ax.set_xlim(0, totals["Total_Amount"].max() * 1.23)
        ax.grid(axis="x", color="#dce5eb")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def run_analysis(input_path="expenses.csv", output_dir="."):
    """Run the full analysis using paths relative to the working directory."""
    raw = load_expenses(input_path)
    print(f"Original dataset ({len(raw)} rows)")
    print(raw.to_string(index=False))
    print()
    raw.info()

    cleaned, report = clean_expenses(raw)
    print(f"\nExact duplicate rows removed: {report['duplicates']}")
    print("Missing values by column after deduplication:")
    print(report["missing_values"].to_string())
    print(f"Invalid nonmissing dates: {report['invalid_dates']}")
    print(f"Invalid nonmissing amounts: {report['invalid_amounts']}")
    print(f"Rows rejected after deduplication: {report['rejected_rows']}")
    print(f"Cleaned rows: {len(cleaned)}")

    totals, stats, highest_category = summarize_expenses(cleaned)
    print("\nCategory totals (INR)")
    print(totals.to_string(index=False) if not totals.empty else "No valid expenses")
    for name, value in stats.items():
        formatted = f"INR {value:,.2f}" if value is not None else "N/A"
        print(f"{name.title()} expense: {formatted}")
    print(f"Highest spending category: {highest_category or 'N/A'}")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_dir / "clean.csv", index=False, date_format="%Y-%m-%d")
    totals.to_csv(output_dir / "category_totals.csv", index=False)
    save_chart(totals, output_dir / "expense_chart.png")


if __name__ == "__main__":
    run_analysis()
