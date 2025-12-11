import pandas as pd

# Create Churned DataFrame
churned_data = {
    'A': [1, 2, 3],
    'B': ['x', 'y', 'z'],
    'name': ['Client A', 'Client B', 'Client D'] # Client D has no records
}
churned_df = pd.DataFrame(churned_data)

# Create Records DataFrame
# Need enough columns to reach K (10) and L (11)
# A=0, B=1, C=2, D=3, E=4, F=5, G=6, H=7, I=8, J=9, K=10, L=11
records_data = {
    'Client': ['Client A', 'Client A', 'Client C', 'Client B'], # Col A
    'B': ['x']*4,
    'Sent to SecurityPal on (UTC Format)': ['2023-01-01', '2023-01-10', '2023-02-01', '2023-03-01'], # Col C
    'D': ['x']*4, 'E': ['x']*4, 'F': ['x']*4, 'G': ['x']*4, 'H': ['x']*4, 'I': ['x']*4, 'J': ['x']*4,
    'Number of Questions': [10, 20, 100, 50], # Col K (10)
    'Unanswered Questions': [0, 10, 20, 5]    # Col L (11)
}
# Client A: 
# Rec 1: (10-0)/10 = 100%
# Rec 2: (20-10)/20 = 50%
# Avg: 75%
# Dates: Jan 1 to Jan 10 -> 9 days

# Client C:
# Rec 1: (100-20)/100 = 80%
# Dates: Feb 1 to Feb 1 -> 0 days

records_df = pd.DataFrame(records_data)

# Write to Excel
with pd.ExcelWriter('test_data.xlsx') as writer:
    churned_df.to_excel(writer, sheet_name='Churned', index=False)
    records_df.to_excel(writer, sheet_name='Records', index=False)

print("test_data.xlsx created")
