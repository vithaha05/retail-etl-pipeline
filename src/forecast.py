import pandas as pd
from prophet import Prophet
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_forecasting(df):
    """
    Sales forecasting using Facebook Prophet.
    Predicts next 3 months of revenue based on historical data.
    """
    logger.info("Starting sales forecasting with Prophet...")
    
    # Aggregate data by month for forecasting
    # We need a proper date column for Prophet
    df['ds'] = pd.to_datetime(df[['Year', 'Month']].assign(day=1))
    monthly_sales = df.groupby('ds')['Total_Sales'].sum().reset_index()
    monthly_sales.columns = ['ds', 'y']
    
    if len(monthly_sales) < 2:
        logger.warning("Not enough data for forecasting (need at least 2 data points).")
        return None

    # Initialize and fit the model
    # Suppress cmdstanpy logging
    logging.getLogger('cmdstanpy').setLevel(logging.WARNING)
    
    model = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
    model.fit(monthly_sales)
    
    # Create future dataframe for 3 months
    # Use 'ME' (Month End) to avoid pandas deprecation warning if supported by Prophet
    try:
        future = model.make_future_dataframe(periods=3, freq='ME')
    except ValueError:
        # Fallback to 'M' if 'ME' is not recognized by this version of Prophet
        future = model.make_future_dataframe(periods=3, freq='M')
        
    forecast = model.predict(future)
    
    # Get the predictions for the next 3 months
    predictions = forecast.tail(3)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
    
    logger.info(f"Forecasted revenue for next 3 periods:\n{predictions}")
    return predictions.to_dict('records')

if __name__ == "__main__":
    # Test forecasting
    from ingest import ingest_data
    from transform import transform_data
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data')
    
    raw_data = ingest_data(data_path)
    clean_data = transform_data(raw_data)
    run_forecasting(clean_data)
