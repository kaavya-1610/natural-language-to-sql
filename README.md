# 🗄️ Natural Language to SQL Generator

An AI-powered application that converts **natural language questions into SQLite SQL queries** using a locally running **Gemma 2B model through Ollama**.

Users can ask questions about their database using plain English, and the application generates, validates, executes, and displays the corresponding SQL query results.

---

## 📌 Project Overview

Traditional database systems require users to understand SQL syntax before they can retrieve information.

For example, a user who wants to find employees earning more than 50,000 would normally need to write:

```sql
SELECT *
FROM employees
WHERE salary > 50000;
```

This project allows the user to simply ask:

```text
Show employees earning more than 50000
```

The application uses Gemma 2B to convert the natural-language question into SQL.

---

## 🎯 Objective

The main objective of this project is to build a simple and secure **Natural Language to SQL system** that allows users to interact with SQLite databases without manually writing SQL queries.

---

## ✨ Features

### 1. Natural Language → SQL

Users can ask database questions using normal language.

Example:

```text
Show students who scored more than 80
```

The system generates:

```sql
SELECT *
FROM students
WHERE marks > 80;
```

---

### 2. Local LLM Processing

The application uses:

* Gemma 2B
* Ollama

The model runs locally instead of relying on an external cloud API.

---

### 3. Automatic Database Schema Detection

The application reads the database schema and provides the available tables and columns to the LLM.

Example:

```text
students(
    id,
    name,
    department,
    marks
)
```

This helps the model generate SQL based on the actual database structure.

---

### 4. SQLite Database Support

The project uses SQLite for database operations.

The application can work with the built-in sample database and can also accept uploaded SQLite databases.

Supported formats:

```text
.db
.sqlite
.sqlite3
```

---

### 5. Database Question Relevance Check

Before SQL generation, the application checks whether the user's question is related to the connected database.

For example:

```text
Show students above 80
```

is accepted.

But:

```text
What is the capital of France?
```

is rejected because it is unrelated to the database.

---

### 6. SQL Security Validation

The generated SQL is validated before execution.

Only `SELECT` queries are allowed.

The system rejects potentially destructive commands such as:

```text
INSERT
UPDATE
DELETE
DROP
ALTER
CREATE
TRUNCATE
ATTACH
DETACH
PRAGMA
```

Multiple SQL statements are also rejected.

---

### 7. Query Execution

After validation, the SQL query is executed against the SQLite database.

The results are displayed in a table.

---

### 8. CSV Export

Users can download query results as a CSV file.

---

### 9. Query History

The application maintains a history of executed queries.

The history displays:

* Natural language question
* Generated SQL
* Number of returned rows
* Query execution time

---

### 10. Optional SQL Explanation

SQL explanations are **not generated automatically**.

The user can click:

```text
💡 Explain This SQL
```

when an explanation is needed.

This prevents unnecessary LLM calls.

---

### 11. Database Dashboard

The application displays:

* Database name
* Number of tables
* Number of columns
* Database type
* Available tables
* Database schema

---

## 🏗️ System Architecture

```text
                 User
                  │
                  ▼
        Natural Language Question
                  │
                  ▼
       Database Relevance Check
                  │
          ┌───────┴────────┐
          │                │
     Database Query    General Question
          │                │
          ▼                ▼
     SQL Generator       Reject
          │
          ▼
      Generated SQL
          │
          ▼
     SQL Validator
          │
      ┌───┴───┐
      │       │
    Safe    Unsafe
      │       │
      ▼       ▼
   SQLite   Block
      │
      ▼
    Results
      │
      ├──────────────► CSV Download
      │
      ▼
Optional SQL Explanation
```

---

## 🧠 How It Works

### Step 1 — User asks a question

Example:

```text
Show students who scored more than 80
```

### Step 2 — Database relevance check

Gemma determines whether the question can be answered using the current database.

```text
DATABASE_QUERY
```

### Step 3 — Schema is provided

The system provides the database schema to Gemma.

Example:

```text
students(
    id,
    name,
    department,
    marks
)
```

### Step 4 — SQL generation

Gemma generates:

```sql
SELECT *
FROM students
WHERE marks > 80;
```

### Step 5 — SQL validation

The application checks whether the generated SQL is safe.

```text
SELECT → Allowed
DROP   → Rejected
DELETE → Rejected
UPDATE → Rejected
```

### Step 6 — SQL execution

The validated query is executed against SQLite.

### Step 7 — Results

The returned records are displayed in the Streamlit interface.

---

## 🛡️ Security

Security is an important part of this project because the SQL query is generated by an LLM.

The application implements several safety mechanisms.

### SELECT-only policy

Only queries beginning with `SELECT` are allowed.

### Dangerous keyword detection

The application blocks commands such as:

```text
DROP
DELETE
UPDATE
INSERT
ALTER
CREATE
TRUNCATE
```

### Multiple statement detection

Queries such as:

```sql
SELECT * FROM students;
DROP TABLE students;
```

are rejected.

### SQL comment detection

Suspicious SQL comments are blocked.

### Read-only database access

The database execution layer is designed for read-only query operations.

---

## 🛠️ Technology Stack

| Technology | Purpose                         |
| ---------- | ------------------------------- |
| Python     | Main programming language       |
| Streamlit  | Web interface                   |
| SQLite     | Database                        |
| Ollama     | Local LLM runtime               |
| Gemma 2B   | Natural language processing     |
| Pandas     | Result table and CSV processing |
| Requests   | Communication with Ollama       |

---

## 📁 Project Structure

```text
Text to SQL/
│
├── app.py
├── database.db
├── schema.sql
├── requirements.txt
│
├── agent/
│   ├── __init__.py
│   └── sql_agent.py
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── llm/
│   ├── __init__.py
│   └── ollama_client.py
│
├── prompts/
│   └── sql_prompt.txt
│
├── utils/
│   └── validator.py
│
└── venv/
```

---

## ⚙️ Installation

### 1. Clone the project

```bash
git clone <your-github-repository-url>
```

Move into the project directory:

```bash
cd Text-to-SQL
```

---

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Install Ollama

Install Ollama on your system and make sure it is running.

Then download the Gemma 2B model:

```bash
ollama pull gemma2:2b
```

Verify that the model is available:

```bash
ollama list
```

You should see:

```text
gemma2:2b
```

---

## ▶️ Running the Application

Activate the virtual environment:

```bash
venv\Scripts\activate
```

Start the Streamlit application:

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 🧪 Example Questions

For an employee database:

```text
Show all employees
```

```text
Show employees earning more than 50000
```

```text
Show the highest salary
```

```text
Count the number of employees
```

```text
Show employees from IT
```

For a student database:

```text
Show all students
```

```text
Show students who scored more than 80
```

```text
Show the highest marks
```

```text
Count the number of students
```

---

## 🚫 Unsupported Questions

The application is designed for database-related questions.

For example:

```text
What is the capital of France?
```

will be rejected because it is not related to the connected database.

---

## ⚠️ Current Limitations

The current version has some limitations:

* SQLite is currently the supported database.
* Only read-only `SELECT` queries are allowed.
* Complex database relationships may require better prompting.
* Small language models may occasionally generate incorrect SQL.
* Natural-language ambiguity can lead to incorrect query generation.
* Query history currently exists only during the active application session.

---

## 🚀 Future Enhancements

Possible future improvements include:

* Support for MySQL and PostgreSQL
* Better JOIN generation
* Automatic SQL correction
* Persistent query history
* Database relationship visualization
* Query performance analysis

---

## 🎓 Learning Outcomes

This project provides practical experience with:

* Large Language Models
* Prompt engineering
* Ollama
* Gemma
* Natural Language Processing
* SQL generation
* SQLite
* Streamlit
* Python
* Database schema extraction
* SQL validation
* Secure query execution
* LLM application development

---

## 👨‍💻 Project Purpose

This project was developed as a practical exploration of how **local Large Language Models can be combined with traditional database systems** to create a natural-language database interface.

The project focuses on making database querying easier while maintaining control over generated SQL through validation and read-only execution.

```
```
