#!/usr/bin/env python

import os
import shutil

import dbtext

from customer_data_access import CustomerDataAccess
from customer_sync import CustomerSync, ConflictException
from model_objects import ExternalCustomer

# Which database to test with: "sqlite" (the default, works everywhere) or "mssql" (SQL Server, Windows only).
# Run TextTest with "-v mssql" to choose mssql: environment.csync.mssql sets this variable.
DATABASE = os.getenv("TUTORIAL_DATABASE", "sqlite")


class SqliteTestDB(dbtext.Sqlite3_DBText):
    """A temporary SQLite database, created as a file in the current (TextTest sandbox) directory"""

    exclude_tables = "sqlite_*"  # SQLite's own bookkeeping

    def get_primary_key_columns(self, ttcxn, tableName):
        # dbtext can't find primary keys in SQLite by itself, and needs them to tell created rows from updated ones.
        # A table without a primary key is keyed on all its columns, so its rows are only ever created or deleted.
        columns = list(ttcxn.execute(f"PRAGMA table_info({tableName})"))
        return tuple(col[1] for col in columns if col[5]) or tuple(col[1] for col in columns)


def default_mssql_server():
    """None for LocalDB, if it is installed, otherwise .\\SQLEXPRESS, if there is one"""
    if shutil.which("SqlLocalDB"):
        return None
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Microsoft SQL Server\Instance Names\SQL") as key:
            winreg.QueryValueEx(key, "SQLEXPRESS")
            return r".\SQLEXPRESS"
    except OSError:
        return None


class MssqlTestDB(dbtext.MSSQL_DBText):
    """A temporary database in SQL Server: in LocalDB, with its files in the current (TextTest sandbox) directory,
    or in the SQL Server instance named by the environment variable TUTORIAL_MSSQL_SERVER, e.g. .\\SQLEXPRESS.
    Without TUTORIAL_MSSQL_SERVER, it uses LocalDB if it is installed, otherwise a local SQLEXPRESS instance."""

    exclude_tables = "trace*"  # SQL Server's own tables

    def get_primary_key_columns(self, ttcxn, tableName):
        # As for SQLite: a table without a primary key is keyed on all its columns
        return super().get_primary_key_columns(ttcxn, tableName) or \
            tuple(col.column_name for col in ttcxn.cursor().columns(table=tableName))

    @classmethod
    def make_connection_string_template(cls):
        server = os.getenv("TUTORIAL_MSSQL_SERVER") or default_mssql_server()
        if server:  # log in to the server as the current Windows user
            template = "DRIVER={" + cls.get_driver() + "};SERVER=" + server + ";Trusted_Connection=yes;DATABASE=%s;"
        else:
            template = super().make_connection_string_template()
        # ODBC Driver 18 encrypts connections by default, and a local server's certificate is self-signed
        return template + "TrustServerCertificate=yes;"


def main():
    testdbname = "ttdb_" + str(os.getpid())  # some temporary name not to clash with other tests
    TestDB = MssqlTestDB if DATABASE == "mssql" else SqliteTestDB

    with TestDB(testdbname) as db:
        # Arrange: create the tables, and fill them with the data in the 'db_tables' folder, if there is one.
        # empty_db.sql works for both SQLite and SQL Server.
        db.create(sqlfile="empty_db.sql")

        with open("incoming.json", "r") as f:
            externalRecord = ExternalCustomer.from_json(f.read())

        # Act
        conn = db.make_connection(testdbname)
        try:
            customerSync = CustomerSync(CustomerDataAccess(conn))
            try:
                customerSync.syncWithDataLayer(externalRecord)
            except ConflictException as e:
                print(f"ConflictException: {e}")
        finally:
            conn.close()

        # Assert: write the rows that were created, updated or deleted, compared with 'db_tables',
        # to created.json, updated.json and deleted.json.
        db.dumpchanges("{type}.json", exclude=db.exclude_tables)


if __name__ == "__main__":
    main()
