# Legacy Data Migrator: Converting Unstructured Excel Chaos into SQL Precision

**Project Type**: Data Engineering / ETL Automation  
**Tools**: Python, Pandas, SQL, OpenPyXL  
**Status**: Completed

---

## 1. Problem
A mid-sized financial services client was struggling with a legacy "system" built entirely on fragmented Excel spreadsheets. Over 5 years of accumulated data (transactions, customer records) resulted in:
- **No Source of Truth**: Data was scattered across multiple files with inconsistent naming conventions.
- **Data Corruption**: Important fields like `Transaction Date` contained mixed formats (text `Jan 1st`, timestamps, and Excel serial numbers). Numeric fields contained notes like "TBD" or "Refunded".
- **Business Risk**: Critical reporting relied on manual copy-pasting, leading to a 15% error rate in monthly reconciliation.

## 2. Gaps
The existing manual process had critical deficiencies:
- **Lack of Validation**: No constraints prevented users from entering text in currency fields or creating duplicate customer entries.
- **Scalability Ceiling**: The primary spreadsheet had reached 50,000 rows, causing frequent crashes and version control nightmares.
- **Security Vulnerability**: Sensitive client emails and financial data were stored in unencrypted files emailed between staff.

## 3. Solution
I engineered a robust **Python-based ETL (Extract, Transform, Load) Pipeline** to sanitize the legacy data and migrate it to a structured SQL database.

### Key Components:
1.  **Ingestion Layer**: A dynamic reader using `pandas` capable of handling merged headers and discovering data start rows.
2.  **Sanitization Engine**:
    - **Date Normalization**: Implemented a heuristic parser to detect and standardize 4 different date formats into ISO 8601 (`YYYY-MM-DD`).
    - **Currency Cleaning**: Built regex filters to strip symbols, handle negative accounting parentheses `(500.00)`, and convert clean strings to floats.
    - **Intelligent Imputation**: Logic to differentiate between "True Missing" (Null) and "Implicit Zero" based on transaction context.
3.  **Validation Gate**: A strict logic layer that drops records missing Primary Keys (Customer IDs) and logs them to an `error_report.csv` for manual review, ensuring 0% corruption in the final database.
4.  **SQL Synthesis**: Automatic generation of a `migration.sql` script with `CREATE TABLE` schemas and batch `INSERT` statements wrapped in transactions.

### Code Highlight: Cleaning "Dirty" Dates
```python
def clean_date(val):
    # Handle legacy Excel serial dates (e.g., 44562)
    if isinstance(val, (int, float)) and 40000 < val < 60000:
        return pd.to_datetime('1899-12-30') + pd.to_timedelta(val, unit='D')
    try:
        # Flexible handling for mixed strings ("Jan 1, 2023", "2023-01-01")
        return pd.to_datetime(val)
    except:
        return None # Graceful failure for logging
```

## 4. Recommendation
For organizations relying on legacy spreadsheets:
1.  **Migrate Immediately**: Excel is not a database. Move to PostgreSQL or SQL Server for ACID compliance.
2.  **Implement Type Safety**: Enforce data types at the application level to prevent "TBD" entering a price field.
3.  **Automate Reporting**: Replace manual aggregation with SQL Views or BI tools (PowerBI/Tableau) connected directly to the new database.

## 5. Learnings
- **Edge Cases Rule Everything**: 80% of development time was spent handling the 1% of data that didn't fit the pattern (e.g., "Duplicate Customer ID" where one was a typo).
- **Don't Trust Visuals**: Data that "looks" empty in Excel often contains whitespace or hidden characters. Usage of `.strip()` and regex validation is non-negotiable.
- **Audit Trails**: Always generate a "Rejected Rows" report. Business owners need to know exactly which 50 rows out of 10,000 were dropped and why.

---
*This case study demonstrates the ability to take ambiguous, real-world messy data and deliver a production-grade engineered solution.*
