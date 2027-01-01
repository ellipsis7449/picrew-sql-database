import sys, re, copy

# find all link occurrences within a file
def FindLinks(inputContents):
    picrews = re.findall("https://picrew.me/[a-z]{2}/image_maker/[0-9]+/?|https://picrew.me/image_maker/[0-9]+/?", inputContents, re.IGNORECASE)
    meikers = (re.findall("https://meiker.io/play/[0-9]+/online.html", inputContents, re.IGNORECASE))

    print(picrews + meikers) # debug
    rawlinkList = list(set(copy.deepcopy(picrews + meikers)))
    print(len(rawlinkList)) # debug
    linkList = map(CSVFormat, rawlinkList)

    # converting to set to remove duplicates
    return linkList

# helper method for FindLinks(). formats each link as a CSV entry.
def CSVFormat(content):
    stripped = str.strip(content)
    if "picrew" in stripped.lower():
        id = re.findall("([0-9]+)/?$", stripped) # the digits at the end of the string
        return f"{id[0]},P,{stripped}\n"
    elif "meiker" in stripped.lower():
        id = re.findall("play/([0-9]+)/", stripped) # capture the digits in between play and the other slash
        return f"{id[0]},M,{stripped}\n"
    else:
        return f"{stripped},O\n"

# put the link occurrences in the output file
def OutputOccurences(linkSet, outputFile):
    for link in linkSet:
        outputFile.write(link)

def main(args):
    inputFile = open(args[0], "r")
    contents = inputFile.read()

    outputFile = open(args[1], "a")

    linkSet = FindLinks(contents)
    OutputOccurences(linkSet, outputFile)

    inputFile.close()
    outputFile.close()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Two arguments required: inputFile, outputFile.")
        sys.exit()
    else:
        main(sys.argv[1:3])