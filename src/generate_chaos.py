import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

def random_date(start, end):
    delta = end - start
    int_delta = (delta.days * 24 * 60 * 60) + delta.seconds
    random_second = random.randrange(int_delta)
    return start + timedelta(seconds=random_second)

def inject_chaos(val, chaos_type):
    if chaos_type == 'missing':
        return np.nan
    elif chaos_type == 'typo':
        return str(val) + "_x"
    elif chaos_type == 'format':
        if isinstance(val, datetime):
            formats = ['%Y-%m-%d', '%d/%m/%Y', '%b %d, %Y', 'excel_serial']
            fmt = random.choice(formats)
            if fmt == 'excel_serial':
                return (val - datetime(1899, 12, 30)).days
            return val.strftime(fmt)
    return val

# Generate clean data
num_rows = 500
ids = range(1001, 1001 + num_rows)
names = [f"Customer_{i}" for i in range(num_rows)]
amounts = [round(random.uniform(10.0, 5000.0), 2) for _ in range(num_rows)]
dates = [random_date(datetime(2020, 1, 1), datetime(2023, 12, 31)) for _ in range(num_rows)]
emails = [f"user_{i}@example.com" for i in range(num_rows)]

df = pd.DataFrame({
    'customer_id': ids,
    'full_name': names,
    'transaction_amount': amounts,
    'transaction_date': dates,
    'email': emails
})

# Inject Chaos
print("Injecting chaos...")

# 1. Messy Dates
df['transaction_date'] = df['transaction_date'].apply(lambda x: inject_chaos(x, 'format') if random.random() < 0.3 else x)

# 2. Text in Numeric Columns
df.loc[random.sample(range(num_rows), 20), 'transaction_amount'] = 'TBD'
df.loc[random.sample(range(num_rows), 20), 'transaction_amount'] = '$1,200.00' # Currency symbol

# 3. Missing IDs and Duplicates
df.loc[random.sample(range(num_rows), 10), 'customer_id'] = np.nan
df = pd.concat([df, df.iloc[random.sample(range(num_rows), 50)]]) # Add duplicates

# 4. Inconsistent Text
df['full_name'] = df['full_name'].apply(lambda x: x.upper() if random.random() < 0.1 else x.lower() if random.random() < 0.1 else x)
df['email'] = df['email'].apply(lambda x: x.replace('@', ' at ') if random.random() < 0.05 else x)

# 5. Metadata Header (Simulation of bad excel habits)
# We will write this simulation using openpyxl or just let pandas write to a specific startrow if we wanted to be fancy,
# but for now, standard messy DataFrame is good enough.

output_path = 'data/raw_legacy_data.xlsx'
df.to_excel(output_path, index=False)
print(f"Chaos generated at {output_path}")
print(df.head())
