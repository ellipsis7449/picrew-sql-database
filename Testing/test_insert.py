import sys
from unittest.mock import Mock
sys.path.insert(0, '/Users/aditi/Desktop/Aditi/Projects/PicrewSQLDatabase/')

import dbinterface as dbi
from dbfunctions import *
from conftest import scalar, vector


############### TEST FUNCTIONS ###############
def test_valid_category_id_entry_in_req_tables(interface, dbCon, monkeypatch):
    test_inputs = [
        ["Y", "123", "P", "Testing", "F"],
        ["Y", "123", "P", "Testing", "M"],
        ["Y", "123", "P", "Testing", "A"],
        ["Y", "123", "P", "Testing", "O"],
        ["Y", "123", "M", "Testing", "F"],
        ["Y", "123", "M", "Testing", "M"],
        ["Y", "123", "M", "Testing", "A"],
        ["Y", "123", "M", "Testing", "O"],
    ]

    for input in test_inputs:
        el_count_before, e_count_before, c_count_before = helper_select_id(interface, dbCon, input)

        mock = Mock(side_effect=input)
        monkeypatch.setattr("builtins.input", mock)
        interface.InsertInterface()

        el_count_after, e_count_after, c_count_after = helper_select_id(interface, dbCon, input)
        el_entry, e_entry, c_entry = helper_exists_id(interface, dbCon, input)

        assert el_count_after == el_count_before + 1
        assert e_count_after == e_count_before + 1
        assert c_count_after == c_count_before + 1

        assert el_entry is not None
        assert e_entry is not None
        assert c_entry is not None

        cleanup_insert_id(interface, dbCon, input)

def test_valid_category_nonid_entry_in_req_tables(interface, dbCon, monkeypatch):
    test_inputs = [
        ["N", "Testing", "https://www.dolldivine.com/ancient-greek-costume-creator", "F"],
        ["N", "Testing", "https://www.dolldivine.com/ancient-greek-costume-creator", "M"],
        ["N", "Testing", "https://www.dolldivine.com/ancient-greek-costume-creator", "A"],
        ["N", "Testing", "https://www.dolldivine.com/ancient-greek-costume-creator", "O"]
    ]
    
    for input in test_inputs:
        count_before = scalar(dbCon, "SELECT COUNT(*) FROM OtherSiteEntries")
        
        mock = Mock(side_effect=input)
        monkeypatch.setattr("builtins.input", mock)
        interface.InsertInterface()

        count_after = scalar(dbCon, "SELECT COUNT(*) FROM OtherSiteEntries")
        entry = helper_exists_nonid(dbCon, input)

        assert count_after == count_before + 1
        assert entry is not None

        cleanup_insert_nonid(dbCon, input)


############### HELPER FUNCTIONS ###############
def helper_select_id(interface, dbCon, input):
    category = input[4]

    el_count = scalar(dbCon, "SELECT COUNT(*) FROM EntryLinks")
    e_count = scalar(dbCon, "SELECT COUNT(*) FROM Entries")

    cat_tables = interface.db.catToTableDict
    c_count = scalar(dbCon, f"SELECT COUNT(*) FROM {cat_tables[category.lower()]}")

    return el_count, e_count, c_count

def helper_exists_id(interface, dbCon, input):
    id = input[1]
    site = input[2]
    category = input[4]
    
    tables = ["EntryLinks", "Entries"]
    cat_tables = interface.db.catToTableDict

    entries = []
    for table in tables:
        query = f"SELECT * FROM {table} WHERE id = ? AND site = ?"
        entries.append(vector(dbCon, query, id, site))
    
    c_query = f"SELECT * FROM {cat_tables[category.lower()]} WHERE id = ? AND site = ?"
    entries.append(vector(dbCon, c_query, id, site))
    print(entries)

    return entries

def helper_exists_nonid(dbCon, input):
    name = input[1]
    
    query = "SELECT * FROM OtherSiteEntries WHERE name = ?"
    entry = vector(dbCon, query, name)
    print(entry)
    return entry
    

############### CLEANUP FUNCTIONS ###############
def cleanup_insert_id(interface, dbCon, input):
    id = input[1]
    site = input[2]
    category = input[4]

    tables = ["EntryLinks", "Entries"]
    category_table_dict = interface.db.catToTableDict
    vals = (id, site)
    
    for table in tables:
        query = f"DELETE FROM {table} WHERE id = ? AND site = ?"
        dbCon.execute(query, vals)

    c_query = f"DELETE FROM {category_table_dict[category.lower()]} WHERE id = ? AND site = ?"
    dbCon.execute(c_query, vals)
    dbCon.commit()

def cleanup_insert_nonid(dbCon, input):
    name = input[1]

    query = f"DELETE FROM OtherSiteEntries WHERE name = ?"
    dbCon.execute(query, (name,))
    dbCon.commit()
