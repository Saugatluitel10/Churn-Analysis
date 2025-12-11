import pandas as pd
import os

if not os.path.exists('result.xlsx'):
    print("result.xlsx not found")
    exit(1)

df = pd.read_excel('result.xlsx')
print("Columns:", df.columns.tolist())
print("Rows:", len(df))

expected_columns = [
    'Client Name', 'Number of Records', 'First Record Date', 
    'Latest Record Date', 'Contract Period (Days)', 
    'Ratio (Period/Records)', 'Average Completion Percentage'
]

missing = [col for col in expected_columns if col not in df.columns]
if missing:
    print(f"Missing columns: {missing}")
    exit(1)

# Check Client A data
client_a = df[df['Client Name'] == 'Client A'].iloc[0]
if client_a['Number of Records'] != 2:
    print(f"Client A record count mismatch: {client_a['Number of Records']}")
    exit(1)

print("Verification Successful")
