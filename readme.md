# 📊 Universal SQL Explorer

A lightweight web application that allows users to upload CSV or Excel datasets and run SQL queries directly in the browser without setting up a database.

## 🚀 Features

- Upload CSV and Excel (.xlsx) datasets
- Support for multi-sheet Excel workbooks
- Dataset overview with row count, column count, and file size
- Column-level data type and missing-value analysis
- Execute SQL queries using DuckDB
- Query execution time tracking
- Large-result handling for improved performance
- Download complete query results as CSV
- File validation and error handling
- Restricted DuckDB external access for safer public usage

## 🛠 Tech Stack

- Python
- Streamlit
- Pandas
- DuckDB
- OpenPyXL

## 💡 How It Works

1. Upload a CSV or Excel dataset.
2. Inspect the dataset structure and column information.
3. Write SQL queries using `df` as the table name.
4. Execute the query using DuckDB.
5. View and download the results.