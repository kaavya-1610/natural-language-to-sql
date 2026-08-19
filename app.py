
import os
import time

import pandas as pd
import streamlit as st

from database.db import DatabaseManager
from agent.sql_agent import SQLAgent
from utils.validator import SQLValidator


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Natural Language to SQL",
    page_icon="🗄️",
    layout="wide"
)


# ============================================================
# INITIALIZE APPLICATION
# ============================================================

@st.cache_resource
def initialize_app():

    db = DatabaseManager()

    db.create_tables()
    db.insert_sample_data()

    agent = SQLAgent()

    return db, agent


db, agent = initialize_app()


# ============================================================
# SESSION STATE
# ============================================================

if "query_history" not in st.session_state:
    st.session_state.query_history = []


if "current_schema" not in st.session_state:
    st.session_state.current_schema = db.get_schema()


if "database_name" not in st.session_state:
    st.session_state.database_name = "Sample Database"


if "last_sql" not in st.session_state:
    st.session_state.last_sql = ""


if "last_question" not in st.session_state:
    st.session_state.last_question = ""


if "using_uploaded_database" not in st.session_state:
    st.session_state.using_uploaded_database = False


# ============================================================
# DATABASE INFORMATION
# ============================================================

def get_database_info():

    try:

        conn = db.connect()

        cursor = conn.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name;
        """)

        tables = [
            row[0]
            for row in cursor.fetchall()
        ]

        total_columns = 0

        for table in tables:

            cursor.execute(
                f'PRAGMA table_info("{table}")'
            )

            columns = cursor.fetchall()

            total_columns += len(columns)

        conn.close()

        return len(tables), total_columns, tables

    except Exception:

        return 0, 0, []


table_count, column_count, tables = (
    get_database_info()
)


# ============================================================
# HEADER
# ============================================================

st.title(
    "🗄️ Natural Language → SQL"
)

st.markdown(
    "Ask questions about your database in **plain English** "
    "and let **Gemma 2B** generate the SQL query."
)

st.divider()


# ============================================================
# DATABASE OVERVIEW
# ============================================================

st.subheader(
    "📊 Database Overview"
)

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "Database",
        st.session_state.database_name
    )


with col2:

    st.metric(
        "Tables",
        table_count
    )


with col3:

    st.metric(
        "Columns",
        column_count
    )


with col4:

    st.metric(
        "Database Type",
        "SQLite"
    )


st.divider()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header(
        "📂 Database"
    )


    # ========================================================
    # UPLOAD DATABASE
    # ========================================================

    uploaded_file = st.file_uploader(
        "Upload a SQLite database",
        type=[
            "db",
            "sqlite",
            "sqlite3"
        ]
    )


    if uploaded_file is not None:

        upload_directory = "uploaded_databases"

        os.makedirs(
            upload_directory,
            exist_ok=True
        )

        database_path = os.path.join(
            upload_directory,
            uploaded_file.name
        )


        with open(
            database_path,
            "wb"
        ) as file:

            file.write(
                uploaded_file.getbuffer()
            )


        try:

            db.set_database(
                database_path
            )

            uploaded_schema = (
                db.get_schema()
            )


            if not uploaded_schema.strip():

                st.error(
                    "The uploaded database does not "
                    "contain any user tables."
                )


            else:

                st.session_state.current_schema = (
                    uploaded_schema
                )

                st.session_state.database_name = (
                    uploaded_file.name
                )

                st.session_state.using_uploaded_database = (
                    True
                )

                st.session_state.last_sql = ""

                st.success(
                    "Database uploaded successfully!"
                )


        except Exception:

            st.error(
                "Unable to read the uploaded database."
            )


    # ========================================================
    # RESET DATABASE
    # ========================================================

    if st.session_state.using_uploaded_database:

        if st.button(
            "🔄 Reset to Sample Database",
            use_container_width=True
        ):

            db.set_database(
                "database.db"
            )

            st.session_state.current_schema = (
                db.get_schema()
            )

            st.session_state.database_name = (
                "Sample Database"
            )

            st.session_state.using_uploaded_database = (
                False
            )

            st.session_state.last_sql = ""

            st.rerun()


    st.divider()


    # ========================================================
    # CURRENT DATABASE
    # ========================================================

    st.subheader(
        "📁 Current Database"
    )

    st.write(
        st.session_state.database_name
    )


    # ========================================================
    # TABLES
    # ========================================================

    st.subheader(
        "📋 Tables"
    )

    if tables:

        for table in tables:

            st.write(
                f"• `{table}`"
            )

    else:

        st.caption(
            "No tables found."
        )


    # ========================================================
    # SCHEMA
    # ========================================================

    st.subheader(
        "🔍 Schema"
    )

    st.code(
        st.session_state.current_schema,
        language="text"
    )


    # ========================================================
    # QUERY HISTORY
    # ========================================================

    st.divider()

    st.subheader(
        "📜 Query History"
    )


    if st.session_state.query_history:

        if st.button(
            "🧹 Clear History",
            use_container_width=True
        ):

            st.session_state.query_history = []

            st.rerun()


        for index, item in enumerate(
            reversed(
                st.session_state.query_history
            ),
            start=1
        ):

            with st.expander(
                f"{index}. {item['question']}"
            ):

                st.code(
                    item["sql"],
                    language="sql"
                )

                st.caption(
                    f"Rows returned: "
                    f"{item['rows']}"
                )

                st.caption(
                    f"Execution time: "
                    f"{item['execution_time']:.3f}s"
                )


    else:

        st.caption(
            "No queries executed yet."
        )


# ============================================================
# QUESTION SECTION
# ============================================================

st.subheader(
    "💬 Ask a Question"
)

question = st.text_area(
    "Enter your question",
    placeholder=(
        "Example:\n"
        "Show students who scored more than 80"
    ),
    height=100,
    label_visibility="collapsed"
)


# ============================================================
# GENERATE SQL
# ============================================================

generate_button = st.button(
    "🚀 Generate SQL",
    type="primary",
    use_container_width=True
)


if generate_button:

    # ========================================================
    # EMPTY QUESTION
    # ========================================================

    if not question.strip():

        st.warning(
            "⚠️ Please enter a question first."
        )

        st.stop()


    # ========================================================
    # DATABASE QUESTION CHECK
    # ========================================================

    with st.spinner(
        "🔎 Checking your question..."
    ):

        try:

            is_database_question = (
                agent.is_database_question(
                    st.session_state.current_schema,
                    question
                )
            )

        except Exception:

            st.error(
                "❌ Unable to check the question."
            )

            st.info(
                "Make sure Ollama is running and "
                "Gemma 2B is available."
            )

            st.stop()


    # ========================================================
    # REJECT GENERAL QUESTION
    # ========================================================

    if not is_database_question:

        st.warning(
            "⚠️ This application only answers "
            "questions related to the connected database."
        )

        st.info(
            "Try asking something like:"
        )

        st.write(
            "• Show all students"
        )

        st.write(
            "• Show students who scored more than 80"
        )

        st.write(
            "• Count the number of employees"
        )

        st.write(
            "• Show the highest salary"
        )

        st.stop()


    # ========================================================
    # GENERATE SQL
    # ========================================================

    start_time = time.time()


    try:

        with st.spinner(
            "🤖 Gemma is generating SQL..."
        ):

            raw_response = (
                agent.generate_sql(
                    st.session_state.current_schema,
                    question
                )
            )


    except Exception:

        st.error(
            "❌ Unable to generate SQL."
        )

        st.info(
            "Make sure Ollama is running and "
            "Gemma 2B is available."
        )

        st.stop()


    # ========================================================
    # EXTRACT SQL
    # ========================================================

    try:

        sql = (
            SQLValidator.extract_sql(
                raw_response
            )
        )

    except Exception:

        st.error(
            "❌ Could not extract SQL."
        )

        st.stop()


    # ========================================================
    # EMPTY SQL
    # ========================================================

    if not sql.strip():

        st.error(
            "❌ Gemma did not generate a valid SQL query."
        )

        st.stop()


    st.session_state.last_sql = sql

    st.session_state.last_question = (
        question
    )


    # ========================================================
    # SHOW SQL
    # ========================================================

    st.subheader(
        "🔍 Generated SQL"
    )

    st.code(
        sql,
        language="sql"
    )


    # ========================================================
    # SECURITY VALIDATION
    # ========================================================

    if not SQLValidator.is_safe(sql):

        st.error(
            "🚫 Unsafe SQL detected."
        )

        st.warning(
            "Only SELECT queries are allowed."
        )

        st.info(
            "The query was blocked and was NOT executed."
        )

        st.stop()


    # ========================================================
    # EXECUTE SQL
    # ========================================================

    try:

        columns, result = (
            db.execute_query(sql)
        )

    except Exception:

        st.error(
            "❌ Database execution failed."
        )

        st.stop()


    execution_time = (
        time.time() - start_time
    )


    # ========================================================
    # SQL EXECUTION ERROR
    # ========================================================

    if columns is None:

        st.error(
            "❌ Generated SQL could not be "
            "executed against this database."
        )

        with st.expander(
            "Show database error"
        ):

            st.code(
                result,
                language="text"
            )

        st.stop()


    # ========================================================
    # RESULTS
    # ========================================================

    st.subheader(
        "📊 Query Results"
    )


    if result:

        dataframe = pd.DataFrame(
            result,
            columns=columns
        )


        st.dataframe(
            dataframe,
            use_container_width=True,
            hide_index=True
        )


        result_col1, result_col2 = (
            st.columns(2)
        )


        with result_col1:

            st.metric(
                "Rows Returned",
                len(result)
            )


        with result_col2:

            st.metric(
                "Columns Returned",
                len(columns)
            )


        csv_data = (
            dataframe.to_csv(
                index=False
            )
        )


        st.download_button(
            label=(
                "📥 Download Results as CSV"
            ),
            data=csv_data,
            file_name="query_results.csv",
            mime="text/csv"
        )


    else:

        st.info(
            "The query executed successfully, "
            "but returned no results."
        )


    # ========================================================
    # EXECUTION TIME
    # ========================================================

    st.caption(
        f"⏱️ Query execution time: "
        f"{execution_time:.3f} seconds"
    )


    # ========================================================
    # QUERY HISTORY
    # ========================================================

    st.session_state.query_history.append(
        {
            "question": question,
            "sql": sql,
            "rows": len(result),
            "execution_time": execution_time
        }
    )


# ============================================================
# OPTIONAL SQL EXPLANATION
# ============================================================

if st.session_state.last_sql:

    st.divider()

    st.subheader(
        "💡 SQL Explanation"
    )

    st.caption(
        "Explanation is optional. Gemma is called "
        "only when you request it."
    )


    explain_button = st.button(
        "💡 Explain This SQL"
    )


    if explain_button:

        try:

            with st.spinner(
                "🤖 Gemma is explaining the SQL..."
            ):

                explanation = (
                    agent.explain_sql(
                        st.session_state.last_sql
                    )
                )


            st.info(
                explanation
            )


        except Exception:

            st.error(
                "❌ Could not generate the explanation."
            )


# ============================================================
# EXAMPLE QUESTIONS
# ============================================================

st.divider()

st.subheader(
    "💡 Example Questions"
)


example_col1, example_col2 = (
    st.columns(2)
)


with example_col1:

    st.write(
        "• Show all students"
    )

    st.write(
        "• Show students who scored more than 80"
    )

    st.write(
        "• Show the highest marks"
    )


with example_col2:

    st.write(
        "• Count the number of students"
    )

    st.write(
        "• Show students from Computer Science"
    )

    st.write(
        "• Show the average marks"
    )

