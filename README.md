# Retail Data Engineering Pipeline

## Architecture Overview
The pipeline follows a modular ETL (Extract, Transform, Load) architecture:
1. **Ingest (`src/ingest.py`)**: Batches CSV files from `data/`.
2. **Transform (`src/transform.py`)**: Cleans data, handles duplicates/missing values, and generates derived columns (`Total_Sales`, `Month`, `Year`).
3. **Load (`src/load.py`)**: Persists data to a SQLite database and exports a clean CSV for analysis.
4. **Pipeline (`src/pipeline.py`)**: Orchestrates the entire flow with logging.
5. **Forecast (`src/forecast.py`)**: Provides simple revenue forecasting.

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Generate mock data:
   ```bash
   python src/generate_data.py
   ```
3. Run the pipeline:
   ```bash
   python src/pipeline.py
   ```

## Sample SQL Queries
You can run these queries against `db/retail_analytics.db`:

### 1. Monthly Revenue
```sql
SELECT Year, Month, SUM(Total_Sales) as Monthly_Revenue
FROM sales
GROUP BY Year, Month
ORDER BY Year, Month;
```

### 2. Top Selling Products
```sql
SELECT Product_Name, SUM(Quantity) as Total_Quantity, SUM(Total_Sales) as Total_Revenue
FROM sales
GROUP BY Product_Name
ORDER BY Total_Revenue DESC
LIMIT 5;
```

### 3. Region-wise Performance
```sql
SELECT Region, SUM(Total_Sales) as Regional_Sales
FROM sales
GROUP BY Region
ORDER BY Regional_Sales DESC;
```
