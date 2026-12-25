
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent

sql_file = PROJECT_DIR / "src" / "business_questions.sql"

sql = sql_file.read_text(encoding="utf-8")

con = duckdb.connect()

print("===== M3 BUSINESS QUESTIONS =====")

queries = [
    q.strip()
    for q in sql.split(";")
    if q.strip()
]

for i, query in enumerate(queries, start=1):
    print(f"\n===== QUESTION {i} =====")
    result = con.execute(query).df()
    print(result.to_string(index=False))

con.close()
