import pandas as pd

# Create Churned DataFrame
churned_data = {
    'A': [1, 2, 3],
    'B': ['x', 'y', 'z'],
    'name': ['Client A', 'Client B', 'Client D'] # Client D has no records
}
churned_df = pd.DataFrame(churned_data)

# Create Records DataFrame
records_data = {
    'Client': ['Client A', 'Client A', 'Client C', 'Client B'],
    'B': ['ignore', 'ignore', 'ignore', 'ignore'],
    'Sent to SecurityPal on (UTC Format)': ['2023-01-01', '2023-01-10', '2023-02-01', '2023-03-01'],
    'Completion Percentage': ['100%', '50%', '80%', '90%']
}
records_df = pd.DataFrame(records_data)

# Write to Excel
with pd.ExcelWriter('test_data.xlsx') as writer:
    churned_df.to_excel(writer, sheet_name='Churned', index=False)
    records_df.to_excel(writer, sheet_name='Records', index=False)

print("test_data.xlsx created")
