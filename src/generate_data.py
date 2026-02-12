import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_mock_data(output_dir, num_files=5, rows_per_file=1000):
    """
    Generates mock retail sales data in CSV format.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    products = ['Laptop', 'Smartphone', 'Headphones', 'Tablet', 'Monitor', 'Keyboard', 'Mouse', 'Printer']
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    start_date = datetime(2023, 1, 1)

    for i in range(num_files):
        # Spread dates over 12 months to provide enough data for forecasting
        days_offset = (i * 30 * 12) // num_files 
        current_start_date = start_date + timedelta(days=days_offset)
        
        data = {
            'Transaction_ID': range(1000 + i*rows_per_file, 1000 + (i+1)*rows_per_file),
            'Date': [(current_start_date + timedelta(days=np.random.randint(0, 30), hours=np.random.randint(0, 24))).strftime('%Y-%m-%d %H:%M:%S') for _ in range(rows_per_file)],
            'Product_Name': np.random.choice(products, rows_per_file),
            'Quantity': np.random.randint(1, 10, rows_per_file),
            'Price': np.random.uniform(20.0, 1500.0, rows_per_file).round(2),
            'Region': np.random.choice(regions, rows_per_file),
            'Customer_ID': np.random.randint(5000, 6000, rows_per_file)
        }

        
        df = pd.DataFrame(data)
        
        # Introduce some noise: missing values and duplicates
        if i == 0:
            df.loc[0:5, 'Quantity'] = np.nan  # Missing values
            df = pd.concat([df, df.iloc[0:3]], ignore_index=True)  # Duplicates
            
        file_path = os.path.join(output_dir, f'sales_data_day_{i+1}.csv')
        df.to_csv(file_path, index=False)
        print(f"Generated {file_path}")

if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    generate_mock_data(data_dir)
