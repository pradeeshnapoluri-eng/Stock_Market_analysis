import sqlite3
import pandas as pd
conn = sqlite3.connect("stocks.db")

df = pd.read_csv("stocks_analyzed.csv")
df.columns = df.columns.str.replace(" ", "_")
df.to_sql("stocks", conn, if_exists="replace", index=False)

with open("stock_analysis.sql", "r") as f:
    sql = f.read()

queries = [q.strip() for q in sql.split(";") if q.strip()]
for query in queries:
    try:
        result = pd.read_sql_query(query, conn)
        print(result)
        print("-" * 50)
    except:
        pass

conn.close()
print("SQL analysis complete!")