import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_forecasting(df):
    """
    Simple sales forecasting using Linear Regression.
    Predicts next 3 months of revenue based on historical data.
    """
    logger.info("Starting sales forecasting...")
    
    # Aggregate data by month
    monthly_sales = df.groupby(['Year', 'Month'])['Total_Sales'].sum().reset_index()
    monthly_sales['Month_Count'] = range(len(monthly_sales))
    
    if len(monthly_sales) < 2:
        logger.warning("Not enough data for forecasting (need at least 2 months).")
        return None

    # Fit linear regression
    X = monthly_sales[['Month_Count']]
    y = monthly_sales['Total_Sales']
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict next 3 months
    next_months = np.array([[len(monthly_sales)], [len(monthly_sales) + 1], [len(monthly_sales) + 2]])
    predictions = model.predict(next_months)
    
    logger.info(f"Forecasted revenue for next 3 periods: {predictions}")
    return predictions

if __name__ == "__main__":
    # Test forecasting
    from ingest import ingest_data
    from transform import transform_data
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data')
    
    raw_data = ingest_data(data_path)
    clean_data = transform_data(raw_data)
    run_forecasting(clean_data)
