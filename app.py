import streamlit as st
import pandas as pd
import duckdb
import time

MAX_FILE_SIZE_MB = 25
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
MAX_DISPLAY_ROWS = 1000

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Universal SQL Explorer",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# Functions
# --------------------------------------------------

def load_data(uploaded_file, sheet_name=None):
    """
    Validate and load a CSV or Excel file into a Pandas DataFrame.
    """

    if uploaded_file.size == 0:
        raise ValueError("The uploaded file is empty.")

    if uploaded_file.size > MAX_FILE_SIZE_BYTES:
        raise ValueError(
            f"File is too large. Maximum allowed size is {MAX_FILE_SIZE_MB} MB."
        )

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        dataframe = pd.read_csv(uploaded_file)

    elif file_name.endswith(".xlsx"):
        dataframe = pd.read_excel(
            uploaded_file,
            sheet_name=sheet_name
        )

    else:
        raise ValueError(
            "Unsupported file format. Please upload a CSV or Excel (.xlsx) file."
        )

    if dataframe.empty:
        raise ValueError(
            "The uploaded file does not contain any data."
        )

    if dataframe.shape[1] == 0:
        raise ValueError(
            "No columns were found in the uploaded file."
        )

    if dataframe.columns.duplicated().any():

        duplicate_columns = (
            dataframe.columns[
                dataframe.columns.duplicated()
            ]
            .tolist()
        )

        raise ValueError(
            "Duplicate column names found: "
            + ", ".join(
                map(str, duplicate_columns)
            )
            + ". Please rename duplicate columns and upload the file again."
        )

    return dataframe


def execute_query(query, dataframe):
    """
    Execute a SQL query on the uploaded DataFrame using DuckDB.
    """

    connection = duckdb.connect(database=":memory:")

    try:
        # Restrict external access for public use
        connection.execute("SET enable_external_access = false")
        connection.execute("SET autoload_known_extensions = false")
        connection.execute("SET autoinstall_known_extensions = false")
        connection.execute("SET allow_community_extensions = false")
        connection.execute("SET lock_configuration = true")

        connection.register("df", dataframe)

        result = connection.execute(query).fetchdf()

        return result

    finally:
        connection.close()


def main():
    """
    Main Streamlit application.
    """

    # --------------------------------------------------
    # Landing Page
    # --------------------------------------------------

    st.title("📊 Universal SQL Explorer")

    st.markdown(
        """
        ### Query your data without setting up a database.

        Upload a CSV or Excel dataset, explore its structure,
        and run SQL queries directly in your browser using DuckDB.
        """
    )

    st.write("")

    # --------------------------------------------------
    # File Uploader
    # --------------------------------------------------

    uploaded_file = st.file_uploader(
        "Upload your dataset",
        type=["csv", "xlsx"],
        max_upload_size=MAX_FILE_SIZE_MB,
        help=(
            f"Supported formats: CSV and Excel (.xlsx). "
            f"Maximum file size: {MAX_FILE_SIZE_MB} MB."
        )
    )

    if uploaded_file is None:
        st.caption(
            f"Supported formats: CSV, XLSX • Maximum file size: {MAX_FILE_SIZE_MB} MB"
        )

        st.divider()

        st.subheader("How it works")

        step_1, step_2, step_3 = st.columns(3)

        with step_1:
            with st.container(border=True):
                st.markdown("### 📁 Upload")
                st.write(
                    "Upload a CSV or Excel dataset directly from your computer."
                )

        with step_2:
            with st.container(border=True):
                st.markdown("### 🔍 Explore")
                st.write(
                    "Inspect dataset size, columns, data types and missing values."
                )

        with step_3:
            with st.container(border=True):
                st.markdown("### ⚡ Query")
                st.write(
                    "Write SQL queries and execute them instantly using DuckDB."
                )

        st.write("")

        return

    # --------------------------------------------------
    # Excel Sheet Selection
    # --------------------------------------------------

    selected_sheet = None

    if uploaded_file.name.lower().endswith(".xlsx"):

        try:
            excel_file = pd.ExcelFile(uploaded_file)
            sheet_names = excel_file.sheet_names

            if len(sheet_names) > 1:
                selected_sheet = st.selectbox(
                    "Select Excel sheet",
                    options=sheet_names,
                    help="Choose the worksheet you want to explore and query."
                )

            else:
                selected_sheet = sheet_names[0]

        except Exception as error:
            st.error(
                "The Excel workbook could not be read."
            )

            with st.expander("View error details"):
                st.code(str(error))

            return

    # Load dataset
    try:
        df = load_data(
            uploaded_file,
            selected_sheet
        )

    except ValueError as error:
        st.error(str(error))
        return

    except pd.errors.EmptyDataError:
        st.error(
            "The CSV file appears to be empty or contains no readable data."
        )
        return

    except pd.errors.ParserError:
        st.error(
            "The CSV file could not be parsed. Please check the file structure."
        )
        return

    except Exception as error:
        st.error(
            "The file could not be read."
        )

        with st.expander("View error details"):
            st.code(str(error))

        return

    st.success(f"✅ {uploaded_file.name} loaded successfully.")

    if selected_sheet is not None:
        st.caption(
            f"Active Excel sheet: **{selected_sheet}**"
        )

    # --------------------------------------------------
    # Dataset Overview
    # --------------------------------------------------

    st.subheader("Dataset Overview")

    row_count = df.shape[0]
    column_count = df.shape[1]

    file_size_kb = uploaded_file.size / 1024

    if file_size_kb >= 1024:
        file_size_display = f"{file_size_kb / 1024:.2f} MB"
    else:
        file_size_display = f"{file_size_kb:.2f} KB"


    metric_1, metric_2, metric_3 = st.columns(3)

    with metric_1:
        st.metric(
            "Total Rows",
            f"{row_count:,}"
        )

    with metric_2:
        st.metric(
            "Total Columns",
            f"{column_count:,}"
        )

    with metric_3:
        st.metric(
            "File Size",
            file_size_display
        )

    # --------------------------------------------------
    # Column Information
    # --------------------------------------------------

    with st.expander("View Column Information"):

        column_info = pd.DataFrame({
            "Column Name": df.columns,
            "Data Type": [
                str(dtype)
                for dtype in df.dtypes
            ],
            "Missing Values": [
                int(df[column].isna().sum())
                for column in df.columns
            ]
        })

        column_info["Missing %"] = [
            round(
                (df[column].isna().sum() / len(df)) * 100,
                2
            )
            for column in df.columns
        ]

        st.dataframe(
            column_info,
            width="stretch",
            hide_index=True
        )

    st.divider()

    # --------------------------------------------------
    # SQL Query Editor
    # --------------------------------------------------

    st.subheader("SQL Query Editor")

    st.caption(
        "Query table: `df`"
    )

    with st.container(border=True):

        query = st.text_area(
            "SQL Query",
            value="",
            placeholder="Write your Query here",
            height=200,
            label_visibility="collapsed"
        )

        run_query = st.button(
            "▶ Run Query",
            type="primary",
            width="stretch"
        )


    # --------------------------------------------------
    # Run Query
    # --------------------------------------------------

    if run_query:

        if not query.strip():
            st.warning(
                "Please enter a SQL query before running it."
            )

        else:

            try:
                with st.spinner("Running query..."):

                    start_time = time.perf_counter()

                    result = execute_query(
                        query,
                        df
                    )

                    execution_time = (
                        time.perf_counter() - start_time
                    )

                st.success(
                    "Query executed successfully!"
                )


                # --------------------------------------------------
                # Query Results
                # --------------------------------------------------

                st.divider()

                st.subheader("Query Results")

                result_1, result_2 = st.columns(2)

                with result_1:
                    st.metric(
                        "Rows Returned",
                        f"{len(result):,}"
                    )

                with result_2:
                    st.metric(
                        "Execution Time",
                        f"{execution_time:.3f} sec"
                    )

                if result.empty:

                    st.info(
                        "The query executed successfully but returned no rows."
                    )

                else:

                    if len(result) > MAX_DISPLAY_ROWS:

                        st.warning(
                            f"The query returned {len(result):,} rows. "
                            f"Only the first {MAX_DISPLAY_ROWS:,} rows are displayed "
                            "to keep the app responsive."
                        )

                        displayed_result = result.head(
                            MAX_DISPLAY_ROWS
                        )

                    else:

                        displayed_result = result


                    st.dataframe(
                        displayed_result,
                        width="stretch",
                        hide_index=True
                    )


                    # --------------------------------------------------
                    # Download Results
                    # --------------------------------------------------

                    csv_data = result.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        label="⬇ Download CSV",
                        data=csv_data,
                        file_name="query_results.csv",
                        mime="text/csv",
                        width="stretch",
                        on_click="ignore"
                    )


            except Exception as error:

                st.error(
                    "The SQL query could not be executed. "
                    "Please check your syntax, table name, "
                    "and column names."
                )

                with st.expander(
                    "View SQL error details"
                ):

                    st.code(
                        str(error)
                    )


    st.divider()

    st.caption(
        "Universal SQL Explorer • Built with Python, Streamlit, Pandas and DuckDB"
    )

# --------------------------------------------------
# Run Application
# --------------------------------------------------

if __name__ == "__main__":
    main()