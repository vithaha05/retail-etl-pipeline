import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def transform_data(df):
    """
    Cleans and transforms retail sales data.
    """
    if df.empty:
        logger.warning("Empty DataFrame received for transformation.")
        return df

    logger.info(f"Starting data transformation. Initial rows: {len(df)}")

    # 1. Remove duplicates
    initial_count = len(df)
    df = df.drop_duplicates()
    logger.info(f"Removed {initial_count - len(df)} duplicate rows.")

    # 2. Clean missing values
    # Fill missing Quantity with 0 or drop? Let's drop rows where Price or Product_Name is missing, fill Quantity with median
    df = df.dropna(subset=['Product_Name', 'Price'])
    df['Quantity'] = df['Quantity'].fillna(0) # Assuming 0 for missing quantity
    logger.info(f"Cleaned missing values. Current rows: {len(df)}")

    # 3. Standardize date formats
    df['Date'] = pd.to_datetime(df['Date'])
    
    # 4. Create derived columns
    df['Total_Sales'] = df['Quantity'] * df['Price']
    df['Month'] = df['Date'].dt.month
    df['Year'] = df['Date'].dt.year
    df['Quarter'] = df['Date'].dt.quarter
    
    logger.info("Created derived columns: Total_Sales, Month, Year, Quarter.")
    
    # 5. Data Validation
    # Remove records with non-positive price or quantity
    invalid_records = df[(df['Price'] <= 0) | (df['Quantity'] < 0)]
    if not invalid_records.empty:
        logger.warning(f"Dropping {len(invalid_records)} records with invalid Price or Quantity.")
        df = df[(df['Price'] > 0) & (df['Quantity'] >= 0)]

    if (df['Total_Sales'] < 0).any():
        logger.error("Critical Error: Found negative values in Total_Sales after cleaning!")
        
    return df


if __name__ == "__main__":
    # Test transformation (requires data from ingest)
    from ingest import ingest_data
    import os
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data')
    raw_data = ingest_data(data_path)
    clean_data = transform_data(raw_data)
    print(clean_data.head())
    print(clean_data.info())
