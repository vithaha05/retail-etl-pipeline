# Retail ETL Pipeline - Interview Answers

## 🟢 1. Basic Understanding Questions

### What is ETL?
**Answer:** ETL stands for Extract, Transform, Load. It's a data integration process where:
- **Extract**: Data is pulled from source systems (in my case, CSV files)
- **Transform**: Data is cleaned, validated, and enriched (removed duplicates, handled missing values, created derived columns)
- **Load**: Processed data is loaded into a target database (SQLite) for analytics

### What problem does your ETL pipeline solve?
**Answer:** My pipeline solves the problem of processing raw retail sales data scattered across multiple CSV files. It:
- Consolidates data from multiple batch files
- Cleans inconsistent, incomplete, and duplicate data
- Standardizes formats and creates business metrics (Total_Sales, Month, Year, Quarter)
- Stores clean data in a queryable database for analytics
- Enables sales forecasting for business planning

### Why did you build this pipeline?
**Answer:** I built this to demonstrate end-to-end data engineering skills. The pipeline automates manual data cleaning tasks, ensures data quality, and provides a foundation for business intelligence and forecasting. It's a production-ready solution that can scale with business needs.

### What type of data were you processing?
**Answer:** Retail sales transaction data with fields:
- Transaction_ID, Date, Product_Name, Quantity, Price, Region, Customer_ID
- The data includes sales transactions across multiple products, regions, and time periods

### What was the source of your data?
**Answer:** CSV files stored in a `data/` directory. The pipeline reads all `*.csv` files using Python's `glob` module. I also created a `generate_data.py` script that generates mock retail data for testing purposes.

### Why did you choose ETL instead of manual processing?
**Answer:** Manual processing is error-prone, time-consuming, and not scalable. ETL provides:
- **Automation**: Processes multiple files automatically
- **Consistency**: Same transformations applied every time
- **Scalability**: Can handle increasing data volumes
- **Reproducibility**: Logs every step for audit trails
- **Data Quality**: Systematic validation and cleaning

### Difference between ETL and ELT?
**Answer:** 
- **ETL (my approach)**: Extract → Transform → Load. Data is transformed before loading into the database. Good for structured transformations and when target DB has limited compute.
- **ELT**: Extract → Load → Transform. Data is loaded first, then transformed in the database. Better for large datasets and when using powerful databases like Snowflake/BigQuery.

### What are real-world use cases of ETL?
**Answer:** 
- Data warehousing (consolidating data from multiple sources)
- Business intelligence dashboards
- Data migration between systems
- Regulatory compliance and reporting
- Real-time analytics preparation

### What is data pipeline vs ETL pipeline?
**Answer:** 
- **ETL Pipeline**: Specific type that follows Extract-Transform-Load pattern (what I built)
- **Data Pipeline**: Broader term - any automated process that moves/processes data. Can be ETL, ELT, streaming, batch, etc.

---

## 🟡 2. Architecture Questions

### Explain your pipeline architecture.
**Answer:** My pipeline follows a modular, linear ETL architecture:

```
CSV Files (data/) 
    ↓
[Ingest Module] → Reads all CSV files, concatenates into single DataFrame
    ↓
[Transform Module] → Cleans data, removes duplicates, handles nulls, creates derived columns
    ↓
[Load Module] → Stores in SQLite DB + exports clean CSV
    ↓
[Forecast Module] → Optional: Generates sales predictions using Facebook Prophet
```

**Key Components:**
- `pipeline.py`: Main orchestrator with error handling
- `ingest.py`: Data extraction
- `transform.py`: Data cleaning and enrichment
- `load.py`: Data persistence
- `forecast.py`: Analytics/ML layer

### What are the stages in your pipeline?
**Answer:** Three main stages:
1. **Extract (Ingest)**: Reads CSV files from `data/` directory using `glob` and `pandas.read_csv()`
2. **Transform**: Cleans duplicates, missing values, validates data, creates `Total_Sales`, `Month`, `Year`, `Quarter`
3. **Load**: Writes to SQLite database (`retail_analytics.db`) and exports CSV for dashboards

### How does data flow from source to destination?
**Answer:** 
1. CSV files in `data/` directory
2. `ingest_data()` reads all files → returns combined DataFrame
3. `transform_data()` receives raw DataFrame → returns cleaned DataFrame
4. `load_data()` receives clean DataFrame → writes to SQLite `sales` table
5. Also exports `clean_retail_data.csv` to `dashboards/` folder

### Is your pipeline batch-based or real-time?
**Answer:** **Batch-based**. The pipeline processes files in batches - it reads all CSV files at once, processes them together, and loads them. It's designed to run on a schedule (e.g., daily/hourly) rather than processing individual transactions in real-time.

### Did you use any message broker (Kafka/RabbitMQ)?
**Answer:** **No**. For this project, I used a simple batch processing approach. In production, I would add Kafka/RabbitMQ for:
- Decoupling producers and consumers
- Handling high-volume streaming data
- Ensuring fault tolerance and replay capability

### How do you handle failures?
**Answer:** 
- **Try-except blocks** in each module catch exceptions
- **Logging** records all errors with stack traces (`logger.error()`, `logger.critical()`)
- **Validation checks**: Empty DataFrames are detected and pipeline exits gracefully
- **File-level error handling**: If one CSV fails to read, others continue processing
- **Database errors**: Exceptions are logged and re-raised to stop pipeline

### How do you monitor the pipeline?
**Answer:** 
- **Logging**: Python's `logging` module writes to both:
  - `pipeline.log` file (persistent)
  - Console output (real-time)
- **Log levels**: INFO for normal operations, WARNING for issues, ERROR/CRITICAL for failures
- **Log messages**: Track row counts, file processing, transformation steps, errors

### How do you schedule the pipeline?
**Answer:** Currently **manual execution** via `python src/pipeline.py`. For production, I would use:
- **Cron jobs** (Linux/Mac) or **Task Scheduler** (Windows) for simple scheduling
- **Apache Airflow** for complex workflows with dependencies
- **Kubernetes CronJobs** for containerized deployments

### What tools did you use and why?
**Answer:**
- **Pandas**: Data manipulation, CSV reading, transformations (industry standard)
- **SQLAlchemy**: Database abstraction layer, works with multiple DBs
- **SQLite**: Lightweight, file-based database (good for prototyping, easy to deploy)
- **Prophet**: Advanced time-series forecasting library by Facebook (handles seasonality and holidays better than simple linear models)
- **Python logging**: Built-in, no dependencies, sufficient for this scale

---

## 🔵 3. Extract Stage Questions

### How did you extract the data?
**Answer:** Using Python's `glob` module to find all CSV files, then `pandas.read_csv()` to read each file. Files are read sequentially, stored in a list, and concatenated using `pd.concat()`.

```python
files = glob.glob(os.path.join(data_dir, "*.csv"))
for file in files:
    df = pd.read_csv(file)
    dfs.append(df)
combined_df = pd.concat(dfs, ignore_index=True)
```

### What format was the input data? (CSV/JSON/API/DB?)
**Answer:** **CSV format**. Files named like `sales_data_day_1.csv`, `sales_data_day_2.csv`, etc. Each CSV contains columns: Transaction_ID, Date, Product_Name, Quantity, Price, Region, Customer_ID.

### Did you handle large files?
**Answer:** **Not explicitly**. Current implementation loads entire files into memory. For large files (10GB+), I would implement:
- **Chunk processing**: `pd.read_csv(chunksize=10000)` to process in batches
- **Streaming**: Process one file at a time instead of loading all
- **Memory management**: Clear DataFrames after processing

### Did you use chunk processing?
**Answer:** **No, not currently**. The pipeline reads entire files into memory. This works for small-medium datasets but would need chunking for production-scale data.

### How did you deal with missing values?
**Answer:** 
- **Critical fields** (Product_Name, Price): Dropped rows with `dropna(subset=['Product_Name', 'Price'])`
- **Quantity**: Filled missing values with 0 using `fillna(0)`
- **Logging**: Records how many rows were affected

### How do you validate incoming data?
**Answer:** 
- **File existence check**: Verifies CSV files exist before processing
- **Empty DataFrame check**: Returns empty DataFrame if no files found
- **Try-except**: Catches file read errors and logs them
- **Row count logging**: Tracks how many rows each file contains

---

## 🟣 4. Transform Stage Questions

### What transformations did you apply?
**Answer:**
1. **Deduplication**: Removed duplicate rows using `drop_duplicates()`
2. **Missing value handling**: Dropped rows with missing Product_Name/Price, filled Quantity with 0
3. **Date standardization**: Converted Date to datetime using `pd.to_datetime()`
4. **Derived columns**: Created `Total_Sales = Quantity * Price`, `Month`, `Year`, `Quarter`
5. **Data validation**: Removed records with Price ≤ 0 or Quantity < 0
6. **Negative sales check**: Validated that Total_Sales is never negative

### Did you clean null values?
**Answer:** **Yes**. 
- Dropped rows where Product_Name or Price is null (critical fields)
- Filled Quantity nulls with 0 (assumes no sale if quantity missing)
- Logged the number of rows affected

### Did you remove duplicates?
**Answer:** **Yes**. Used `df.drop_duplicates()` which removes exact duplicate rows. Logged the count of duplicates removed.

### Did you normalize data?
**Answer:** **Partially**. 
- **Date normalization**: Standardized date formats to datetime
- **No schema normalization**: Didn't normalize database schema (no separate tables for products/regions)
- Could add: Product_ID lookup table, Region_ID lookup table for better normalization

### Did you perform feature engineering?
**Answer:** **Yes**. Created derived features:
- `Total_Sales`: Calculated revenue (Quantity × Price)
- `Month`, `Year`, `Quarter`: Temporal features extracted from Date
- These enable time-series analysis and forecasting

### Did you use Pandas?
**Answer:** **Yes, extensively**. Used Pandas for:
- Reading CSV files (`pd.read_csv()`)
- Data manipulation (`drop_duplicates()`, `dropna()`, `fillna()`)
- Date operations (`dt.month`, `dt.year`, `dt.quarter`)
- Grouping and aggregation (`groupby()`)
- DataFrame operations throughout

### How did you handle date-time fields?
**Answer:** 
- Converted string dates to datetime: `df['Date'] = pd.to_datetime(df['Date'])`
- Extracted temporal features: `df['Month'] = df['Date'].dt.month`
- Used for time-series aggregation in forecasting module

### Did you implement windowed aggregations?
**Answer:** **Not in transform stage**. However, in `forecast.py`, I aggregate by month: `df.groupby(['Year', 'Month'])['Total_Sales'].sum()`. This creates monthly aggregates for forecasting.

### How did you handle incorrect data types?
**Answer:** 
- **Date**: Explicitly converted to datetime
- **Numeric validation**: Removed rows with invalid Price (≤0) or Quantity (<0)
- **Type inference**: Pandas automatically infers types, but I validate business rules

### Did you log transformation errors?
**Answer:** **Yes**. Logged:
- Initial row count
- Duplicate removal count
- Missing value handling
- Invalid record removal
- Critical errors (negative Total_Sales)

---

## 🔴 5. Load Stage Questions

### Where did you load the data?
**Answer:** 
- **Primary**: SQLite database at `db/retail_analytics.db` in a table called `sales`
- **Secondary**: Clean CSV exported to `dashboards/clean_retail_data.csv` for easy dashboard integration

### Why did you choose SQLite / PostgreSQL?
**Answer:** **SQLite** because:
- **Simplicity**: No server setup required, file-based
- **Portability**: Single file, easy to deploy
- **Sufficient for scale**: Handles millions of rows for this use case
- **Zero configuration**: Works out of the box

**For production, I would choose PostgreSQL** for:
- Better concurrency
- Advanced features (indexing, partitioning)
- Better performance at scale
- ACID compliance for critical data

### Did you use SQLAlchemy?
**Answer:** **Yes**. Used SQLAlchemy's `create_engine()` to create database connection and `df.to_sql()` to write DataFrame to database. This provides:
- Database abstraction (can switch DBs easily)
- Type handling
- Transaction management

### Did you design the schema?
**Answer:** **Implicitly**. The schema matches the DataFrame columns:
- Transaction_ID, Date, Product_Name, Quantity, Price, Region, Customer_ID
- Plus derived columns: Total_Sales, Month, Year, Quarter

**For production, I would design explicit schema** with:
- Primary key on Transaction_ID
- Indexes on Date, Product_Name, Region
- Foreign keys if normalized (Product_ID, Region_ID)
- Constraints (NOT NULL, CHECK constraints)

### Did you handle primary keys?
**Answer:** **No explicit primary key**. SQLite creates a hidden `rowid`, but I didn't set Transaction_ID as primary key. Should add: `PRIMARY KEY (Transaction_ID)` for data integrity.

### How did you avoid duplicate inserts?
**Answer:** **Using `if_exists='replace'`**. This replaces the entire table on each run. For production, I would:
- Use `if_exists='append'` with duplicate checking
- Implement upsert logic (INSERT ... ON CONFLICT UPDATE)
- Add unique constraint on Transaction_ID
- Use incremental loading with timestamp filtering

### Did you use batch inserts?
**Answer:** **Yes, implicitly**. `df.to_sql()` writes the entire DataFrame in one operation, which is efficient. For very large datasets, I would use `chunksize` parameter: `df.to_sql(..., chunksize=10000)`.

### What indexing did you use?
**Answer:** **None explicitly**. SQLite creates indexes automatically for primary keys, but I didn't add custom indexes. Should add:
- Index on `Date` for time-series queries
- Index on `Product_Name` for product analysis
- Index on `Region` for regional queries
- Composite index on `(Year, Month)` for monthly aggregations

---

## 🟤 6. Performance Questions

### What happens if file size becomes 10GB?
**Answer:** **Current implementation would fail** due to memory constraints. Solutions:
- **Chunk processing**: Read files in chunks (`chunksize=10000`)
- **Streaming**: Process one file at a time, don't load all into memory
- **Database staging**: Load chunks directly to DB instead of concatenating
- **Parallel processing**: Use multiprocessing to process multiple files simultaneously

### How does your pipeline scale?
**Answer:** **Currently limited by memory**. To scale:
- **Horizontal scaling**: Process files in parallel across multiple workers
- **Chunking**: Process data in batches
- **Distributed processing**: Use Spark/Dask for large datasets
- **Database optimization**: Use PostgreSQL with partitioning
- **Cloud storage**: Use S3/GCS instead of local files

### What is memory usage?
**Answer:** **High** - loads entire dataset into memory. For 10GB CSV:
- Pandas DataFrame: ~10-20GB RAM (with overhead)
- Would need 32GB+ RAM machine
- Should optimize to <2GB RAM using chunking

### Why did you use chunk size?
**Answer:** **I didn't in current implementation**, but should use it for:
- **Memory efficiency**: Process 10K rows at a time instead of millions
- **Fault tolerance**: If one chunk fails, others continue
- **Progress tracking**: Can show progress for large files

### How would you optimize it?
**Answer:**
1. **Chunk processing**: `pd.read_csv(chunksize=10000)`
2. **Parallel file reading**: Use `multiprocessing` to read files concurrently
3. **Database batching**: Insert in chunks instead of one large insert
4. **Indexing**: Add indexes on frequently queried columns
5. **Data types**: Use appropriate dtypes (category for strings, int32 instead of int64)
6. **Remove unnecessary columns**: Drop columns not needed early
7. **Use Parquet**: Convert to Parquet format for faster I/O

### What is bottleneck in your system?
**Answer:** 
1. **Memory**: Loading entire dataset into RAM
2. **I/O**: Reading multiple CSV files sequentially
3. **Single-threaded**: No parallel processing
4. **Database writes**: Single large insert operation

### Can this run in parallel?
**Answer:** **Not currently**, but can be parallelized:
- **File-level**: Process multiple CSV files in parallel using `multiprocessing`
- **Chunk-level**: Process chunks in parallel
- **Transform operations**: Some Pandas operations can be parallelized with `swifter` or `modin`

### How would you make it production-ready?
**Answer:**
1. **Error handling**: Add retry logic, dead letter queues
2. **Monitoring**: Add metrics (processing time, row counts, error rates)
3. **Scheduling**: Integrate with Airflow/Luigi
4. **Configuration**: Externalize configs (YAML/JSON)
5. **Testing**: Unit tests, integration tests
6. **Documentation**: API docs, runbooks
7. **Containerization**: Dockerize for consistent deployment
8. **CI/CD**: Automated testing and deployment
9. **Data validation**: Schema validation, data quality checks
10. **Incremental loading**: Only process new/changed data

---

## ⚫ 7. Error Handling & Edge Cases

### What if extraction fails?
**Answer:** 
- **Try-except** around `pd.read_csv()` catches file read errors
- **Logs error** but continues processing other files
- **Returns empty DataFrame** if all files fail
- **Pipeline checks** for empty DataFrame and exits gracefully

### What if transformation crashes midway?
**Answer:** 
- **Current**: Entire transformation fails, no partial data saved
- **Should add**: 
  - Checkpointing: Save progress after each transformation step
  - Transaction rollback: Don't commit partial data
  - Resume capability: Track which files/rows processed

### What if DB connection drops?
**Answer:** 
- **Current**: Exception is caught, logged, and re-raised (pipeline stops)
- **Should add**:
  - Retry logic with exponential backoff
  - Connection pooling
  - Health checks before writing

### How do you ensure data consistency?
**Answer:** 
- **Validation checks**: Remove invalid records (negative prices, etc.)
- **Atomic operations**: `if_exists='replace'` ensures all-or-nothing load
- **Logging**: Track all transformations for audit
- **Should add**: Database transactions, checksums, data quality metrics

### How do you prevent partial loads?
**Answer:** 
- **Replace strategy**: `if_exists='replace'` replaces entire table (atomic)
- **Validation**: Check DataFrame before loading
- **Should add**: Database transactions to ensure atomicity

### How do you implement retry logic?
**Answer:** **Not currently implemented**. Should add:
```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential())
def load_data_with_retry(df, db_path):
    # Load logic
```

---

## 🟠 8. Advanced / Real Data Engineering Questions

### How would you implement this using Kafka?
**Answer:**
- **Producer**: CSV files → Kafka topics (one topic per file type)
- **Consumer**: Kafka → Transform → Load to database
- **Benefits**: Decoupling, scalability, replay capability
- **Tools**: `kafka-python` or `confluent-kafka`

### How would you make it streaming?
**Answer:**
- **Kafka Streams** or **Spark Streaming**: Process records as they arrive
- **Windowing**: Aggregate sales by time windows (1-minute, 1-hour)
- **State management**: Track running totals, maintain state
- **Real-time dashboards**: Update dashboards as data flows

### Difference between batch ETL and streaming ETL?
**Answer:**
- **Batch (my project)**: Processes data in scheduled intervals (daily/hourly), higher latency, simpler
- **Streaming**: Processes data continuously, low latency, more complex (state management, exactly-once semantics)

### How would you deploy it in cloud?
**Answer:**
- **AWS**: S3 (storage) → Lambda/Glue (processing) → RDS/Redshift (database)
- **GCP**: Cloud Storage → Dataflow → BigQuery
- **Azure**: Blob Storage → Azure Data Factory → Azure SQL
- **Containerization**: Docker → ECS/EKS or Cloud Run

### How would you containerize it?
**Answer:**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY src/ ./src/
CMD ["python", "src/pipeline.py"]
```
- Use Docker Compose for local development
- Push to container registry (ECR, GCR)
- Deploy to Kubernetes/ECS

### How would you orchestrate using Airflow?
**Answer:**
```python
from airflow import DAG
from airflow.operators.python import PythonOperator

dag = DAG('retail_etl')

ingest_task = PythonOperator(task_id='ingest', python_callable=ingest_data)
transform_task = PythonOperator(task_id='transform', python_callable=transform_data)
load_task = PythonOperator(task_id='load', python_callable=load_data)

ingest_task >> transform_task >> load_task
```
- Schedule: `schedule_interval='@daily'`
- Dependencies: Set task dependencies
- Monitoring: Airflow UI for logs and status

### How would you implement logging?
**Answer:** **Already implemented** using Python logging:
- File handler: `pipeline.log`
- Console handler: Real-time output
- Log levels: INFO, WARNING, ERROR, CRITICAL
- **Enhancements**: Structured logging (JSON), centralized logging (ELK stack), log aggregation

### What is idempotency in ETL?
**Answer:** **Running pipeline multiple times produces same result**. Currently achieved via `if_exists='replace'`. For incremental loads, use:
- Unique identifiers (Transaction_ID)
- Upsert logic (INSERT ... ON CONFLICT UPDATE)
- Timestamp-based filtering (only process new records)

### What is data lineage?
**Answer:** **Tracking data flow from source to destination**. Should document:
- Source: Which CSV files
- Transformations: What changes applied
- Destination: Which database/table
- Dependencies: What other data/processes depend on this

### How would you test your ETL pipeline?
**Answer:**
- **Unit tests**: Test each function (ingest, transform, load) with mock data
- **Integration tests**: Test full pipeline with test database
- **Data quality tests**: Validate output schema, row counts, data ranges
- **Performance tests**: Measure processing time, memory usage
- **Tools**: `pytest`, `pytest-cov` for coverage

---

## 🟢 9. Database Deep Questions

### Why PostgreSQL over SQLite?
**Answer:** **SQLite for simplicity, PostgreSQL for production**:
- **SQLite**: File-based, no server, good for prototyping
- **PostgreSQL**: Better concurrency, advanced features, production-ready
- **Migration**: Easy with SQLAlchemy (just change connection string)

### What isolation level are you using?
**Answer:** **Default SQLite isolation** (usually READ COMMITTED). For production:
- Use **SERIALIZABLE** for strict consistency
- Or **READ COMMITTED** for better performance with acceptable consistency

### What is indexing?
**Answer:** **Data structure that speeds up queries**. Should add indexes on:
- `Date`: For time-series queries
- `Product_Name`: For product analysis
- `Region`: For regional queries
- Composite: `(Year, Month)` for monthly aggregations

### What is transaction management?
**Answer:** **Ensuring ACID properties**. Currently:
- SQLAlchemy handles transactions automatically
- `if_exists='replace'` is atomic
- **Should add**: Explicit transaction boundaries, rollback on errors

### How do you handle concurrent writes?
**Answer:** **Not currently** - single-threaded pipeline. For concurrent writes:
- Use database locks
- Implement optimistic locking (version numbers)
- Use message queue to serialize writes
- Partition data to reduce contention

### What is normalization?
**Answer:** **Organizing data to reduce redundancy**. Current schema is **denormalized** (all columns in one table). Should normalize:
- **Products table**: Product_ID, Product_Name
- **Regions table**: Region_ID, Region_Name
- **Sales table**: Transaction_ID, Date, Product_ID, Region_ID, Quantity, Price

### Did you design ER diagram?
**Answer:** **No, but should**. Would design:
- **Sales** (fact table): Transaction_ID (PK), Date, Product_ID (FK), Region_ID (FK), Customer_ID, Quantity, Price
- **Products** (dimension): Product_ID (PK), Product_Name
- **Regions** (dimension): Region_ID (PK), Region_Name
- **Customers** (dimension): Customer_ID (PK), Customer_Name

---

## 🟡 10. Real-World Thinking Questions

### If data doubles every month, what will you do?
**Answer:**
1. **Immediate**: Implement chunking and parallel processing
2. **Short-term**: Migrate to distributed system (Spark/Dask)
3. **Long-term**: 
   - Move to cloud (S3 + EMR/DataProc)
   - Use columnar storage (Parquet)
   - Implement partitioning by date
   - Consider data archiving strategy

### If business wants dashboard every 5 minutes?
**Answer:**
1. **Streaming pipeline**: Switch from batch to streaming (Kafka + Spark Streaming)
2. **Incremental updates**: Only process new data, not full reload
3. **Caching**: Cache dashboard queries, refresh incrementally
4. **Real-time database**: Use time-series DB (InfluxDB) or streaming DB (Materialize)

### If schema changes suddenly?
**Answer:**
1. **Schema versioning**: Track schema versions, support multiple versions
2. **Backward compatibility**: Handle missing/new columns gracefully
3. **Schema registry**: Use Avro/Protobuf with schema registry
4. **Migration scripts**: Automated schema migration
5. **Data validation**: Validate schema before processing

### How do you maintain backward compatibility?
**Answer:**
- **Default values**: Fill new columns with defaults for old data
- **Optional columns**: Make new columns nullable
- **Version checks**: Check schema version, apply appropriate transformations
- **Deprecation**: Gradually phase out old columns

### How do you document your pipeline?
**Answer:**
- **README.md**: Overview, setup instructions
- **Code comments**: Docstrings for each function
- **Architecture diagrams**: Visual representation
- **Data dictionary**: Document all columns, data types, sources
- **Runbooks**: Operational procedures, troubleshooting

---

## 🧠 11. Trap Questions

### What was the hardest part?
**Answer:** **Handling edge cases and ensuring data quality**. Deciding:
- How to handle missing values (drop vs fill)
- What constitutes invalid data (negative prices?)
- Balancing data loss vs data quality
- Ensuring transformations don't introduce errors

### What would you improve?
**Answer:**
1. **Chunk processing** for large files
2. **Incremental loading** instead of full replace
3. **Better error handling** with retries and dead letter queues
4. **Data validation** framework (Great Expectations)
5. **Monitoring and alerting** (metrics, dashboards)
6. **Testing** (unit, integration, data quality tests)
7. **Schema management** (explicit schema, migrations)

### If you had 1 more week?
**Answer:**
1. Add **chunk processing** for scalability
2. Implement **incremental loading** with upsert logic
3. Add **comprehensive unit tests**
4. Set up **Airflow** for scheduling
5. Add **data quality checks** (Great Expectations)
6. Create **monitoring dashboard** (Grafana)

### What mistakes did you make?
**Answer:**
1. **Memory inefficiency**: Loading entire dataset into memory
2. **No incremental loading**: Replacing entire table each run
3. **Limited error handling**: Basic try-except, no retries
4. **No testing**: Should have written tests first
5. **Schema design**: Should have designed explicit schema with indexes

### What did you learn from this?
**Answer:**
1. **ETL is more than code**: Requires understanding business logic, data quality
2. **Scalability matters**: Need to design for growth from start
3. **Error handling is critical**: Production systems need robust error handling
4. **Monitoring is essential**: Can't fix what you can't see
5. **Data quality**: Clean data is foundation for good analytics

---

## 🎯 12. One-Line Definition Questions

### Define ETL in one line.
**Answer:** ETL is a process that extracts data from sources, transforms it to meet business requirements, and loads it into a target system for analysis.

### Define data pipeline.
**Answer:** A data pipeline is an automated system that moves and processes data from source to destination, typically involving multiple stages of transformation.

### Define chunk processing.
**Answer:** Chunk processing is reading and processing data in small batches (chunks) instead of loading entire dataset into memory, enabling handling of large files.

### Define batch processing.
**Answer:** Batch processing is processing data in scheduled intervals (e.g., daily/hourly) where all data for that period is processed together, as opposed to real-time streaming.

### Define streaming.
**Answer:** Streaming is processing data continuously as it arrives in real-time, enabling low-latency analytics and immediate insights.

---

## 💣 If It's a Serious Company Interview

### Draw your architecture.
**Answer:** (Describe verbally)
```
┌─────────────┐
│  CSV Files  │ (data/ directory)
│  (Source)   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Ingest    │ (Read all CSV files)
│   Module    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Transform  │ (Clean, validate, enrich)
│   Module    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│    Load     │ (SQLite DB + CSV export)
│   Module    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Forecast   │ (Optional: ML predictions)
│   Module    │
└─────────────┘
```

### Write pseudocode for your ETL.
**Answer:**
```python
def run_etl_pipeline():
    # EXTRACT
    csv_files = find_all_csv_files(data_directory)
    raw_dataframes = []
    for file in csv_files:
        df = read_csv(file)
        raw_dataframes.append(df)
    combined_df = concatenate(raw_dataframes)
    
    # TRANSFORM
    clean_df = combined_df
    clean_df = remove_duplicates(clean_df)
    clean_df = handle_missing_values(clean_df)
    clean_df = validate_data(clean_df)
    clean_df = create_derived_columns(clean_df)
    
    # LOAD
    database_connection = connect_to_database()
    write_to_database(clean_df, database_connection)
    export_to_csv(clean_df, output_path)
    
    return success
```

### Optimize your SQL query.
**Answer:** (Example: Monthly Revenue)
```sql
-- Current (could be slow)
SELECT Year, Month, SUM(Total_Sales) as Monthly_Revenue
FROM sales
GROUP BY Year, Month
ORDER BY Year, Month;

-- Optimized (with index)
CREATE INDEX idx_date ON sales(Year, Month);
-- Query uses index for faster grouping

-- Further optimization (materialized view)
CREATE MATERIALIZED VIEW monthly_revenue AS
SELECT Year, Month, SUM(Total_Sales) as Monthly_Revenue
FROM sales
GROUP BY Year, Month;
-- Refresh periodically instead of recalculating
```

### Explain ACID properties.
**Answer:**
- **Atomicity**: All operations succeed or all fail (transaction)
- **Consistency**: Data remains valid after transaction
- **Isolation**: Concurrent transactions don't interfere
- **Durability**: Committed data persists even after system failure

### Difference between OLTP and OLAP.
**Answer:**
- **OLTP (Online Transaction Processing)**: Optimized for transactions (INSERT/UPDATE), normalized schema, current data (e.g., order processing)
- **OLAP (Online Analytical Processing)**: Optimized for analytics (SELECT), denormalized schema, historical data (e.g., data warehouses)

### How would you handle 1 million rows per second?
**Answer:**
1. **Distributed system**: Spark Streaming or Flink
2. **Message queue**: Kafka for buffering and decoupling
3. **Parallel processing**: Multiple workers processing partitions
4. **Columnar storage**: Parquet format for efficient I/O
5. **Database**: Time-series DB (InfluxDB) or distributed DB (Cassandra)
6. **Partitioning**: Partition by time/region for parallel writes
7. **Batch windows**: Aggregate in time windows (1-second, 1-minute)

---

## 🌟 Final Advice - Key Points to Emphasize

### What problem you solved
**Answer:** Automated processing of scattered retail sales data, ensuring data quality and enabling analytics/forecasting.

### How data flows
**Answer:** CSV files → Ingest (concatenate) → Transform (clean/enrich) → Load (SQLite + CSV) → Forecast (optional ML).

### Why you chose each tool
**Answer:**
- **Pandas**: Industry standard for data manipulation
- **SQLite**: Simple, no server setup, sufficient for scale
- **SQLAlchemy**: Database abstraction, easy to migrate
- **Prophet**: For advanced time-series forecasting (handles seasonality and trends)

### How you handled large data
**Answer:** **Currently**: Loads into memory (works for small-medium data). **Would handle**: Chunk processing, parallel file reading, distributed processing (Spark).

### How you would scale it
**Answer:**
1. **Short-term**: Chunking, parallel processing, better indexing
2. **Medium-term**: Migrate to PostgreSQL, add Airflow orchestration
3. **Long-term**: Cloud deployment (S3 + EMR), streaming pipeline (Kafka), distributed processing (Spark)

---

**Remember**: Be honest about limitations, show you understand trade-offs, and demonstrate you can think about production requirements even if not fully implemented.
