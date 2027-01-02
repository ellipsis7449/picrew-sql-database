import dbfunctions as dbf
import sys

class DBInterface():
    def __init__(self, dbName="server.db"):
        self.dbName = dbName
        self.db = dbf.DBConnection(self.dbName)

    # Raises a ValueError if the answer the user provides
    # is not one of the valid options.
    def IsInvalid(self, answer, validOptions):
        if answer not in validOptions:
            raise ValueError

    # Returns a boolean determining whether the user is
    # canceling an action.
    def Canceling(self, answer, cancelAnswer):
        if answer == cancelAnswer:
            print("Canceling...")
            return True

        return False

    # Asks the user if an entry has an ID, then
    # validates and returns the user's response.
    def HasId(self):
        hasId = input("Does this input have an ID? Enter Y or N (case-insensitive): ").strip()
        self.IsInvalid(hasId.lower(), ["y", "n", ""])
        return hasId

    # Asks the user for the entry's ID, then
    # validates and returns the user's response.
    def GetId(self, inserting=True):
        while True:
            try:
                id = ""
                if inserting:
                    id = input("Enter the ID of the new entry: ").strip()
                else: # deleting
                    id = input("Enter the ID of the entry to delete: ").strip()
                
                if id == "":
                    return -1
                int(id)
                return id
            except ValueError:
                print("Please enter an integer!")

    # Asks the user if the site is on Picrew or Meiker, then
    # validates and returns the user's response.
    def GetSite(self):
        while True:
            try:
                site = input("Is this entry a Picrew or a Meiker? " +
                                "Enter P for Picrew or M for Meiker (case-insensitive): ").strip()
                self.IsInvalid(site.upper(), ["P", "M", ""])
                
                return site
            except ValueError:
                print("Invalid input!")

    # Asks the user for the entry's name, then
    # returns the user's response.
    def GetName(self, inserting=True):
        name = ""
        if inserting:
            name = input("Enter the name of the new entry: ").strip()
        else: # deleting
            name = input("Enter the name of the entry to delete (case-SENSITIVE): ").strip()
        return name

    # Asks the user for the entry's category, then
    # validates and returns the user's response.
    def GetCategory(self):
        while True:
            try:
                category = input("What category is this entry in? " +
                                    "Enter F for Fem, M for Masc, A for Any, C for Couple, or O for Other " +
                                    "(case-insensitive): ").strip()
                if category == "":
                    return category
                
                self.IsInvalid(category.lower(), self.db.catToTableDict)
                return category
            except ValueError:
                print("Invalid input!")

    # Asks the user for the entry's link, then
    # returns the user's response.
    def GetLink(self):
        link = input("Enter the link for the entry: ").strip()
        return link

    def InsertInterface(self, fixId=None, issue=None):
        while True:
            try:
                print("\nCancel by providing an empty response for any prompt.")

                # has ID?
                if issue is not None: # we only fix entries with IDs
                    hasId = "y"
                else:
                    hasId = self.HasId()
                
                    if self.Canceling(hasId, ""):
                        return None
                
                if hasId.lower() == "y":
                    # id
                    if issue is not None:
                        id = fixId
                    else: # not fixing anything
                        id = self.GetId()
                    if self.Canceling(id, -1):
                        return None

                    # site
                    site = self.GetSite()
                    if self.Canceling(site, ""):
                        return None

                    # name
                    name = self.GetName()
                    if self.Canceling(name, ""):
                        return None

                    # category
                    category = self.GetCategory()
                    if self.Canceling(category, ""):
                        return None

                    if category.lower() == "c": # is couple entry 
                        try:
                            s, l, g = self.InsertCoupleEntryInterface()
                        # if the user cancels in the couple-specific prompts,
                        # gracefully cancel the entire interaction
                        except TypeError:
                            return None
                        self.db.InsertIdEntry(id, site, name, category, s, l, g, issue)
                        # return (id, site, name, category, s, l, g)
                    else:
                        self.db.InsertIdEntry(id, site, name, category, None, None, None, issue)
                        # return (id, site, name, category)
                else: # hasId is N
                    #name
                    name = self.GetName()
                    if self.Canceling(name, ""):
                        return None

                    # link
                    # gonna trust the user on this one.
                    link = self.GetLink()
                    if self.Canceling(link, ""):
                        return None

                    # category
                    category = self.GetCategory()
                    if self.Canceling(category, ""):
                        return None

                    self.db.InsertNonIdEntry(name, link, category)
                    return (name, link, category)
                break
            except ValueError:
                print("Invalid input!")

    def InsertCoupleEntryInterface(self):
        s = -1
        l = -1
        g = -1
        validOptions = [0, 1]
        while True:
            try:
                s = input("Can this entry make straight couples? Enter 1 (yes) or 0 (no): ").strip()
                if self.Canceling(s, ""):
                    return None
                self.IsInvalid(int(s), validOptions)

                l = input("Can this entry make lesbian couples? Enter 1 (yes) or 0 (no): ").strip()
                if self.Canceling(l, ""):
                    return None
                self.IsInvalid(int(l), validOptions)

                g = input("Can this entry make gay couples? Enter 1 (yes) or 0 (no): ").strip()
                if self.Canceling(g, ""):
                    return None
                self.IsInvalid(int(g), validOptions)

                return s, l, g
            except ValueError:
                print("Invalid input, please enter 1 for yes or 0 for no!")

    def DeleteInterface(self):
        while True:
            try:
                print("\nCancel by providing an empty response for any prompt.")

                # has ID?
                hasId = self.HasId()
                
                if self.Canceling(hasId, ""):
                    return None
                elif hasId.lower() == "y":
                    # id
                    id = self.GetId(False)
                    if self.Canceling(id, -1):
                        return None

                    # site
                    site = self.GetSite()
                    if self.Canceling(site, ""):
                        return None

                    # category
                    category = self.GetCategory()
                    if self.Canceling(category, ""):
                        return None
                        
                    self.db.DeleteIdEntry(id, site, category)
                else: # hasId is N
                    # name
                    name = self.GetName(False)
                    if self.Canceling(name, ""):
                        return None

                    self.db.DeleteNonIdEntry(name)
                break
            except ValueError:
                print("Invalid input!")

    def ViewInterface(self):
        option = ""
        while True:
            try:
                print("\nViewing options (case-insensitive):\n" +
                    "- View an entire table (V)\n" +
                    "- View a portion of a table (L)\n" +
                    "- View table counts (C)\n" +
                    "Cancel by providing an empty response.\n")
                option = input("Enter an option: ").strip()
                if self.Canceling(option, ""):
                    return None
                self.IsInvalid(option.lower(), ["v", "l", "c"])
                break
            except ValueError:
                print("Invalid option!")

        if option.lower() in ["v", "l"]:
            print("The following tables are available to view:")
            for t in self.db.tables:
                print(f"- {t}")
            print()

            while True:
                try:
                    table = input("Enter the table to view (case-insensitive): ").strip()
                    if self.Canceling(table, ""):
                        return None
                    self.IsInvalid(table.lower(), map(str.lower, db._tables))
                    break
                except ValueError:
                    print(f"Table {table} doesn't exist.\n")
            
            if option.lower() == "v":
                self.db.ViewTable(table)
            else: # option is L
                limit = -1
                while True:
                    try:
                        limit = input("How many rows do you want to see?: ").strip()
                        if self.Canceling(limit, ""):
                            return None
                        
                        int(limit)
                        break
                    except ValueError:
                        print("Please enter an integer!")

                self.db.ViewTable(table, limit)
        else: # option is C
            self.db.ViewCounts()

    def DiscrepancyInterface(self):
        option = ""
        while True:
            try:
                print("\nDiscrepancy options (case-insensitive):\n" +
                    "- Check for discrepancies (C)\n" +
                    "- Check and Fix discrepancies (F)\n" +
                    "Cancel by providing an empty response.\n")
                option = input("Enter an option: ").strip()
                if self.Canceling(option, ""):
                    return None
                self.IsInvalid(option.lower(), ["c", "f"])
                break
            except ValueError:
                print("Invalid option!")

        if option.lower() == "c":
            self.db.CheckDiscrepancies()
        else: # option is F
            toFix = self.db.CheckDiscrepancies()
            self.DiscrepancyFixInterface(toFix)

    def DiscrepancyFixInterface(self, toFix):
        for issue, ids in toFix.items():
            for id in ids:
                self.InsertInterface(id, issue)

def main():
    dbi = DBInterface()    
    print("Welcome to the Picrew Server Database!")
    while True:
        try:
            print("\nYou may do the following (case-insensitive):\n" +
                "- Insert an entry (I)\n" +
                "- Delete an entry (D)\n" +
                "- View tables and counts (V)\n" +
                "- Check for and fix discrepancies (C)\n" +
                "- Quit (Q or an empty response)\n")
            choice = input("What do you want to do?: ").strip()
            if choice.lower() == "q" or choice.lower() == "":
                print("Quitting...")
                dbi.db.CloseConnection()
                sys.exit()
            elif choice.lower() == "i":
                dbi.InsertInterface()
            elif choice.lower() == "d":
                dbi.DeleteInterface()
            elif choice.lower() == "v":
                dbi.ViewInterface()
            elif choice.lower() == "c":
                dbi.DiscrepancyInterface()
            else:
                raise ValueError    
        except ValueError:
            print("Invalid option. Please try again.")