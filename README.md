# Legacy Data Migrator

![Legacy Data Migration: Chaos to Precision](assets/cover.png)


**Converting Unstructured Excel Chaos into SQL Precision**

This project demonstrates a robust Data Engineering / ETL workflow. It simulates a common real-world scenario where critical business data is trapped in messy, unstructured Excel files, and provides a Python-based pipeline to sanitize, validate, and migrate that data into a clean SQL schema.

## 📂 Project Structure

- `src/generate_chaos.py`: Generates a "dirty" Excel dataset with random errors (typos, bad dates, duplicates) to simulate a legacy environment.
- `src/etl_pipeline.py`: The production-logic script that ingests the dirty data, cleans it, and generates SQL.
- `data/`: Contains the generated input (`raw_legacy_data.xlsx`) and the output (`clean_schema.sql`).
- `CASE_STUDY.md`: A detailed write-up of the Problem, Solution, and Learnings.

## 🚀 How to Run

1. **Install Dependencies**:
   ```bash
   pip install pandas numpy openpyxl
   ```

2. **Generate the Chaos** (Create the mock legacy data):
   ```bash
   python src/generate_chaos.py
   ```
   *This will create `data/raw_legacy_data.xlsx`.*

3. **Run the Migration** (Clean and Export to SQL):
   ```bash
   python src/etl_pipeline.py
   ```
   *This will process the file, report dropped rows/errors, and generate `data/clean_schema.sql`.*

## 📖 Case Study
Read the full [Case Study](CASE_STUDY.md) to understand the business context and engineering decisions behind this solution.
