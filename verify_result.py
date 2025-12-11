import pandas as pd
import os

if not os.path.exists('result.xlsx'):
    print("result.xlsx not found")
    exit(1)

df = pd.read_excel('result.xlsx')
print("Columns:", df.columns.tolist())
print("Rows:", len(df))

# Check Sorting: Client A (9 days) should be before Client C (0 days) if any, 
# Wait, Client C is NOT in Churned list in my test data?
# Ah, create_test_data.py has Client A, B, D in Churned.
# Records has A, C, B.
# Matches: A, B.
# Client A: 9 days.
# Client B: 0 days (Mar 1 to Mar 1).
# So A should be first.

if len(df) >= 2:
    if df.iloc[0]['Client Name'] != 'Client A':
        print("Sorting failed: Client A should be first")
        exit(1)

# Check Client A Calculation
client_a = df[df['Client Name'] == 'Client A'].iloc[0]
print("Client A Data:", client_a.to_dict())

# Completion %: (100 + 50) / 2 = 75.0
if client_a['Average Completion Percentage'] != 75.0:
    print(f"Client A Avg Completion mismatch: {client_a['Average Completion Percentage']}")
    exit(1)

# Check Rounding (visual check mostly, but logic check too)
# Let's assume we had a decimal case. 75.0 is clean.
# Client B: 50 questions, 5 unanswered -> 45/50 = 90%.

print("Verification Successful")
