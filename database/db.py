
import sqlite3


class DatabaseManager:

    def __init__(self, db_name="database.db"):

        self.db_name = db_name

    def connect(self):

        return sqlite3.connect(
            self.db_name
        )

    def set_database(self, db_path):

        self.db_name = db_path

    def create_tables(self):

        conn = self.connect()

        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            salary INTEGER NOT NULL
        )
        """)

        conn.commit()

        conn.close()

    def insert_sample_data(self):

        conn = self.connect()

        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM departments"
        )

        department_count = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM employees"
        )

        employee_count = cursor.fetchone()[0]

        if (
            department_count == 0
            and employee_count == 0
        ):

            departments = [
                (1, "IT"),
                (2, "HR"),
                (3, "Sales")
            ]

            employees = [
                (1, "Alice", "IT", 65000),
                (2, "Bob", "HR", 45000),
                (3, "Charlie", "Sales", 55000)
            ]

            cursor.executemany(
                "INSERT INTO departments VALUES (?, ?)",
                departments
            )

            cursor.executemany(
                "INSERT INTO employees VALUES (?, ?, ?, ?)",
                employees
            )

            conn.commit()

        conn.close()

    def get_schema(self):

        conn = self.connect()

        cursor = conn.cursor()

        cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name;
        """)

        tables = cursor.fetchall()

        schema = ""

        for table in tables:

            table_name = table[0]

            cursor.execute(
                f'PRAGMA table_info("{table_name}")'
            )

            columns = cursor.fetchall()

            schema += f"{table_name}(\n"

            for column in columns:

                column_name = column[1]

                column_type = column[2]

                if column_type:

                    schema += (
                        f"    {column_name} "
                        f"{column_type},\n"
                    )

                else:

                    schema += (
                        f"    {column_name},\n"
                    )

            schema = schema.rstrip(",\n")

            schema += "\n)\n\n"

        conn.close()

        return schema

    def execute_query(self, query):

        conn = None

        try:

            # Open database in read-only mode
            conn = sqlite3.connect(
                f"file:{self.db_name}?mode=ro",
                uri=True
            )

            cursor = conn.cursor()

            # Execute query
            cursor.execute(query)

            if cursor.description:

                columns = [
                    description[0]
                    for description in cursor.description
                ]

                rows = cursor.fetchall()

                return columns, rows

            return [], []

        except Exception as e:

            return None, str(e)

        finally:

            if conn:

                conn.close()

