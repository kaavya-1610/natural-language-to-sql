
import re


class SQLValidator:

    FORBIDDEN_KEYWORDS = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "CREATE",
        "REPLACE",
        "TRUNCATE",
        "ATTACH",
        "DETACH",
        "PRAGMA",
        "VACUUM",
        "REINDEX",
    ]

    @staticmethod
    def extract_sql(response):

        if not response:
            return ""

        response = response.strip()

        # Remove Markdown code fences
        response = re.sub(
            r"```sql\s*",
            "",
            response,
            flags=re.IGNORECASE
        )

        response = re.sub(
            r"```\s*",
            "",
            response
        )

        response = response.strip()

        # Find the first SELECT
        match = re.search(
            r"\bSELECT\b",
            response,
            flags=re.IGNORECASE
        )

        if match:

            sql = response[match.start():]

        else:

            sql = response

        return sql.strip()

    @staticmethod
    def is_safe(sql):

        if not sql:
            return False

        sql = sql.strip()

        # --------------------------------------------------
        # Rule 1: Query MUST start with SELECT
        # --------------------------------------------------

        if not re.match(
            r"^SELECT\b",
            sql,
            flags=re.IGNORECASE
        ):
            return False

        # --------------------------------------------------
        # Rule 2: Reject multiple SQL statements
        # --------------------------------------------------

        # Remove ONE trailing semicolon temporarily
        sql_without_trailing_semicolon = sql.rstrip()

        if sql_without_trailing_semicolon.endswith(";"):

            sql_without_trailing_semicolon = (
                sql_without_trailing_semicolon[:-1]
            )

        # If another semicolon remains, there are
        # multiple statements.
        if ";" in sql_without_trailing_semicolon:

            return False

        # --------------------------------------------------
        # Rule 3: Reject dangerous SQL keywords
        # --------------------------------------------------

        for keyword in SQLValidator.FORBIDDEN_KEYWORDS:

            pattern = rf"\b{keyword}\b"

            if re.search(
                pattern,
                sql,
                flags=re.IGNORECASE
            ):

                return False

        # --------------------------------------------------
        # Rule 4: Reject SQL comments
        # --------------------------------------------------

        if "--" in sql:
            return False

        if "/*" in sql:
            return False

        if "*/" in sql:
            return False

        # --------------------------------------------------
        # Rule 5: Reject suspicious SQLite commands
        # --------------------------------------------------

        suspicious_patterns = [

            r"\bATTACH\s+DATABASE\b",

            r"\bDETACH\s+DATABASE\b",

            r"\bPRAGMA\b",

            r"\bLOAD_EXTENSION\b",

        ]

        for pattern in suspicious_patterns:

            if re.search(
                pattern,
                sql,
                flags=re.IGNORECASE
            ):

                return False

        return True

