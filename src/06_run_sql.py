
import duckdb
from pathlib import Path

# Project root directory
ROOT = Path(__file__).resolve().parent.parent

# Connect to DuckDB
con = duckdb.connect()

# Read SQL file
sql_file = ROOT / "sql" / "business_questions.sql"

print("=" * 65)
print("ZIPPTO NIGHT OWL - SQL BUSINESS ANALYSIS")
print("=" * 65)

# Execute SQL statements one by one
sql_content = sql_file.read_text(encoding="utf-8")

statements = [
    statement.strip()
    for statement in sql_content.split(";")
    if statement.strip()
]

for statement in statements:
    if statement.startswith("--"):
        # Remove leading SQL comments
        lines = statement.splitlines()
        lines = [line for line in lines if not line.strip().startswith("--")]
        statement = "\n".join(lines).strip()

    if not statement:
        continue

    try:
        result = con.execute(statement)

        if result.description:
            print("\n" + "-" * 65)
            print(statement[:100].replace("\n", " "))
            print("-" * 65)
            print(result.df().to_string(index=False))

    except Exception as error:
        print("\nSQL ERROR:")
        print(error)
        break

con.close()

print("\n" + "=" * 65)
print("SQL EXECUTION COMPLETED")
print("=" * 65)

