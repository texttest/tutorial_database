#!/usr/bin/env python

import os

import dbtext

from customer_data_access import CustomerDataAccess
from customer_sync import CustomerSync, ConflictException
from model_objects import ExternalCustomer


class TestDB(dbtext.Sqlite3_DBText):
    """A temporary SQLite database, created as a file in the current (TextTest sandbox) directory"""

    def get_primary_key_columns(self, ttcxn, tableName):
        # dbtext can't find primary keys in SQLite by itself, and needs them to tell created rows from updated ones.
        # A table without a primary key is keyed on all its columns, so its rows are only ever created or deleted.
        columns = list(ttcxn.execute(f"PRAGMA table_info({tableName})"))
        return tuple(col[1] for col in columns if col[5]) or tuple(col[1] for col in columns)


def main():
    testdbname = "ttdb_" + str(os.getpid())  # some temporary name not to clash with other tests

    with TestDB(testdbname) as db:
        # Arrange: create the tables, and fill them with the data in the 'db_tables' folder, if there is one
        db.create(sqlfile="empty_db.sql")

        with open("incoming.json", "r") as f:
            externalRecord = ExternalCustomer.from_json(f.read())

        # Act
        with db.make_connection(testdbname) as conn:
            customerSync = CustomerSync(CustomerDataAccess(conn))
            try:
                customerSync.syncWithDataLayer(externalRecord)
            except ConflictException as e:
                print(f"ConflictException: {e}")

        # Assert: write the rows that were created, updated or deleted, compared with 'db_tables',
        # to created.json, updated.json and deleted.json. (The sqlite_* tables are SQLite's own bookkeeping.)
        db.dumpchanges("{type}.json", exclude="sqlite_*")


if __name__ == "__main__":
    main()
