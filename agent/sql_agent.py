
from llm.ollama_client import OllamaClient


class SQLAgent:

    def __init__(self):

        self.client = OllamaClient()


    # ==========================================================
    # CHECK WHETHER QUESTION IS RELATED TO DATABASE
    # ==========================================================

    def is_database_question(self, schema, question):

        prompt = f"""
You are a database question classifier.

Your job is to determine whether the user's question
can be answered using the database schema provided below.

Database Schema:

{schema}

User Question:

{question}

Rules:

1. Return DATABASE_QUERY if the question asks for
   information that can be obtained from the database.

2. Return GENERAL_QUESTION if the question is unrelated
   to the database.

3. Return ONLY one of these two labels:

DATABASE_QUERY

or

GENERAL_QUESTION

Do not provide explanations.
Do not answer the question.
Return only the label.
"""

        response = self.client.generate(prompt)

        if not response:

            return False

        response = response.strip().upper()

        # Remove possible markdown formatting
        response = response.replace("`", "")

        if "DATABASE_QUERY" in response:

            return True

        return False


    # ==========================================================
    # GENERATE SQL
    # ==========================================================

    def generate_sql(self, schema, question):

        prompt = f"""
You are an SQL expert.

Your task is to convert the user's question
into a SQLite SQL query.

Database Schema:

{schema}

User Question:

{question}

Rules:

1. Generate ONLY SQLite SELECT queries.

2. Do not generate INSERT.

3. Do not generate UPDATE.

4. Do not generate DELETE.

5. Do not generate DROP.

6. Do not generate ALTER.

7. Do not generate CREATE.

8. Do not generate multiple SQL statements.

9. Use only tables and columns that exist
   in the provided database schema.

10. Do not answer the question in natural language.

11. Return ONLY the SQL query.

Example:

Question:
Show employees earning more than 50000

SQL:
SELECT *
FROM employees
WHERE salary > 50000;
"""

        return self.client.generate(prompt)


    # ==========================================================
    # EXPLAIN SQL
    # ==========================================================

    def explain_sql(self, sql):

        prompt = f"""
You are an SQL teacher.

Explain the following SQLite SQL query
in simple language.

SQL:

{sql}

Explain:

1. What the query does.
2. Which table it uses.
3. Which columns it uses.
4. What conditions are applied.

Keep the explanation short and beginner-friendly.
Do not generate another SQL query.
"""

        return self.client.generate(prompt)

