import sqlite3

############### PRIVATE GLOBAL VARIABLES ###############
# _tables = ["EntryLinks",
#            "Entries",
#            "FemEntries",
#            "MascEntries",
#            "AnyEntries",
#            "CoupleEntries",
#            "OtherEntries",
#            "OtherSiteEntries"]

# _catToTableDict = {"f": "FemEntries",
#                    "m": "MascEntries",
#                    "a": "AnyEntries",
#                    "c": "CoupleEntries",
#                    "o": "OtherEntries"}


############### FOR TESTING ###############
# def Testing():
#     testing = input("Testing? Enter T to enter test mode (case-insensitive): ").strip()
#     if testing.lower() == "t":
#         return SetupConnection("test-server.db")

#     return SetupConnection()
# con, cursor = Testing()


############### DATABASE CONNECTION ###############
class DBConnection():
    def __init__(self, db="server.db"):
        self.db = db
        print(f"Connecting to {self.db}...")
        self.con = sqlite3.connect(self.db)
        self.cursor = None
        try:
            self.cursor = self.con.cursor()
        except sqlite3.Error as error:
            print("Database error: ", error)

        self.tables = ["EntryLinks",
                        "Entries",
                        "FemEntries",
                        "MascEntries",
                        "AnyEntries",
                        "CoupleEntries",
                        "OtherEntries",
                        "OtherSiteEntries"]

        self.catToTableDict = {"f": "FemEntries",
                                "m": "MascEntries",
                                "a": "AnyEntries",
                                "c": "CoupleEntries",
                                "o": "OtherEntries"}

    def CloseConnection(self):
        self.con.close()

    ############### INSERT FUNCTIONS ###############
    # inserts an entry into the database with an id.
    # this is pretty much only Picrews and Meikers, so we'll
    # run on that assumption.
    # if the fix flag is True, this only inserts into Entries
    # CAREFUL TO KEEP IT FALSE FOR NORMAL OPERATIONS! 
    def InsertIdEntry(self, id, site, name, category, s=None, l=None, g=None, issue=None):
        try:
            link = ""
            if site.upper() == "P":
                link = f"https://picrew.me/image_maker/{id}"
            elif site.upper() == "M":
                link = f"https://meiker.io/play/{id}/online.html"
            else: # reject it; this method only allows picrews and meikers.
                raise ValueError("This function only works on Picrews and Meikers!")

            # add to EntryLinks if you're not dealing with an issue
            # where tuples are already in EntryLinks
            if issue is None or not issue.startswith("ELn"):
                entryLinkQuery = "INSERT INTO EntryLinks VALUES(?, ?, ?)"
                entryLinkVals = (id, site, link)
                self.cursor.execute(entryLinkQuery, entryLinkVals)

            # add to Entries if you're not dealing with an issue
            # where tuples are already in Entries
            if issue is None or issue != "EnC":
                entriesQuery = "INSERT INTO Entries VALUES(?, ?, ?)"
                entriesVals = (id, site, name)
                self.cursor.execute(entriesQuery, entriesVals)

            # add to category tables if you're not dealing with an issue
            # where tuples are already in the category tables
            if issue is None or issue != "CnE":
                if category.lower() == "c":
                    self.InsertCoupleEntry(id, site, s, l, g)
                elif category.lower() in self.catToTableDict:
                    self.InsertCategoryEntry(id, site, self.catToTableDict[category.lower()])
                else:
                    raise ValueError("Invalid input!")

            self.con.commit()
        except (sqlite3.Error, ValueError):
            self.con.rollback()
            print("Failed to insert entry")

    # inserts an entry into the database with no id
    # this is typically entries from sites that are not
    # Picrew or Meiker.
    def InsertNonIdEntry(self, name, link, category):
        try:
            otherSiteQuery = "INSERT INTO OtherSiteEntries VALUES(?, ?, ?)"
            otherSiteVals = (name, link, category.upper())
            self.cursor.execute(otherSiteQuery, otherSiteVals)
            self.con.commit()
        except sqlite3.Error:
            self.con.rollback()
            print("Failed to insert entry")

    # inserts an entry into FemEntries, MascEntries, AnyEntries, or OtherEntries,
    # depending on the category. Because CoupleEntries needs a little more info
    # for inserting an entry, it has its own dedicated method.
    def InsertCategoryEntry(self, id, site, table):
        try:
            if table not in self.catToTableDict.values():
                raise sqlite3.Error(f"{table} is not a category table")
            
            catEntriesQuery = f"INSERT INTO {table} VALUES(?, ?)"
            catEntriesVals = (id, site)    
            self.cursor.execute(catEntriesQuery, catEntriesVals)
            self.con.commit()
        except sqlite3.Error as error:
            self.con.rollback()
            print(f"Failed to insert entry into {table}: {error}")

    # inserts a couple entry
    def InsertCoupleEntry(self, id, site, s, l, g):
        try:
            coupleEntriesQuery = "INSERT INTO CoupleEntries VALUES(?, ?, ?, ?, ?)"
            coupleEntriesVals = (id, site, s, l, g)
            self.cursor.execute(coupleEntriesQuery, coupleEntriesVals)
            self.con.commit()
        except sqlite3.Error:
            self.con.rollback()
            print("Failed to insert entry")


    ############### DELETE FUNCTIONS ###############
    # deletes an entry with an id. Pretty much Picrews or Meikers.
    def DeleteIdEntry(self, id, site, category):
        try:
            # reject it if the site is not Picrew or Meiker.
            if site.upper() != "P" and site.upper() != "M":
                raise ValueError("This function only works on Picrews and Meikers!")
            delEntryLinkQuery = "DELETE FROM EntryLinks WHERE id = ? AND site = ?"
            delEntryLinkVals = (id, site)

            self.cursor.execute(delEntryLinkQuery, delEntryLinkVals)

            if category.lower() in self.catToTableDict:
                self.DeleteCategoryEntry(id, site, self.catToTableDict[category.lower()])
            else:
                raise ValueError("Invalid input!")

            self.con.commit()
        except (sqlite3.Error, ValueError):
            self.con.rollback()
            print("Failed to delete entry")

    # deletes an entry with no id. Typically other sites.
    # must use the name here, as that is the primary key.
    def DeleteNonIdEntry(self, name):
        try:
            delOtherSiteQuery = "DELETE FROM OtherSiteEntries WHERE name = ?"
            self.cursor.execute(delOtherSiteQuery, name)
            self.con.commit()
        except sqlite3.Error:
            self.con.rollback()
            print("Failed to delete entry")

    def DeleteCategoryEntry(self, id, site, table):
        try:
            delCatEntriesQuery = f"DELETE FROM {table} WHERE id = ? AND site = ?"
            delCatEntriesVals = (id, site)
            if table not in self.catToTableDict.values():
                raise sqlite3.Error(f"{table} is not a category table")
            self.cursor.execute(delCatEntriesQuery, delCatEntriesVals)
            self.con.commit()
        except sqlite3.Error as error:
            self.con.rollback()
            print(f"Failed to delete entry from {table}: {error}")


    ############### VIEWER FUNCTIONS ###############
    def ViewTable(self, table, limit=None):
        try:
            if table.lower() == "othersiteentries":
                viewTableQuery = f"SELECT * FROM {table} ORDER BY name"
            else: # table has entries with ids, the rest of the database
                viewTableQuery = f"SELECT * FROM {table} ORDER BY id, site"

            if limit is not None:
                viewTableQuery += " LIMIT ?"
                ret = self.cursor.execute(viewTableQuery, (limit,))
            else: # no limit added, return full table
                ret = self.cursor.execute(viewTableQuery)
            
            headers = tuple(map(lambda attr : attr[0], self.cursor.description))
            results = ret.fetchall()
            print(headers)
            for entry in results:
                print(entry)
            print(f"\n({len(results)} rows)")
        except (sqlite3.Error, ValueError) as error:
            print(f"Failed to view table {table}: {error}")

    def ViewTableWithLimit(self, table, limit):
        try:
            viewTableQuery = f"SELECT * FROM {table} ORDER BY id, site LIMIT ?"
            res = self.cursor.execute(viewTableQuery, (limit,))
            res.fetchall()
        except sqlite3.Error as error:
            print(f"Failed to view table: {error}")

    def ViewCounts(self):
        try:
            entryCountsList = {}
            for table in self.tables:
                entryCountsQuery = f"SELECT COUNT(*) FROM {table}"
                count = self.cursor.execute(entryCountsQuery, table)
                entryCountsList[table] = count.fetchall()

            print(entryCountsList)

        except sqlite3.Error as error:
            print(f"Failed to count entries: {error}")


    ############### DISCREPANCY FUNCTIONS ###############
    # checks consistency between EntryLinks and Entries tables.
    # returns a list of ids from EntryLinks that are not present
    # in Entries.
    def ELnE(self):
        try:
            eleQuery = ("SELECT id FROM EntryLinks " + 
                        "WHERE id NOT IN (SELECT id FROM Entries)")
            res = self.cursor.execute(eleQuery)
            idTs = res.fetchall()
            ids = []
            for idT in idTs:
                ids.append(idT[0])

            print(f"EntryLinks tuples not in Entries: {ids}")
            return {"ELnE": ids}
        except sqlite3.Error:
            print("Could not run ELE consistency check")
            return None

    def CheckDiscrepancies(self):
        # what discrepancies may exist?
        # - entrylinks not in entries
        # - entrylinks not in category entries
        # - entries not in category entries = inEL, no need for separate check
        # (the opposite is impossible because of PK-FK constraints)
        # let's return a list of flags for FixDiscrepancies() 
        try:
            toFix = {}

            # run the checks
            eleTuples = self.ELnE()
            elcTuples = self.ELnC()
            toFix |= eleTuples | elcTuples

            # output check results
            print(f"EntryLinks tuples not in Entries: {eleTuples}\n" +
                f"EntryLinks tuples not in category tables: {elcTuples}\n")
            
            ecTuples = self.E_C(eleTuples, elcTuples)

            toFix |= ecTuples
            return toFix
        except sqlite3.Error:
            print("Could not check discrepancies")

    # checks consistency between EntryLinks and category entry tables.
    # returns a list of ids from EntryLinks that are not present
    # in any of the category entry tables.
    def ELnC(self):
        try:
            elcQuery = ("SELECT id FROM EntryLinks WHERE id NOT IN " +
                        "(SELECT id FROM FemEntries) AND id NOT IN" +
                        "(SELECT id FROM MascEntries) AND id NOT IN" +
                        "(SELECT id FROM AnyEntries) AND id NOT IN" +
                        "(SELECT id FROM CoupleEntries) AND id NOT IN" +
                        "(SELECT id FROM OtherEntries)")
            res = self.cursor.execute(elcQuery)
            idTs = res.fetchall()
            ids = []
            for idT in idTs:
                ids.append(idT[0])

            print(f"EntryLinks tuples not in category tables: {ids}")
            return {"ELnC": ids}
        except sqlite3.Error:
            print("Could not run ELC consistency check")
            return None

    # checks consistency between Entries and category entry tables.
    # returns a list of ids from Entries that are not present in any
    # of the category entry tables, and another list with the opposite.
    def E_C(self, eleTuples, elcTuples):
        if len(eleTuples) != len(elcTuples):
            diff = abs(len(eleTuples) - len(elcTuples))
            CnE = list(set(eleTuples) - set(elcTuples))
            EnC = list(set(elcTuples) - set(eleTuples))

            print(f"In Entries but not categories: {EnC}\n" +
                    f"In categories but not Entries: {CnE}\n" +
                    f"Absolute difference: {diff}\n")
            return {"EnC": EnC,
                    "CnE": CnE}


