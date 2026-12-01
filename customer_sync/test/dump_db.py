"""
Write the contents of the legacy database (../src/legacy.db) to a folder 'db_tables', with a
json file for each table, which dbtext can use as the starting data for a test case.
"""

import os
import sqlite3

import dbtext

if __name__ == "__main__":
    os.makedirs("db_tables", exist_ok=True)
    with sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "legacy.db")) as conn:
        legacy_db = dbtext.Sqlite3_DBText("legacy", conn)
        legacy_db.write_all_tables(os.path.join("db_tables", "${table_name}.json"), [], conn)
