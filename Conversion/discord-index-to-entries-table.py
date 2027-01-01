import sys
# splits the list of entries by the newline,
# since that is how the input file is formatted.
def SplitEntries(discordEntries):
    return discordEntries.split("\n")

# retrieves the id and name from a Discord index entry.
# index entry format is ID | Name | Link. We'll ignore
# the link and the delimiter is " | ".
def RetrieveIndexEntry(discordEntry):
    splitEntry = discordEntry.split(" | ")

    if len(splitEntry) < 2:
        print("Invalid entry format!")
        sys.exit()

    try:
        int(splitEntry[0])
    except ValueError:
        print("Invalid entry format! Exiting...")
        sys.exit()

    splitEntry[1] = splitEntry[1].strip("\"")
    splitEntry[1] = f"\"{splitEntry[1]}\""

    return splitEntry

# appends respective site key to an index entry.
# index entries with IDs are either picrews or meikers,
# so we have compiled the list of meiker IDs
# these sets are currently exclusive, but that might not be the case,
# so including the site is important.
def AppendSiteToIndexEntry(indexEntry, meikerFileName, flag):
    meikerFile = open(meikerFileName, "r")
    meikers = meikerFile.read()
    searchTerm = f"/{indexEntry[0]}/"

    if searchTerm in meikers:
        meikerFile.close()
        if flag == "-t":
            return f"{indexEntry[0]},M\n"
        elif flag == "-c":
            coupleMarkers = indexEntry[2].split()
            return f"{indexEntry[0]},M,{coupleMarkers[0]},{coupleMarkers[1]},{coupleMarkers[2]}\n"
        else:
            return f"{indexEntry[0]},M,{indexEntry[1]}\n"
    else:
        meikerFile.close()
        if flag == "-t":
            return f"{indexEntry[0]},P\n"
        elif flag == "-c":
            coupleMarkers = indexEntry[2].split()
            return f"{indexEntry[0]},P,{coupleMarkers[0]},{coupleMarkers[1]},{coupleMarkers[2]}\n"
        else:
            return f"{indexEntry[0]},P,{indexEntry[1]}\n"

def main(args):
    csvList = []

    if (args[0] == "-f"):
        inputFile = open(args[1], "r")
        contents = inputFile.read()

        outputFile = open(args[2], "a")
        meikerFileName = args[3]

        entryList = SplitEntries(contents)
        for entry in entryList:
            rawEntry = RetrieveIndexEntry(entry)
            fullEntry = None
            if len(args) == 5:
                fullEntry = AppendSiteToIndexEntry(rawEntry, meikerFileName, args[4])
            else:
                fullEntry = AppendSiteToIndexEntry(rawEntry, meikerFileName, None)
            csvList.append(fullEntry)

        for entry in csvList:
            outputFile.write(entry)

        inputFile.close()
        outputFile.close()
    elif args[0] == "-e":
        outputFile = open(args[1], "a")
        meikerFileName = args[2]

        entry = input("Enter a new entry, formatted ID | Name: ")
        isMeiker = input("Is this a Meiker? Enter Y or N (case-insensitive): ").lower()
        rawEntry = RetrieveIndexEntry(entry)
        # keep asking whether the entry is a meiker if the user doesn't provide a proper answer.
        while (isMeiker != 'y' and isMeiker != 'n'):
            print("Invalid answer!")
            isMeiker = input("Is this a Meiker? Enter Y or N (case-insensitive): ").lower()
        
        if isMeiker == 'y':
            meikerFile = open(meikerFileName, "a")
            meikerFile.write(f"\n/{rawEntry[0]}/\n")
            meikerFile.close() # closing the file to save changes 

        # now, when we append the link, the meiker id is in the list of meikers,
        # so the method will format the link as a meiker and not a picrew.
        if len(args) == 4:
            fullEntry = AppendSiteToIndexEntry(rawEntry, meikerFileName, args[3])
        else:
            fullEntry = AppendSiteToIndexEntry(rawEntry, meikerFileName, None)
        csvList.append(fullEntry)

        for entry in csvList:
            outputFile.write(entry)

        outputFile.close()
    else:
        print("Invalid arguments.")
        sys.exit()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("At least one argument required: inputSource.")
        sys.exit()
    elif sys.argv[1] == "-f":
        if len(sys.argv) < 5 or len(sys.argv) > 6:
            print("Three arguments required after -f: inputFile, outputFile, meikerFile.")
            sys.exit()
        elif len(sys.argv) == 6:
            if sys.argv[5] != "-t" and sys.argv[5] != "-c":
                print("Additional flag for type is -t. " +
                      "Additional flag for couple labels is -c.")
                sys.exit()
            else:
                main(sys.argv[1:6])
        else:
            main(sys.argv[1:5])
    elif sys.argv[1] == "-e":
        if len(sys.argv) < 4 or len(sys.argv) > 5:
            print("Two arguments required after -e: outputFile, meikerFile.")
            sys.exit()
        elif len(sys.argv) == 5:
            if sys.argv[4] != "-t" and sys.argv[4] != "-c":
                print("Additional flag for type is -t. " +
                      "Additional flag for couple labels is -c.")
                sys.exit()
            else:
                main(sys.argv[1:5])
        else:
            main(sys.argv[1:4])
    else:
        print("Unrecognized argument: inputSource should be either -f or -e.")
        sys.exit()