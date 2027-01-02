import pytest
import sys
sys.path.append('/Users/aditi/Desktop/Aditi/Projects/PicrewSQLDatabase/')

import dbinterface as dbi

# IMPORTANT: make sure to run tests while in the Testing folder.
# Otherwise, pytest will not detect this module!

@pytest.fixture(scope="module")
def interface():
    yield dbi.DBInterface("test-server.db")

@pytest.fixture(scope="module")
def dbCon(interface):
    yield interface.db.con
    interface.db.con.close()

def scalar(conn, sql, *params):
    return conn.execute(sql, params).fetchone()[0]

def vector(conn, sql, *params):
    return conn.execute(sql, params).fetchone()