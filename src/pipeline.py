import logging
import os
from ingest import ingest_data
from transform import transform_data
from load import load_data

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("RetailPipeline")

def run_pipeline():
    """
    Main orchestrator for the Retail Data Pipeline.
    """
    logger.info("Starting Retail Data Pipeline...")
    
    try:
        # Define paths
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_path = os.path.join(base_dir, 'data')
        db_path = os.path.join(base_dir, 'db', 'retail_analytics.db')
        
        # 1. Ingest
        raw_df = ingest_data(data_path)
        if raw_df.empty:
            logger.error("Data ingestion failed or returned no data. Exiting.")
            return

        # 2. Transform
        clean_df = transform_data(raw_df)
        if clean_df.empty:
            logger.error("Data transformation failed. Exiting.")
            return

        # 3. Load
        load_data(clean_df, db_path)
        
        logger.info("Retail Data Pipeline completed successfully!")
        
    except Exception as e:
        logger.critical(f"Pipeline crashed due to an unhandled exception: {e}", exc_info=True)

if __name__ == "__main__":
    run_pipeline()
