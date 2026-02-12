import pandas as pd
import glob
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def ingest_data(data_dir):
    """
    Reads all CSV files from the specified directory and returns a concatenated DataFrame.
    """
    logger.info(f"Starting data ingestion from: {data_dir}")
    
    file_pattern = os.path.join(data_dir, "*.csv")
    files = glob.glob(file_pattern)
    
    if not files:
        logger.warning(f"No CSV files found in {data_dir}")
        return pd.DataFrame()
    
    logger.info(f"Found {len(files)} files: {files}")
    
    dfs = []
    for file in files:
        try:
            df = pd.read_csv(file)
            logger.info(f"Successfully read {file} with {len(df)} rows.")
            dfs.append(df)
        except Exception as e:
            logger.error(f"Error reading {file}: {e}")
            
    if not dfs:
        return pd.DataFrame()
        
    combined_df = pd.concat(dfs, ignore_index=True)
    logger.info(f"Ingestion complete. Total rows: {len(combined_df)}")
    
    return combined_df

if __name__ == "__main__":
    # Test ingestion
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data')
    data = ingest_data(data_path)
    print(data.head())
