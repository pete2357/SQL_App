import streamlit as st
import pandas as pd
import duckdb

# 1. Page Configuration
st.set_page_config(page_title="Universal SQL Query App", page_icon="📊")
st.title("📊 Universal SQL Query App")
st.markdown("### Upload a CSV or Excel file and run SQL queries on it instantly.")

# 2. File Uploader
uploaded_file = st.file_uploader("Choose a file", type=["csv", "xlsx"])

if uploaded_file:
    # 3. Load Data into a Pandas DataFrame
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        # Show a preview of the data so the user knows column names
        st.write("Data Preview:")
        st.dataframe(df.head(3))
        
        st.info("Your table is named **`df`**. Use this name in your SQL query.")

        # 4. SQL Query Input
        query = st.text_area("Write your SQL query here:", value="SELECT * FROM df LIMIT 10")

        # 5. Run Query
        if st.button("Run Query"):
            try:
                # DuckDB runs the query directly on the Pandas dataframe 'df'
                result = duckdb.query(query).df()
                st.success("Query executed successfully!")
                st.dataframe(result)
            except Exception as e:
                st.error(f"SQL Error: {e}")

    except Exception as e:
        st.error(f"Error reading file: {e}")

else:
    st.info("Please upload a file to begin.")