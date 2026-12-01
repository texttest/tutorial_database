Birds Insects
=============

I enjoy watching the birds and insects in my garden. I would like there to be more birds so I have planted more flowers to attract insects and I would like to see if it has made a difference. I'm hoping more insects will also mean more birds, since birds eat insects. In order to analyze whether this is the case I have started noting down the birds and insects I observe every day. I will store this data in a database that I can later analyze. Perhaps if I plant more flowers I will get more insects and then more birds?

I make my notes in a file 'observations.csv', it looks like this:

	date,type,name
	2022-08-01,insect,bumblebee
	2022-08-02,bird,blackbird

There is an example file in this folder called 'observations.csv'

I have a database structure with two tables. The 'wildlife' table contains a row for each kind of insect or bird I observe in my garden. The 'observations' table contains a row for each observation. (One for each row in the spreadsheet). In the 'test' folder there is a file 'empty_db.sql' which can create an empty database with the right schema. There is also a folder 'test/db_tables' with some data for the birds and insects I expect I will observe.

Getting started
---------------
Start TextTest from this folder:

    python build_and_run.py

TextTest is already set up (in the 'test' folder) with a test_rig.py that calls the code in 'load_observations.py'. There are currently no test cases though.

Read test_rig.py before you start. Each test runs it in its own sandbox directory, where it

* creates a new SQLite database from 'empty_db.sql', and fills it with the data in the 'db_tables' folder
* runs the code in 'load_observations.py', which reads 'observations.csv'
* uses dbtext to compare the database with 'db_tables', and writes the rows that were created, updated or deleted to 'created.json', 'updated.json' and 'deleted.json'

If you run with SQL Server LocalDB instead of SQLite (`python build_and_run.py --mssql`, see the README in the folder above), the test rig creates the database from 'empty_db_mssql.sql', which has the same tables in SQL Server's dialect.

So the sandbox needs copies of 'empty_db.sql' (and 'empty_db_mssql.sql', for SQL Server), 'db_tables' and an 'observations.csv', and TextTest needs to be told to compare the json files that dbtext writes. Look up `copy_test_path` and `[collate_file]` in the TextTest documentation. When you put a file or folder with one of those names in a test directory, the test uses it instead of the one in the 'test' folder.

Exercises
----------

1. Create a test case using the 'observations.csv' file provided. The test should check the code can read the file and add these new entries to the 'observations' database table. 
2. Great excitement! I saw a *woodpecker*. This is a bird I haven't seen before. Create a new observations.csv file with this observation and a new test that checks not only that the observation is added to the database, but also that the 'wildlife' table is updated with the new type of wildlife. 
3. I got confused and managed to write the same observation twice in my csv file. (Observations of identical wildlife on the same day). This led to duplicated entries in my database which I wasn't happy about. Add a test to reproduce this problem.
4. Fix the code by updating the function 'add_observation' in 'load_observations.py':

    def add_observation(date, result, session):
        isodate = datetime.date.fromisoformat(date)
        stmt = select(Observation).filter_by(date=isodate, wildlife=result)
        results = session.execute(stmt).scalars().all()
        if not results:
            observation = Observation(date=isodate, wildlife=result)
            session.add(observation)

5. Check the test now works properly and no duplicate observations occur.
