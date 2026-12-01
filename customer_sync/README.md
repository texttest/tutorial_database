# Customer Sync

This is designed to simulate a legacy code situation. You've inherited a large database and a script designed to update it with additional customer data. The exercise is to write regression tests for the python code and check it updates the database consistently. When you have those regression tests in place you'll be able to refactor the python code with confidence.

The legacy database is simulated by the file 'src/legacy.db', which is a SQLite database containing only one record. You'll have to imagine that in reality this file would have thousands if not millions of records. There is a sql file that can be used to recreate this db - 'src/database.sql'. There is a python script 'test/dump_db.py' which will write the contents of it to a folder 'db_tables', with a json file for each table, suitable for dbtext to use as the starting data in a test case. Run it from the directory where you want the 'db_tables' folder, for example a test directory:

    uv run python ../dump_db.py

The code under 'src' is a fragment of a larger system. You'll have to imagine that in reality there would be tens or hundreds of such scripts. The 'test/test_rig.py' is designed to exercise this code for test purposes. It takes a file 'incoming.json' which contains the ExternalCustomer data. It also uses dbtext to set up a database of customers for it to be synchronized with. There are several example 'incoming_*.json' files in the 'test' folder.

## Getting started

Start TextTest from this folder:

    python build_and_run.py

There are no test cases yet. Read 'test/test_rig.py' before you start. Each test runs it in its own sandbox directory, where it

* creates a new SQLite database from 'empty_db.sql', and fills it with the data in a 'db_tables' folder, if there is one
* reads 'incoming.json' and synchronizes it with the database
* uses dbtext to compare the database with 'db_tables', and writes the rows that were created, updated or deleted to 'created.json', 'updated.json' and 'deleted.json'

If you run with SQL Server LocalDB instead of SQLite (`python build_and_run.py --mssql`, see the README in the folder above), the test rig creates the database in LocalDB instead. 'empty_db.sql' works for both.

So the sandbox needs copies of 'empty_db.sql', 'incoming.json' and (for most tests) 'db_tables', and TextTest needs to be told to compare the json files that dbtext writes. Look up `copy_test_path` and `[collate_file]` in the TextTest documentation. Each test will need its own 'incoming.json', and probably its own 'db_tables' with the customers that already exist.

## The code to refactor

The 'CustomerSync' class has a method 
 'syncWithDataLayer' method that take a ExternalCustomer instance, and will incorporate data from it into the corresponding Customer record in our system. This ExternalCustomer has been updated in an external system, and may or may not have a matching Customer in our database. If there is not, create a new Customer to match the incoming ExternalCustomer. If there is one, update it. If there are several matching Customers in our database, update them all (slightly differently).

## Exercises

1. Create a test for a brand new customer, which isn't in the database yet. (A test with no 'db_tables' starts with an empty database.)
2. Use 'dump_db.py' to make a test that starts with the customer from the legacy database, and syncs an incoming customer with the same externalId.
3. Read the code in 'customer_sync.py' and 'customer_data_access.py', and add tests until you have covered all the ways a customer can be matched or created, including the cases that end in a ConflictException, and the syncing of shopping lists. You will need to edit the json files in 'db_tables' to set up the different starting situations. A coverage tool can tell you which lines you haven't tested yet.
4. Did any of the tests show behaviour that looks like a bug? Don't fix it yet: the tests record what the code does today.
5. Now refactor the code in 'customer_sync.py'. Run the tests often, to check you haven't changed its behaviour.
