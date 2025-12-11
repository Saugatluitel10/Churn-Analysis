from flask import Flask, render_template, request, send_file
import pandas as pd
import io
import os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return "No file uploaded", 400
    
    file = request.files['file']
    if file.filename == '':
        return "No file selected", 400

    try:
        # Read the Excel file
        xls = pd.ExcelFile(file)
        
        # Check if required sheets exist
        if 'Churned' not in xls.sheet_names or 'Records' not in xls.sheet_names:
            return "Missing 'Churned' or 'Records' sheet", 400

        churned_df = pd.read_excel(xls, 'Churned')
        records_df = pd.read_excel(xls, 'Records')

        # Normalize column names for safer access (strip whitespace)
        churned_df.columns = churned_df.columns.str.strip()
        records_df.columns = records_df.columns.str.strip()

        # Identify Client Name columns
        # Churned: Column C -> "name" (assuming it's the 3rd column if names don't match, but user said "name")
        # Records: Column A -> "Client"
        
        # Let's try to find the columns by name first, if not fall back to index if possible or error
        churned_client_col = 'name'
        records_client_col = 'Client'
        
        if churned_client_col not in churned_df.columns:
             # Fallback: check if it's the 3rd column (index 2)
             if len(churned_df.columns) >= 3:
                 churned_client_col = churned_df.columns[2]
             else:
                 return f"Column '{churned_client_col}' not found in 'Churned' sheet", 400

        if records_client_col not in records_df.columns:
            # Fallback: check if it's the 1st column (index 0)
            if len(records_df.columns) >= 1:
                records_client_col = records_df.columns[0]
            else:
                return f"Column '{records_client_col}' not found in 'Records' sheet", 400

        # Filter Records to only include clients in Churned
        churned_clients = churned_df[churned_client_col].dropna().unique()
        matched_records = records_df[records_df[records_client_col].isin(churned_clients)]

        if matched_records.empty:
            return "No matching clients found", 200

        # Prepare Analysis Data
        analysis_results = []

        # Group by Client
        grouped = matched_records.groupby(records_client_col)

        for client, group in grouped:
            # Number of Records
            num_records = len(group)

            # Dates
            # Try to find the date column with flexible matching
            date_col_name = 'Sent to SecurityPal on (UTC Format)'
            actual_date_col = None
            
            # 1. Exact match
            if date_col_name in group.columns:
                actual_date_col = date_col_name
            else:
                # 2. Case-insensitive and whitespace normalized match
                # Normalize target: lowercase, single spaces
                target_norm = " ".join(date_col_name.lower().split())
                
                for col in group.columns:
                    # Normalize current column
                    col_norm = " ".join(str(col).lower().split())
                    if target_norm in col_norm or "sent to securitypal" in col_norm:
                        actual_date_col = col
                        break
            
            if not actual_date_col:
                return f"Column '{date_col_name}' not found in 'Records' sheet. Available columns: {list(group.columns)}", 400
            
            # Convert to datetime, handling errors
            dates = pd.to_datetime(group[actual_date_col], errors='coerce').dropna()
            
            if dates.empty:
                first_date = None
                latest_date = None
                contract_period = 0
            else:
                first_date = dates.min()
                latest_date = dates.max()
                contract_period = (latest_date - first_date).days

            # Ratio: Contract Period / Number of Questionnaires (Records)
            ratio = contract_period / num_records if num_records > 0 else 0

            # Average Completion Percentage
            # Look for "Completion Percentage" or similar
            comp_col = None
            possible_names = ['Completion Percentage', 'Completion %', 'Progress', 'Percentage']
            for name in possible_names:
                if name in group.columns:
                    comp_col = name
                    break
            
            if comp_col:
                # Clean percentage strings if necessary (e.g., "50%")
                vals = group[comp_col].astype(str).str.rstrip('%')
                vals = pd.to_numeric(vals, errors='coerce')
                avg_completion = vals.mean()
            else:
                avg_completion = 0 # Or None

            analysis_results.append({
                'Client Name': client,
                'Number of Records': num_records,
                'First Record Date': first_date,
                'Latest Record Date': latest_date,
                'Contract Period (Days)': contract_period,
                'Ratio (Period/Records)': ratio,
                'Average Completion Percentage': avg_completion
            })

        # Create DataFrame
        analysis_df = pd.DataFrame(analysis_results)

        # Write to Excel
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            analysis_df.to_excel(writer, sheet_name='Analysis', index=False)
        
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='Analysis.xlsx'
        )

    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
