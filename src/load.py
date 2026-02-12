import pandas as pd
from sqlalchemy import create_engine
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_data(df, db_path):
    """
    Loads transformed data into a SQLite database.
    """
    if df.empty:
        logger.warning("Empty DataFrame received for loading.")
        return

    logger.info(f"Loading {len(df)} rows into database: {db_path}")
    
    try:
        # Create directory for DB if it doesn't exist
        db_dir = os.path.dirname(db_path)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
            
        engine = create_engine(f'sqlite:///{db_path}')
        
        # Load data into 'sales' table (replace if exists for this simplified project)
        df.to_sql('sales', con=engine, if_exists='replace', index=False)
        
        logger.info("Data successfully loaded into 'sales' table.")
        
        # Also export a clean CSV for dashboarding as requested
        dashboard_dir = os.path.join(os.path.dirname(db_dir), 'dashboards')
        if not os.path.exists(dashboard_dir):
            os.makedirs(dashboard_dir)
            
        export_path = os.path.join(dashboard_dir, 'clean_retail_data.csv')
        df.to_csv(export_path, index=False)
        logger.info(f"Exported analytics table to {export_path}")
        
    except Exception as e:
        logger.error(f"Error during data loading: {e}")
        raise

if __name__ == "__main__":
    # Test loading
    from ingest import ingest_data
    from transform import transform_data
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data')
    db_file = os.path.join(base_dir, 'db', 'retail_analytics.db')
    
    raw_data = ingest_data(data_path)
    clean_data = transform_data(raw_data)
    load_data(clean_data, db_file)
