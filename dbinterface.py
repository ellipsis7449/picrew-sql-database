import dbfunctions as db
import sys

# Raises a ValueError if the answer the user provides
# is not one of the valid options.
def IsInvalid(answer, validOptions):
    if answer not in validOptions:
        raise ValueError

# Returns a boolean determining whether the user is
# canceling an action.
def Canceling(answer, cancelAnswer):
    if answer == cancelAnswer:
        print("Canceling...")
        return True

    return False

# Asks the user if an entry has an ID, then
# validates and returns the user's response.
def HasId():
    hasId = input("Does this input have an ID? Enter Y or N (case-insensitive): ").strip()
    IsInvalid(hasId.lower(), ["y", "n", ""])
    return hasId

# Asks the user for the entry's ID, then
# validates and returns the user's response.
def GetId(inserting=True):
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
def GetSite():
    while True:
        try:
            site = input("Is this entry a Picrew or a Meiker? " +
                            "Enter P for Picrew or M for Meiker (case-insensitive): ").strip()
            IsInvalid(site.upper(), ["P", "M", ""])
            
            return site
        except ValueError:
            print("Invalid input!")

# Asks the user for the entry's name, then
# returns the user's response.
def GetName(inserting=True):
    name = ""
    if inserting:
        name = input("Enter the name of the new entry: ").strip()
    else: # deleting
        name = input("Enter the name of the entry to delete (case-SENSITIVE): ").strip()
    return name

# Asks the user for the entry's category, then
# validates and returns the user's response.
def GetCategory():
    while True:
        try:
            category = input("What category is this entry in? " +
                                "Enter F for Fem, M for Masc, A for Any, C for Couple, or O for Other " +
                                "(case-insensitive): ").strip()
            if category == "":
                return category
            
            IsInvalid(category.lower(), db._catToTableDict)
            return category
        except ValueError:
            print("Invalid input!")

# Asks the user for the entry's link, then
# returns the user's response.
def GetLink():
    link = input("Enter the link for the entry: ").strip()
    return link

def InsertInterface(idEnC=None, idCnE=None):
    fixingEnC = idEnC is not None
    fixingCnE = idCnE is not None
    
    while True:
        try:
            print("\nCancel by providing an empty response for any prompt.")

            # has ID?
            if fixingEnC or fixingCnE: # we only fix entries with IDs
                hasId = "y"
            else:
                hasId = HasId()
            
                if Canceling(hasId, ""):
                    return None
            
            if hasId.lower() == "y":
                # id
                if fixingEnC:
                    id = idEnC
                    print(f"Current id being fixed: {id}")
                elif fixingCnE:
                    id = idCnE
                    print(f"Current id being fixed: {id}")
                else: # not fixing anything
                    id = GetId()
                if Canceling(id, -1):
                    return None

                # site
                site = GetSite()
                if Canceling(site, ""):
                    return None

                # name
                name = GetName()
                if Canceling(name, ""):
                    return None

                # category
                category = GetCategory()
                if Canceling(category, ""):
                    return None

                if category.lower() == "c": # is couple entry 
                    try:
                        s, l, g = InsertCoupleEntryInterface()
                    # if the user cancels in the couple-specific prompts,
                    # gracefully cancel the entire interaction
                    except TypeError:
                        return None
                    db.InsertIDEntry(id, site, name, category, s, l, g, idEnC, idCnE)
                    # return (id, site, name, category, s, l, g)
                else:
                    db.InsertIDEntry(id, site, name, category, None, None, None, idEnC, idCnE)
                    # return (id, site, name, category)
            else: # hasId is N
                #name
                name = GetName()
                if Canceling(name, ""):
                    return None

                 # link
                 # gonna trust the user on this one.
                link = GetLink()
                if Canceling(link, ""):
                    return None

                # category
                category = GetCategory()
                if Canceling(category, ""):
                    return None

                db.InsertNonIdEntry(name, link, category)
                return (name, link, category)
        except ValueError:
            print("Invalid input!")

def InsertCoupleEntryInterface():
    s = -1
    l = -1
    g = -1
    validOptions = [0, 1]
    while True:
        try:
            s = input("Can this entry make straight couples? Enter 1 (yes) or 0 (no): ").strip()
            if Canceling(s, ""):
                return None
            IsInvalid(int(s), validOptions)

            l = input("Can this entry make lesbian couples? Enter 1 (yes) or 0 (no): ").strip()
            if Canceling(l, ""):
                return None
            IsInvalid(int(l), validOptions)

            g = input("Can this entry make gay couples? Enter 1 (yes) or 0 (no): ").strip()
            if Canceling(g, ""):
                return None
            IsInvalid(int(g), validOptions)

            return s, l, g
        except ValueError:
            print("Invalid input, please enter 1 for yes or 0 for no!")

def DeleteInterface():
    while True:
        try:
            print("\nCancel by providing an empty response for any prompt.")

            # has ID?
            hasId = HasId()
            
            if Canceling(hasId, ""):
                return None
            elif hasId.lower() == "y":
                # id
                id = GetId(False)
                if Canceling(id, -1):
                    return None

                # site
                site = GetSite()
                if Canceling(site, ""):
                    return None

                # category
                category = GetCategory()
                if Canceling(category, ""):
                    return None
                    
                db.DeleteIdEntry(id, site, category)
            else: # hasId is N
                # name
                name = GetName(False)
                if Canceling(name, ""):
                    return None

                db.DeleteNonIdEntry(name)
            break
        except ValueError:
            print("Invalid input!")

def ViewInterface():
    option = ""
    while True:
        try:
            print("\nViewing options (case-insensitive):\n" +
                  "- View an entire table (V)\n" +
                  "- View a portion of a table (L)\n" +
                  "- View table counts (C)\n" +
                  "Cancel by providing an empty response.\n")
            option = input("Enter an option: ").strip()
            if Canceling(option, ""):
                return None
            IsInvalid(option.lower(), ["v", "l", "c"])
            break
        except ValueError:
            print("Invalid option!")

    if option.lower() in ["v", "l"]:
        print("The following tables are available to view:")
        for t in db._tables:
            print(f"- {t}")
        print()

        while True:
            try:
                table = input("Enter the table to view (case-insensitive): ").strip()
                if Canceling(table, ""):
                    return None
                IsInvalid(table.lower(), map(str.lower, db._tables))
                break
            except ValueError:
                print(f"Table {table} doesn't exist.\n")
        
        if option.lower() == "v":
            db.ViewTable(table)
        else: # option is L
            limit = -1
            while True:
                try:
                    limit = input("How many rows do you want to see?: ").strip()
                    if Canceling(limit, ""):
                        return None
                    
                    int(limit)
                    break
                except ValueError:
                    print("Please enter an integer!")

            db.ViewTable(table, limit)
    else: # option is C
        db.ViewCounts()

def DiscrepancyInterface():
    option = ""
    while True:
        try:
            print("\nDiscrepancy options (case-insensitive):\n" +
                  "- Check for discrepancies (C)\n" +
                  "- Check and Fix discrepancies (F)\n" +
                  "Cancel by providing an empty response.\n")
            option = input("Enter an option: ").strip()
            if Canceling(option, ""):
                return None
            IsInvalid(option.lower(), ["c", "f"])
            break
        except ValueError:
            print("Invalid option!")

    if option.lower() == "c":
        db.CheckDiscrepancies()
    else: # option is F
        inCnE, inEnC = db.CheckDiscrepancies()
        DiscrepancyFixInterface(inCnE, inEnC)

def DiscrepancyFixInterface(inCnE, inEnC):
    for id in inEnC:
        InsertInterface(id)
    for id in inCnE:
        InsertInterface(None, id)


def main():  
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
                sys.exit()
            elif choice.lower() == "i":
                InsertInterface()
            elif choice.lower() == "d":
                DeleteInterface()
            elif choice.lower() == "v":
                ViewInterface()
            elif choice.lower() == "c":
                DiscrepancyInterface()
            else:
                raise ValueError    
        except ValueError:
            print("Invalid option. Please try again.")

main()