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
            # Calculated using "Number of Questions" (Column K) and "Unanswered Questions" (Column L)
            # We need to find these columns flexibly as well
            
            def find_col(df, name, index_fallback=None):
                # 1. Exact match
                if name in df.columns:
                    return name
                # 2. Fuzzy match
                target_norm = " ".join(name.lower().split())
                for col in df.columns:
                    col_norm = " ".join(str(col).lower().split())
                    if target_norm in col_norm:
                        return col
                # 3. Index fallback
                if index_fallback is not None and len(df.columns) > index_fallback:
                    return df.columns[index_fallback]
                return None

            # Assuming K is index 10 and L is index 11 (0-indexed)
            num_q_col = find_col(group, 'Number of Questions', 10)
            unanswered_col = find_col(group, 'Unanswered Questions', 11)

            avg_completion = 0
            if num_q_col and unanswered_col:
                # Calculate percentage for each record: (Total - Unanswered) / Total * 100
                total_q = pd.to_numeric(group[num_q_col], errors='coerce').fillna(0)
                unanswered_q = pd.to_numeric(group[unanswered_col], errors='coerce').fillna(0)
                
                # Avoid division by zero
                percentages = []
                for t, u in zip(total_q, unanswered_q):
                    if t > 0:
                        percentages.append(((t - u) / t) * 100)
                    else:
                        percentages.append(0)
                
                if percentages:
                    avg_completion = sum(percentages) / len(percentages)

            analysis_results.append({
                'Client Name': client,
                'Number of Records': num_records,
                'First Record Date': first_date,
                'Latest Record Date': latest_date,
                'Contract Period (Days)': contract_period,
                'Ratio (Period/Records)': round(ratio, 2),
                'Average Completion Percentage': round(avg_completion, 2)
            })

        # Create DataFrame
        analysis_df = pd.DataFrame(analysis_results)
        
        # Sort by Contract Period (Days) in descending order
        analysis_df = analysis_df.sort_values(by='Contract Period (Days)', ascending=False)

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
