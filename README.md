# Expense Data Cleaning & Exploratory Analysis

**Vision Spark Solutions Internship · Week 01**

This project takes a fictional July 2026 expense ledger, cleans it with Pandas, calculates spending statistics with NumPy, and visualizes category totals with Matplotlib. All expenses are in Indian rupees (INR).

## Objectives

- Inspect the raw dataset and detect duplicate, missing, and invalid entries.
- Apply explicit cleaning rules and export the resulting records.
- Summarize individual expenses and compare spending across categories.
- Test the pipeline on ordinary inputs and edge cases.

## Technologies

Python 3.12 runs the project. Pandas reads, cleans, groups, and exports the data. NumPy checks that amounts are finite and computes the sum, mean, minimum, and maximum. Matplotlib saves a PNG chart using its headless Agg backend. The standard-library `unittest` module runs the tests.

## Dataset

`expenses.csv` is an original fictional dataset with 30 data rows. It includes exact duplicates, blank fields, inconsistent capitalization and whitespace in categories, an impossible date, and several invalid amounts.

| Column | Meaning |
| --- | --- |
| `Expense_ID` | Fictional identifier for an expense |
| `Date` | Expense date in `YYYY-MM-DD` format |
| `Category` | Spending group, such as Food or Utilities |
| `Description` | Short purchase label |
| `Amount` | Expense value in INR |

## Data cleaning methodology

1. Load all fields as text. Display the original records, row count, column types, and non-null counts.
2. Remove exact duplicate rows, keeping the first occurrence. Trim surrounding whitespace and count missing values by column, treating whitespace-only fields as missing.
3. Standardize categories by collapsing internal whitespace and applying title case. Use `Uncategorized` for a missing category and `No description` for a missing description.
4. Parse dates and check that they are real calendar dates written in `YYYY-MM-DD` format. Convert amounts to numbers and require a finite value greater than zero.
5. Drop rows with a missing ID, a missing or invalid date, or a missing or invalid amount. This avoids inventing transaction dates or amounts.
6. Group the cleaned records by category and sort by total spending in descending order. If category totals tie, alphabetical order determines which category is listed first.

## Installation and execution

From the project directory, create a virtual environment and install the dependencies.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis.py
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` to activate the environment.

The script prints the cleaning report and spending summary. It creates or refreshes `clean.csv`, `category_totals.csv`, and `expense_chart.png` in the project directory.

## Analysis results

2 exact duplicates were removed from the 30 raw rows. After deduplication, one value was missing in each column. The missing category and description were filled. Eight rows were dropped for required-field issues, including one invalid nonmissing date and four invalid nonmissing amounts. The cleaned dataset contains 20 records.

| Metric | Result |
| --- | ---: |
| Total expense | ₹6,983.00 |
| Average individual expense | ₹349.15 |
| Minimum individual expense | ₹60.00 |
| Maximum individual expense | ₹940.00 |
| Highest spending category | Utilities |

| Category | Total (INR) |
| --- | ---: |
| Utilities | 1,938.00 |
| Household | 1,525.00 |
| Learning | 1,280.00 |
| Food | 860.00 |
| Transport | 855.00 |
| Health | 430.00 |
| Uncategorized | 95.00 |

### Observations

- Utilities account for 27.8% of recorded spending and include the largest individual expense, a ₹940 electricity bill.
- Food and Transport are close, with only ₹5 separating their category totals.
- The ₹95 uncategorized expense remains in the overall total because its date, ID, and amount are valid.

### Limitations

- One fictional month cannot establish spending trends or support conclusions about real households.
- Exact-row deduplication can miss near-duplicate or conflicting entries. Category standardization fixes spacing and capitalization. It leaves synonyms and spelling differences as separate categories.
- Dropping incomplete records can understate the original ledger’s spending. The positive amount rule assumes the ledger tracks purchases and excludes refunds and zero-value entries.

## Chart preview

![Horizontal bar chart showing total spending in INR for each category](expense_chart.png)

## Testing

```bash
python -m unittest -v
```

All eight tests passed on Python 3.12.14. The suite covers normal processing and file exports, duplicates, missing fields, invalid amounts, invalid dates, empty inputs, a single record, and category totals. The captured command output is in [testing_evidence.txt](testing_evidence.txt).
