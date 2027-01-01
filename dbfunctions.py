import sqlite3

############### PRIVATE GLOBAL VARIABLES ###############
_tables = ["entrylinks",
           "entries",
           "fementries",
           "mascentries",
           "anyentries",
           "coupleentries",
           "otherentries",
           "othersiteentries"]

_catToTableDict = {"f": "FemEntries",
                   "m": "MascEntries",
                   "a": "AnyEntries",
                   "c": "CoupleEntries",
                   "o": "OtherEntries"}


############### DATABASE CONNECTION ###############
con = sqlite3.connect("server.db")
cursor = None

try:
    cursor = con.cursor()
except sqlite3.Error as error:
    print("Database error: ", error)


############### INSERT FUNCTIONS ###############
# inserts an entry into the database with an id.
# this is pretty much only Picrews and Meikers, so we'll
# run on that assumption.
# if the fix flag is True, this only inserts into Entries
# CAREFUL TO KEEP IT FALSE FOR NORMAL OPERATIONS! 
def InsertIDEntry(fix:bool, id, site, name, category, s=None, l=None, g=None):
    try:
        link = ""
        if site.upper() == "P":
            link = f"https://picrew.me/image_maker/P{id}"
        elif site.upper() == "M":
            link = f"https://meiker.io/play/{id}/online.html"
        else: # reject it; this method only allows picrews and meikers.
            raise ValueError("This function only works on Picrews and Meikers!")

        entryLinkQuery = "INSERT INTO EntryLinks VALUES(?, ?, ?)"
        entryLinkVals = (id, site, link)

        entriesQuery = "INSERT INTO Entries VALUES(?, ?, ?)"
        entriesVals = (id, site, name)

        cursor.execute(entryLinkQuery, entryLinkVals)
        cursor.execute(entriesQuery, entriesVals)

        # add to category tables if fix is False
        if not fix:
            if category.lower() == "c":
                InsertCoupleEntry(id, site, s, l, g)
            elif category.lower() in _catToTableDict:
                InsertCategoryEntry(id, site, _catToTableDict[category.lower()])
            else:
                raise ValueError("Invalid input!")

        con.commit()
    except (sqlite3.Error, ValueError):
        con.rollback()
        print("Failed to insert entry")

# inserts an entry into the database with no id
# this is typically entries from sites that are not
# Picrew or Meiker.
def InsertNonIdEntry(name, link, category):
    try:
        otherSiteQuery = "INSERT INTO OtherSiteEntries VALUES(?, ?, ?)"
        otherSiteVals = (name, link, category.upper())
        cursor.execute(otherSiteQuery, otherSiteVals)
        con.commit()
    except sqlite3.Error:
        con.rollback()
        print("Failed to insert entry")

# inserts an entry into FemEntries, MascEntries, AnyEntries, or OtherEntries,
# depending on the category. Because CoupleEntries needs a little more info
# for inserting an entry, it has its own dedicated method.
def InsertCategoryEntry(id, site, table):
    try:
        catEntriesQuery = "INSERT INTO ? VALUES(?, ?)"
        catEntriesVals = (table, id, site)    
        cursor.execute(catEntriesQuery, catEntriesVals)
        con.commit()
    except sqlite3.Error:
        con.rollback()
        print(f"Failed to insert entry into {table}")

# inserts a couple entry
def InsertCoupleEntry(id, site, s, l, g):
    try:
        coupleEntriesQuery = "INSERT INTO CoupleEntries VALUES(?, ?, ?, ?, ?)"
        coupleEntriesVals = (id, site, s, l, g)
        cursor.execute(coupleEntriesQuery, coupleEntriesVals)
        con.commit()
    except sqlite3.Error:
        con.rollback()
        print("Failed to insert entry")


############### DELETE FUNCTIONS ###############
# deletes an entry with an id. Pretty much Picrews or Meikers.
def DeleteIdEntry(id, site, category):
    try:
        # reject it if the site is not Picrew or Meiker.
        if site.upper() != "P" and site.upper() != "M":
            raise ValueError("This function only works on Picrews and Meikers!")
        delEntryLinkQuery = "DELETE FROM EntryLinks WHERE id = ? AND site = ?"
        delEntryLinkVals = (id, site)

        cursor.execute(delEntryLinkQuery, delEntryLinkVals)

        if category.lower() in _catToTableDict:
            InsertCategoryEntry(id, site, _catToTableDict[category.lower()])
        else:
            raise ValueError("Invalid input!")

        con.commit()
    except (sqlite3.Error, ValueError):
        con.rollback()
        print("Failed to delete entry")

# deletes an entry with no id. Typically other sites.
# must use the name here, as that is the primary key.
def DeleteNonIdEntry(name):
    try:
        delOtherSiteQuery = "DELETE FROM OtherSiteEntries WHERE name = ?"
        cursor.execute(delOtherSiteQuery, name)
        con.commit()
    except sqlite3.Error:
        con.rollback()
        print("Failed to delete entry")

def DeleteCategoryEntry(id, site, table):
    try:
        delCatEntriesQuery = "DELETE FROM ? WHERE id = ? AND site = ?"
        delCatEntriesVals = (table, id, site)    
        cursor.execute(delCatEntriesQuery, delCatEntriesVals)
        con.commit()
    except sqlite3.Error:
        con.rollback()
        print(f"Failed to delete entry from {table}")


############### VIEWER FUNCTIONS ###############
def ViewTable(table):
    try:
        if table.lower() not in _tables:
            raise ValueError(f"Table {table} doesn't exist.")
        
        viewTableQuery = "SELECT * FROM ? ORDER BY id, site"
        res = cursor.execute(viewTableQuery, table)
        res.fetchall()
    except (sqlite3.Error, ValueError):
        print("Failed to view table")

def ViewTableWithLimit(table, limit):
    try:
        viewTableQuery = "SELECT * FROM ? ORDER BY id, site LIMIT ?"
        viewTableVals = (table, limit)
        res = cursor.execute(viewTableQuery, viewTableVals)
        res.fetchall()
    except sqlite3.Error:
        print("Failed to view table")

def ViewCounts():
    try:
        entryCountsList = {}
        entryCountsQuery = "SELECT COUNT(*) FROM ?"
        for table in _tables:
            count = cursor.execute(entryCountsQuery, table)
            entryCountsList[table] = count.fetchall()

        print(entryCountsList)

    except sqlite3.Error:
        print("Failed to count entries")


############### DISCREPANCY FUNCTIONS ###############
# checks consistency between EntryLinks and Entries tables.
# returns a list of ids from EntryLinks that are not present
# in Entries.
def ConsistencyELE():
    try:
        eleQuery = ("SELECT id FROM EntryLinks " + 
                    "WHERE id NOT IN (SELECT id FROM Entries)")
        res = cursor.execute(eleQuery)
        idTs = res.fetchall()
        ids = []
        for idT in idTs:
            ids.append(idT[0])

        return ids
    except sqlite3.Error:
        print("Could not run ELE consistency check")
        return None

# checks consistency between EntryLinks and category entry tables.
# returns a list of ids from EntryLinks that are not present
# in any of the category entry tables.
def ConsistencyELC():
    try:
        elcQuery = ("SELECT id FROM EntryLinks WHERE id NOT IN " +
                    "(SELECT id FROM FemEntries) AND id NOT IN" +
                    "(SELECT id FROM MascEntries) AND id NOT IN" +
                    "(SELECT id FROM AnyEntries) AND id NOT IN" +
                    "(SELECT id FROM CoupleEntries) AND id NOT IN" +
                    "(SELECT id FROM OtherEntries)")
        res = cursor.execute(elcQuery)
        idTs = res.fetchall()
        ids = []
        for idT in idTs:
            ids.append(idT[0])

        return ids
    except sqlite3.Error:
        print("Could not run ELC consistency check")
        return None

# compares the size of the outputs from ELE and ELC checks.
# returns an absolute difference. Ideal is 0.
def DifferenceELEC(eleTuples, elcTuples):
    if len(eleTuples) != len(elcTuples):
        diff = abs(len(eleTuples) - len(elcTuples))
        inCnE = list(set(eleTuples) - set(elcTuples))
        inEnC = list(set(elcTuples) - set(eleTuples))

        print(f"In categories but not Entries: {inCnE}\n" +
              f"In Entries but not categories: {inEnC}\n" +
              f"Absolute difference: {diff}\n")
        return (inCnE, inEnC)

def CheckDiscrepancies():
    # what discrepancies may exist?
    # - entrylinks not in entries
    # - entrylinks not in category entries
    # - entries not in category entries = inEL, no need for separate check
    # (the opposite is impossible because of PK-FK constraints)
    # let's return a list of flags for FixDiscrepancies() 
    try:
        # run the checks
        eleTuples = ConsistencyELE()
        elcTuples = ConsistencyELC()

        # output check results
        print(f"EntryLinks tuples not in Entries: {eleTuples}\n" +
              f"EntryLinks tuples not in category tables: {elcTuples}\n")
        
        toFix = DifferenceELEC(eleTuples, elcTuples)
        return toFix
    except sqlite3.Error:
        print("Could not check discrepancies")

# fixes the discrepancies found from consistency checks
def FixDiscrepancies(inCnE, inEnC):
    # how to fix discrepancies:
    # - entrylinks not in entries: add to entries
    # (also adds to category entries, because that's how insertEntry works...
    # need to check that the tuple isn't in inCnE before doing that.)
    # - entrylinks not in categories: add directly to categories
    pass

# adds tuples present in the Entries table but not the category tables
# to the appropriate category table.
def FixEnC(id, site, category, s=None, l=None, g=None):
    if category.lower() == "c":
        InsertCoupleEntry(id, site, s, l, g)
    else:
        InsertCategoryEntry(id, site, _catToTableDict[category.lower()])

# adds tuples present in the category tables but not the Entries table
# to the Entries table. 
def FixCnE(id, site, name, category, s=None, l=None, g=None):
    # fix is true to not add in category table.
    if category.lower() == "c":
        InsertIDEntry(True, id, site, name, category, s, l, g)
    else:
        InsertIDEntry(True, id, site, name, category)