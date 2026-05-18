import duckdb

con = duckdb.connect('petcare.db')

tables = ['users', 'services', 'orders', 'order_items', 'payments', 'appointments', 'staff']

for table in tables:
    con.execute(f"DROP TABLE IF EXISTS {table}")
    con.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv_auto('{table}.csv')")
    print(f"  ✓ {table}")

print("Import zakończony.")
con.close()
