import pandas as pd
import numpy as np
import os
import re

# Configuration
INPUT_FILE = 'data/raw_legacy_data.xlsx'
OUTPUT_SQL = 'data/clean_schema.sql'

def clean_currency(val):
    if pd.isna(val) or val == 'TBD':
        return None
    if isinstance(val, (int, float)):
        return float(val)
    # Remove '$', ','
    val_str = str(val).replace('$', '').replace(',', '')
    try:
        return float(val_str)
    except ValueError:
        return None

def clean_date(val):
    if pd.isna(val):
        return None
    
    # Handle Excel serial dates (approximate check for small ints that look like serials)
    if isinstance(val, (int, float)) and 40000 < val < 60000:
        return pd.to_datetime('1899-12-30') + pd.to_timedelta(val, unit='D')
        
    try:
        # Flexible parsing
        return pd.to_datetime(val)
    except:
        return None

def main():
    print(f"Loading {INPUT_FILE}...")
    try:
        df = pd.read_excel(INPUT_FILE)
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found. Run generate_chaos.py first.")
        return

    print("Initial Row Count:", len(df))
    
    # --- 1. Sanitization ---
    print("Sanitizing data...")
    
    # Standardize Column Names
    df.columns = [c.lower().strip().replace(' ', '_') for c in df.columns]
    
    # Clean Amounts
    df['transaction_amount'] = df['transaction_amount'].apply(clean_currency)
    
    # Clean Dates
    df['transaction_date'] = df['transaction_date'].apply(clean_date)
    
    # Clean Strings
    if 'email' in df.columns:
        df['email'] = df['email'].astype(str).str.replace(' at ', '@').str.lower().str.strip()
    
    if 'full_name' in df.columns:
        df['full_name'] = df['full_name'].astype(str).str.title().str.strip()

    # --- 2. Validation / Dropping Bad Data ---
    
    # Drop rows where critical ID is missing
    initial_count = len(df)
    df = df.dropna(subset=['customer_id'])
    print(f"Dropped {initial_count - len(df)} rows with missing IDs.")
    
    # Deduplicate (keep first occurrence)
    initial_count = len(df)
    df = df.drop_duplicates(subset=['customer_id'])
    print(f"Dropped {initial_count - len(df)} duplicate rows.")
    
    # Convert ID to int
    df['customer_id'] = df['customer_id'].astype(int)

    # --- 3. SQL Generation ---
    print(f"Generating SQL for {len(df)} records...")
    
    with open(OUTPUT_SQL, 'w') as f:
        # Schema definition
        f.write("-- Schema for Legacy Data Migration\n")
        f.write("CREATE TABLE IF NOT EXISTS customer_transactions (\n")
        f.write("    customer_id INT PRIMARY KEY,\n")
        f.write("    full_name VARCHAR(255),\n")
        f.write("    email VARCHAR(255),\n")
        f.write("    transaction_amount DECIMAL(10, 2),\n")
        f.write("    transaction_date DATE\n")
        f.write(");\n\n")
        
        # Data Insertion
        f.write("BEGIN TRANSACTION;\n")
        
        for _, row in df.iterrows():
            # SQL Injection protection would happen here in a real app (using params).
            # For this script we simulate text generation.
            
            t_date = f"'{row['transaction_date'].date()}'" if pd.notnull(row['transaction_date']) else "NULL"
            t_amt = row['transaction_amount'] if pd.notnull(row['transaction_amount']) else "NULL"
            
            # Simple escaping for single quotes
            name = row['full_name'].replace("'", "''")
            email = row['email'].replace("'", "''")
            
            sql = f"INSERT INTO customer_transactions (customer_id, full_name, email, transaction_amount, transaction_date) VALUES ({row['customer_id']}, '{name}', '{email}', {t_amt}, {t_date});\n"
            f.write(sql)
            
        f.write("COMMIT;\n")
        
    print(f"Migration complete. SQL saved to {OUTPUT_SQL}")

if __name__ == "__main__":
    main()
